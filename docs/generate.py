#!/usr/bin/env python3
"""Prepare source-backed Markdown and curated sidebars for Docusaurus.

This is a content adapter, not a Markdown/HTML renderer. Docusaurus owns parsing,
navigation, accessibility, search integration, and strict route/anchor checks.
"""

import json
import html
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit
from field_reference import build_pages as field_pages, constructor_examples
from reference import api_page, code_span, declaration_details, member_contracts
from code_examples import extract as extract_example, block as example_block, load as load_examples, without_markers, usage

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUTPUT = DOCS / ".generated"
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"


def safe_file(path):
    target = (ROOT / path).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f"Missing or out-of-repository source: {path}")
    return target


def outside_fences(source, transform):
    """Never rewrite links or syntax inside executable examples."""
    result, prose, fence = [], [], None
    for line in source.splitlines(keepends=True):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker and fence is None:
            result.append(transform("".join(prose)))
            prose = []
            fence = marker[1]
            result.append(line)
        elif fence is not None:
            result.append(line)
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence):
                fence = None
        else:
            prose.append(line)
    if fence:
        raise ValueError("Unclosed Markdown fence")
    result.append(transform("".join(prose)))
    return "".join(result)


def rewrite_links(source, source_path, page_sources, revision, page_ids):
    def rewrite(match):
        target = match[2]
        parts = urlsplit(target)
        if parts.scheme not in ("", "https", "http", "mailto") or target.startswith("//"):
            raise ValueError("Unsafe documentation link: " + target)
        if parts.hostname in ("github.com", "www.github.com", "raw.githubusercontent.com"):
            repository_path = re.fullmatch(r"/Newton-School/gogo/(?:blob|tree)/[^/]+/(.+)", parts.path)
            if repository_path and repository_path[1] in page_sources:
                destination = page_sources[repository_path[1]] + ".md"
                if parts.fragment:
                    destination += "#" + parts.fragment
                return f"[{match[1]}]({destination})"
            if repository_path or re.search(r"/(?:blob|tree)/", parts.path) or parts.hostname == "raw.githubusercontent.com":
                return match[1]
        if parts.scheme or target.startswith("#"):
            return match[0]
        # Existing feature guides use stable page IDs; package notes use paths.
        identifier = parts.path.removesuffix(".md")
        if source_path.startswith("docs/") and identifier in page_ids:
            destination = identifier + ".md"
        else:
            normalized = os.path.normpath(str(Path(source_path).parent / parts.path))
            if normalized in page_sources:
                destination = page_sources[normalized] + ".md"
            else:
                safe_file(normalized) if Path(normalized).suffix else None
                # Keep source-only references as text, never outbound repository links.
                return match[1]
        if parts.query:
            destination += "?" + parts.query
        if parts.fragment:
            destination += "#" + parts.fragment
        return f"[{match[1]}]({destination})"
    return outside_fences(source, lambda prose: LINK.sub(rewrite, prose))


def expand(source, revision, page_sources, page_ids):
    def include(match):
        if match[3]:
            return example_block(extract_example(safe_file(match[3]).read_text(), match[4]))
        path = match[2]
        content = safe_file(path).read_text()
        if match[1] == "code":
            content = without_markers(content)
            if path.endswith((".go", ".go.txt")):
                language = "go"
            elif path.endswith((".yaml", ".yml")):
                language = "yaml"
            elif Path(path).name == "Dockerfile":
                language = "dockerfile"
            else:
                language = "text"
            # Pick a fence longer than any backtick run in the source.
            width = max([2] + [len(m[0]) for m in re.finditer(r"`+", content)]) + 1
            fence = "`" * width
            return f"{fence}{language}\n{content.rstrip()}\n{fence}"
        content = rewrite_links(content, path, page_sources, revision, page_ids)
        return re.sub(r"^(#{1,5}) ", r"#\1 ", content, flags=re.M)
    def expand_prose(prose):
        return re.sub(r"\{\{(?:(code|include) ([A-Za-z0-9_./-]+)|snippet ([A-Za-z0-9_./-]+) ([a-z0-9-]+))\}\}", include, prose)
    return outside_fences(source, expand_prose)




def settings_page(settings, descriptions=None):
    if descriptions is None:
        descriptions = json.loads((DOCS / "settings-descriptions.json").read_text())
    names = {item["Name"] for item in settings}
    missing, unknown = names - descriptions.keys(), descriptions.keys() - names
    if missing or unknown:
        raise ValueError(f"Settings description coverage: missing {sorted(missing)}; unknown {sorted(unknown)}")
    for name, description in descriptions.items():
        if not isinstance(description, str) or not description.strip():
            raise ValueError("Empty or invalid settings description: " + name)
    lines = ["# Settings reference", "", "Defaults, types and requirements are generated from `conf.CoreSchema()`; each setting's purpose is described below. Empty defaults are **unset**. Required means required when that resource is selected, not for every application.", "",
             "**Wiring matters:** declaring a variable does not register a service or automatically apply it to every constructor. Pass the resolved value to the corresponding service or middleware in your project. Reserved settings and built-in limitations are identified below. See [Configuration](configuration.md).", ""]
    kinds = ["string", "boolean", "integer", "duration", "list", "URL"]
    for group in dict.fromkeys(item["Group"] for item in settings):
        lines += ["## " + group, ""]
        for item in [s for s in settings if s["Group"] == group]:
            default = "**unset**" if not item["Default"] else "`" + item["Default"] + "`"
            constraints = ["Secret; redacted"] if item["Sensitive"] else []
            if item["Min"]:
                constraints.append("Minimum " + str(item["Min"]) + (" ns" if kinds[item["Kind"]] == "duration" else ""))
            constraints.extend(item["Choices"] or [])
            description = " ".join(descriptions[item["Name"]].split())
            details = "; ".join([kinds[item["Kind"]]] + constraints)
            value = item["Default"]
            if value and not re.fullmatch(r"[a-zA-Z0-9_.,:/-]+", value):
                value = json.dumps(value)
            lines += ['<section className="settings-entry">', "", "### " + item["Name"], "", description, "",
                      "```dotenv", item["Name"] + "=" + value, "```", "",
                      f"**Default:** {default} · **Required for:** {', '.join(item['RequiredFor'] or []) or 'Optional'}", "",
                      "**Type:** " + details, "", "</section>", ""]
        lines.append("")
    return "\n".join(lines)


def compile_tree(tree, pages):
    """Assign each document exactly once; explicit note placement wins over auto nesting."""
    used, categories = set(), set()
    explicit = set()

    def collect(items):
        for item in items:
            if isinstance(item, str):
                explicit.add(item)
            else:
                if "guide" in item or "doc" in item:
                    explicit.add(item.get("guide", item.get("doc")))
                explicit.update(item.get("notes", []))
                collect(item.get("items", []))
    for items in tree.values():
        collect(items)

    def document(identifier):
        if identifier not in pages:
            raise ValueError("Unknown tree page: " + identifier)
        if identifier in used:
            raise ValueError("Duplicate tree page: " + identifier)
        used.add(identifier)
        page = pages[identifier]
        return {"type": "doc", "id": identifier, "label": page.get("sidebarLabel", page["title"])}

    def convert(item):
        if isinstance(item, str):
            item = {"guide": item}
        if "doc" in item:
            leaf = document(item["doc"])
            leaf["label"] = item.get("label", leaf["label"])
            return leaf
        if "guide" in item:
            identifier = item["guide"]
            leaf = document(identifier)
            leaf["label"] = item.get("label", leaf["label"])
            notes = item.get("notes", [p["id"] for p in pages.values() if p.get("parent") == identifier and p["id"] not in explicit])
            for note in notes:
                if note in pages:
                    pages[note]["parent"] = identifier
            children = [convert(child) for child in item.get("items", [])]
            grouped_notes = {}
            for note in notes:
                group = pages[note].get("navGroup")
                if group:
                    if group not in grouped_notes:
                        grouped_notes[group] = {"type": "category", "label": group, "collapsed": True, "items": []}
                        children.append(grouped_notes[group])
                    grouped_notes[group]["items"].append(document(note))
                else:
                    children.append(document(note))
            references = [reference for reference in pages[identifier].get("references", []) if reference not in explicit]
            if references:
                children.append({"type": "category", "label": "Reference", "collapsed": True,
                                 "items": [document(reference) for reference in references]})
            if not children:
                return leaf
            label = leaf["label"]
            leaf["label"] = item.get("leafLabel", "Overview")
            return {"type": "category", "label": label, "collapsed": True, "items": [leaf, *children]}
        category = item["id"]
        if category in categories:
            raise ValueError("Duplicate category: " + category)
        categories.add(category)
        result = {"type": "category", "label": item["label"], "collapsed": category != "start",
                  "className": "group-" + category,
                  "items": [convert(child) for child in item["items"]]}
        if item.get("description"):
            result["description"] = item["description"]
        return result

    sidebars = {key: [convert(item) for item in items] for key, items in tree.items()}
    missing = set(pages) - used
    if missing:
        raise ValueError("Pages missing from navigation tree: " + ", ".join(sorted(missing)))
    return sidebars


def attach_recipes(pages, directory):
    """Add a client example before the package's detailed implementation contract."""
    for path in sorted(directory.glob("*.md")):
        parts = re.split(r"^# (detail-[a-z0-9-]+)\n", path.read_text(), flags=re.M)
        if parts[0].strip() or len(parts) == 1:
            raise ValueError(f"Expected a recipe page ID in {path.name}")
        for identifier, body in zip(parts[1::2], parts[2::2]):
            page = pages.get(identifier)
            if not page or "recipe" in page or not body.strip():
                raise ValueError("Unknown, duplicate or empty recipe: " + identifier)
            page["recipe"] = body.strip()
            page["description"] = " ".join(body.strip().split("\n\n")[0].split())


def template_vocabulary(catalog):
    vocabulary = ["# Template tags and filters", "",
                  "Tags control rendering. Filters transform a value before it appears on the page. "
                  "Here, the `for` tag repeats the list item and the `upper` filter capitalizes each product name.", "",
                  "```html", "{% for product in products %}", "  <li>{{ product.name|upper }}</li>",
                  "{% empty %}", "  <li>No products yet</li>", "{% endfor %}", "```", "",
                  "With one product named `Notebook`, the list contains `NOTEBOOK`. With an empty list, "
                  "it contains `No products yet`. See [Templates](templates.md) for loading and rendering.", "",
                  "The reference below uses a small catalog with `stock` set to 24 and `name` set to `Blue notebook`. "
                  "Results show the rendered source, including HTML escaping.", "",
                  "<details>", "<summary>View the Go context for these examples</summary>", "",
                  "{{snippet docs/examples/template_language_test.go template-data}}", "",
                  "The example engine uses English and UTC. The `base.html` layout defines a `title` block, "
                  "and `item.html` prints its `title` variable. Only mark HTML as trusted when you control its source.", "",
                  "</details>", ""]
    examples = json.loads((DOCS / "template-language.json").read_text())
    for family in ("Tags", "Filters"):
        missing = set(catalog["Templates"][family]) ^ set(examples[family])
        if missing:
            raise ValueError(f"Template {family.lower()} examples out of sync: {sorted(missing)}")
        vocabulary.extend(["## Built-in " + family.lower(), ""])
        for name in catalog["Templates"][family]:
            markup, explanation, expected = examples[family][name]
            vocabulary.extend(["### " + name, "", explanation, "", '```html title="Template"', markup, "```", ""])
            if not expected:
                vocabulary.extend(["This tag produces no direct output.", ""])
            elif family == "Tags" and name == "now":
                vocabulary.extend(["The result is the current four-digit year in the active time zone.", ""])
            elif expected != expected.strip() or "\n" in expected or "<script" in expected:
                vocabulary.extend(['```text title="Rendered source"', expected, "```", ""])
            else:
                vocabulary.extend(["**Result** " + code_span(expected), ""])
    return "\n".join(vocabulary)


def collect_pages(manifest, catalog, revision):
    pages, owners = {}, {}
    named_examples = json.loads((DOCS / "code-examples.json").read_text())
    examples, member_examples = load_examples(named_examples, catalog, safe_file)
    examples = constructor_examples(json.loads((DOCS / "fields.json").read_text())) | examples
    options = {}
    for path in sorted(DOCS.glob("options*.json")):
        entries = json.loads(path.read_text())
        if set(entries) & set(options):
            raise ValueError("Duplicate options reference in " + path.name)
        options.update(entries)
    option_keys = set()

    def add(page):
        identifier = page["id"]
        if identifier in pages or not re.fullmatch(r"[a-z0-9-]+", identifier):
            raise ValueError("Duplicate or unsafe page identifier: " + identifier)
        pages[identifier] = page

    for entry in manifest:
        add(dict(entry, source=safe_file(entry["file"]).read_text()))
        for package in entry.get("packages", []):
            if package in owners:
                raise ValueError("Duplicate guide owner: " + package)
            owners[package] = entry["id"]
    for parent in ("core", "admin", "async", "connectors"):
        for path in sorted((ROOT / parent).rglob("*.md")):
            relative = path.relative_to(ROOT)
            if "internal" in relative.parts or "testdata" in relative.parts:
                continue
            owner = relative.parent
            while str(owner) not in owners and owner != Path("."):
                owner = owner.parent
            if str(owner) not in owners:
                raise ValueError("Technical guide has no package owner: " + str(relative))
            text = path.read_text()
            title = re.search(r"^# (.+)$", text, re.M)
            add({"id": "detail-" + slug(str(relative.with_suffix(""))), "title": title[1].replace("`", "") if title else relative.stem,
                 "parent": owners[str(owner)], "file": str(relative), "source": text})
    attach_recipes(pages, DOCS / "recipes")
    add({"id": "template-vocabulary", "title": "Template tags and filters", "source": template_vocabulary(catalog)})
    add({"id": "settings", "title": "Environment settings", "source": settings_page(catalog["Settings"])})
    inventory = ["# Go API reference", "", "Choose a package for its public types and methods, or follow the guide beside it to see how the pieces fit together.", "",
                 "For example, to look up a product by its name, start with [queries](queries.md) and check the signature of [Query.Filter](api-core-orm.md#query-filter).", "",
                 "```go", 'import "github.com/Newton-School/gogo/core/orm"', "```", "",
                 "See [management commands](commands.md) for CLI usage and [environment variables](settings.md) for configuration.", ""]
    actual, references = set(), {}
    for package in catalog["Packages"]:
        directory = package["Directory"]
        actual.add(directory)
        if directory not in owners:
            raise ValueError("Public package needs a feature guide: " + directory)
        owner = pages[owners[directory]]
        identifier = "api-" + slug(directory if directory != "." else "gogo")
        title = directory if directory != "." else "gogo"
        add({"id": identifier, "title": title, "source": api_page(package, owner["id"], revision, options, examples), "api": True})
        for declaration in package["Declarations"]:
            key = directory + "." + declaration["Name"]
            if key not in options:
                continue
            option_keys.add(key)
            entry = options[key]
            members = member_contracts(package, declaration, options)
            names = {member["Name"] for member, _ in members}
            unknown = set(entry["fields"]) - names
            missing = {member["Name"] for member, description in members if not description.strip()}
            if unknown or missing or not members:
                raise ValueError(f"Option coverage for {key}: unknown {sorted(unknown)}, missing {sorted(missing)}")
            body = ["# " + entry["title"], "", entry["intro"], "", f"```go\nimport \"{package['Path']}\"\n```", "",
                    f"[Complete type and methods]({identifier}.md#{slug(declaration['Name'])}) · [Feature guide]({entry['parent']}.md)", ""]
            body += usage(entry, named_examples, safe_file)
            if entry.get("example"):
                body += ["<details>", "<summary>Complete feature example</summary>", "", "This example provides feature context; individual option examples follow below. Adapt its app imports and explicitly supplied services to your project.", "", "{{code " + entry["example"] + "}}", "", "</details>", ""]
            for member, description in members:
                body += ["## " + member["Name"], "", description, ""]
                example = member_examples.get(key + "." + member["Name"])
                if example:
                    body += [example, ""]
                body += ["**Type:** " + code_span(member["Type"]), ""]
            add({"id": "options-" + slug(key), "title": entry["title"], "parent": entry["parent"], "new": True,
                 "source": "\n".join(body), "description": entry["intro"], "optionCount": len(members)})
        owner.setdefault("references", []).append(identifier)
        references.setdefault(owner["section"], []).append(identifier)
    if set(owners) != actual:
        raise ValueError("Guide maps nonexistent public packages: " + str(sorted(set(owners) - actual)))
    if set(options) != option_keys:
        raise ValueError("Options reference names unknown types: " + str(sorted(set(options) - option_keys)))
    for page in field_pages(json.loads((DOCS / "fields.json").read_text()), catalog):
        add(page)
    # Keep reference families in the same learning order as the human guides,
    # not the incidental order in which alphabetical package paths were scanned.
    references = {section: references[section] for section in dict.fromkeys(entry["section"] for entry in manifest) if section in references}
    for section, identifiers in references.items():
        inventory += ["## " + section, "", "| Package | Learn it |", "| --- | --- |"]
        for identifier in identifiers:
            page = pages[identifier]
            owner = owners[page["title"] if page["title"] != "gogo" else "."]
            inventory.append(f"| [{page['title']}]({identifier}.md) | [{pages[owner]['title']}]({owner}.md) |")
        inventory.append("")
    add({"id": "packages", "title": "Go API overview", "source": "\n".join(inventory)})
    return pages, references


def consolidate_pages(pages, sections, revision, extra_page_ids=()):
    """Compose feature pages without discarding source contracts or declarations."""
    destinations, groups = {}, {}
    for section in sections:
        identifier = section["id"]
        if identifier in groups or not re.fullmatch(r"[a-z0-9-]+", identifier):
            raise ValueError("Duplicate or unsafe feature page: " + identifier)
        groups[identifier] = dict(section, parts=[], details=[], references=[])
        for source, title in section["sources"]:
            if source not in pages or source in destinations:
                raise ValueError("Unknown or duplicate consolidated source: " + source)
            destinations[source] = identifier
            groups[identifier]["parts"].append((source, title))
        for kind in ("details", "references"):
            for source in section.get(kind, []):
                if source not in pages or source in destinations:
                    raise ValueError("Unknown or duplicate consolidated source: " + source)
                if kind == "references" and not pages[source].get("api") or kind == "details" and not pages[source].get("parent"):
                    raise ValueError("Invalid consolidated source kind: " + source)
                destinations[source] = identifier
                groups[identifier][kind].append((source, pages[source]["title"]))
    # Explicit placement (for example Admin Accounts) wins over package ownership.
    for source, page in pages.items():
        parent = page.get("parent")
        if parent and source not in destinations:
            if parent not in destinations:
                raise ValueError("Missing consolidated parent: " + parent)
            target = destinations[parent]
            destinations[source] = target
            groups[target]["details"].append((source, page["title"]))
        for reference in page.get("references", []):
            if reference in destinations:
                continue
            if source not in destinations:
                raise ValueError("Invalid consolidated API owner: " + source)
            target = destinations[source]
            destinations[reference] = target
            groups[target]["references"].append((reference, pages[reference]["title"]))
    if set(pages) != set(destinations):
        raise ValueError("Unmapped consolidated sources: " + str(sorted(set(pages) - set(destinations))))
    page_sources = {p["file"]: p["id"] for p in pages.values() if "file" in p}
    prepared, anchors = {}, {}
    heading = re.compile(r"^(#{1,6}) (.+)$", re.M)
    for source, page in pages.items():
        body = page["source"]
        source_path = page.get("file", "docs/" + source + ".md")
        known_ids = set(pages) | set(extra_page_ids)
        body = rewrite_links(body, source_path, page_sources, revision, known_ids)
        if page.get("recipe"):
            recipe = rewrite_links(page["recipe"], "docs/recipes.md", page_sources, revision, known_ids)
            heading_line, _, contract = body.partition("\n")
            if not heading_line.startswith("# "):
                raise ValueError("Missing technical article heading: " + source)
            # The readable request flow is in the recipe. Keep the original
            # diagram available to copy without showing raw graph syntax first.
            contract = re.sub(
                r"^```mermaid\n.*?^```$",
                r"<details>\n<summary>Request flow diagram source (Mermaid)</summary>\n\n\g<0>\n\n</details>",
                contract, flags=re.M | re.S,
            )
            body = f"{heading_line}\n\n{recipe}\n\n## Behavior and limits\n\n{contract.lstrip()}"
        body = expand(body, revision, page_sources, known_ids)
        seen, mapping = {}, {}

        def stamp(match):
            level, title = len(match[1]), match[2]
            explicit = re.search(r"\s+\{#([^}]+)\}$", title)
            plain = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title)
            natural = slug(re.sub(r"[`*_]", "", plain))
            original = explicit[1] if explicit else natural
            count = seen.get(original, 0)
            seen[original] = count + 1
            if count:
                original += "-" + str(count)
            anchor = source if level == 1 else source + "-" + original
            mapping[original] = anchor
            label = title[:explicit.start()] if explicit else title
            return match[1] + " " + label + " {#" + anchor + "}"

        prepared[source] = outside_fences(body, lambda text: heading.sub(stamp, text))
        mapping[""] = source
        mapping["in-this-feature"] = "details" if groups[destinations[source]]["details"] else source
        mapping["go-api-reference"] = "api-reference" if groups[destinations[source]]["references"] else source
        anchors[source] = mapping

    def destination(source, fragment=""):
        return destinations[source] + ".md#" + anchors[source].get(fragment, source + "-" + fragment)

    result = {}
    for identifier, group in groups.items():
        single_source = group["parts"][0][0] if len(group["parts"]) == 1 else None

        def render(source, title, folded=False):
            body = prepared[source]

            def relink(match):
                parts = urlsplit(match[2])
                if parts.scheme or parts.netloc:
                    return match[0]
                target = parts.path.removesuffix(".md") if parts.path else source
                if target not in destinations:
                    return match[0]
                return "[" + match[1] + "](" + destination(target, parts.fragment) + ")"

            body = outside_fences(body, lambda text: LINK.sub(relink, text))

            def nest(match):
                level = len(match[1])
                if level == 1:
                    return "" if folded or source == single_source else "## " + title + " {#" + source + "}"
                if source == single_source and not folded:
                    return match[0]
                return "#" * min(6, level + (2 if folded else 1)) + " " + match[2]

            body = outside_fences(body, lambda text: heading.sub(nest, text)).strip()
            if folded:
                return '<details>\n<summary>' + html.escape(title) + '</summary>\n\n#### ' + title + ' {#' + source + '}\n\n' + body + '\n\n</details>'
            return body

        body = ["# " + group["title"] + " {#" + (single_source or "page-" + identifier) + "}"]
        body.extend(render(source, title) for source, title in group["parts"])
        if group["details"]:
            body += ["## Details {#details}", "Expand a feature for its full behavior, constraints and failure cases."]
            body.extend(render(source, title, True) for source, title in group["details"])
        if group["references"]:
            body += ["## API reference {#api-reference}", "Public Go declarations for this feature. Expand a package or use search to find a symbol."]
            body.extend(render(source, title, True) for source, title in group["references"])
        result[identifier] = {"id": identifier, "title": group["title"], "source": "\n\n".join(body),
                              "description": group["title"] + " features, examples and API reference."}
    routes = {source: {"page": destinations[source], "anchor": source, "anchors": anchors[source]} for source in pages}
    return result, routes


def focused_pages(sources, legacy_sections, revision):
    """Give each guide, contract and package a page; retain historical deep links."""
    original = {key: value for key, value in sources.items() if not value.get("new")}
    _, previous = consolidate_pages(original, legacy_sections, revision, sources)
    sections = [{"id": key, "title": page["title"], "sources": [[key, page["title"]]]}
                for key, page in sources.items()]
    pages, routes = consolidate_pages(sources, sections, revision)
    for key, source in sources.items():
        pages[key].update({name: source[name] for name in ("parent", "references", "api", "description", "navGroup") if name in source})
    for section in legacy_sections:
        for key in section.get("details", []):
            pages[key]["parent"] = section["id"]
        for reference in section.get("references", []):
            for page in pages.values():
                if reference in page.get("references", []):
                    page["references"] = [r for r in page["references"] if r != reference]
            pages[section["id"]].setdefault("references", []).append(reference)
    for source, old in previous.items():
        aliases = routes[old["page"]].setdefault("legacyAnchors", {})
        for anchor in old["anchors"].values():
            if anchor not in ("details", "api-reference"):
                aliases[anchor] = {"page": source, "anchor": anchor}
        aliases["page-" + old["page"]] = {"page": old["page"], "anchor": old["page"]}
    return pages, routes


def connect_guides(pages):
    """Connect technical articles with their guide and package using the navigation ownership."""
    related = {}
    for key, page in pages.items():
        if key.startswith("detail-"):
            parent = page["parent"]
            related.setdefault(parent, []).append(key)
            page["source"] += f"\n\n[Back to {pages[parent]['title']}]({parent}.md)"
    for key, page in pages.items():
        links = sorted(related.get(key, []), key=lambda item: pages[item]["title"])
        links.extend(page.get("references", []))
        if not links:
            continue
        items = [f"- [{pages[item]['title']}]({item}.md)" for item in links]
        page["source"] += '\n\n<div className="related-guides">\n\n**Related guides and reference**\n\n'
        page["source"] += "\n".join(items) + "\n\n</div>"


def generate():
    manifest = json.loads((DOCS / "navigation.json").read_text())
    catalog = json.loads(subprocess.check_output(["go", "run", "./docs/tools/catalog"], cwd=ROOT, text=True))
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    source_pages, _ = collect_pages(manifest, catalog, revision)
    labels = json.loads((DOCS / "labels.json").read_text())
    guide_ids = {item["id"] for item in manifest}
    for key, page in source_pages.items():
        if key in guide_ids:
            continue
        if key in labels:
            page["title"] = labels[key]
        elif page.get("parent") and page.get("file"):
            page["title"] = Path(page["file"]).stem.replace("_", " ").capitalize()
            if page["title"] == "Readme":
                page["title"] = "Contracts"
    sections = json.loads((DOCS / "sections.json").read_text())
    pages, routes = focused_pages(source_pages, sections, revision)
    for key in guide_ids:
        if key in labels:
            pages[key]["sidebarLabel"] = labels[key]
    tree = json.loads((DOCS / "tree.json").read_text())
    sidebars = compile_tree(tree, pages)
    connect_guides(pages)
    content = OUTPUT / "content"
    content.mkdir(parents=True, exist_ok=True)
    # Remove only obsolete generated Markdown, never caller-selected directories.
    for path in content.glob("*.md"):
        if path.stem not in pages:
            path.unlink()
    for page in pages.values():
        body = page["source"]
        frontmatter = {"title": page["title"], "slug": "/" + page["id"], "pagination_label": page.get("sidebarLabel", page["title"])}
        lookup = {"template-vocabulary": "Find a tag or filter", "settings": "Find an environment variable"}.get(page["id"])
        if page.get("api"):
            lookup = "Find a symbol in " + page["title"]
        if lookup:
            frontmatter.update(lookup=lookup, toc_max_heading_level=2)
        if page.get("description"):
            frontmatter["description"] = page["description"]
        # JSON string values are valid YAML and safely quote metadata.
        header = "\n".join(key + ": " + json.dumps(value) for key, value in frontmatter.items())
        (content / (page["id"] + ".md")).write_text("---\n" + header + "\n---\n\n" + body.rstrip() + "\n")
    (OUTPUT / "sidebars.json").write_text(json.dumps(sidebars, indent=2) + "\n")
    (OUTPUT / "routes.json").write_text(json.dumps(routes, indent=2) + "\n")
    catalog_examples = DOCS / "snippets" / "catalog"
    storefront = {
        "model": extract_example((catalog_examples / "models.go").read_text(), "model-struct"),
        "publish": extract_example((catalog_examples / "queries.go").read_text(), "publish-product"),
        "serializer": (DOCS / "snippets/storefront/apps/catalog/serializers.go.txt").read_text().strip(),
    }
    (OUTPUT / "storefront.json").write_text(json.dumps(storefront, indent=2) + "\n")
    summary = {"version": catalog["Version"], "sourceRevision": revision, "pages": len(pages), "sourceDocuments": len(source_pages), "featureGuides": len(manifest),
               "technicalGuides": sum("parent" in p for p in source_pages.values()), "publicPackages": len(catalog["Packages"]),
               "declarations": sum(len(p["Declarations"]) for p in catalog["Packages"]), "settings": len(catalog["Settings"]),
               "optionPages": sum("optionCount" in p for p in source_pages.values()),
               "fieldPages": sum("fieldKind" in p for p in source_pages.values()),
               "explainedOptions": sum(p.get("optionCount", 0) for p in source_pages.values())}
    (OUTPUT / "coverage.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    generate()
