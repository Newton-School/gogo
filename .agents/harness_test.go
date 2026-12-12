package contributor

import (
	"archive/zip"
	"bytes"
	"go/format"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"

	"golang.org/x/mod/modfile"
	"golang.org/x/mod/module"
	modzip "golang.org/x/mod/zip"
)

func read(t *testing.T, path string) []byte {
	t.Helper()
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return data
}

func TestInstructions(t *testing.T) {
	for link, target := range map[string]string{
		"AGENTS.md": ".agents/AGENTS.md",
		"CLAUDE.md": "AGENTS.md",
		".claude":   ".agents",
	} {
		got, err := os.Readlink(filepath.Join("..", link))
		if err != nil || got != target {
			t.Errorf("%s must link to %s, got %q (%v)", link, target, got, err)
		}
	}
	index := string(read(t, "../AGENTS.md"))
	rules, err := filepath.Glob("rules/*.md")
	if err != nil || len(rules) == 0 {
		t.Fatalf("missing rules: %v", err)
	}
	for _, path := range append(rules, "skills/release/SKILL.md") {
		if len(bytes.TrimSpace(read(t, path))) == 0 || !strings.Contains(index, ".agents/"+filepath.ToSlash(path)) {
			t.Errorf("missing content or root reference for %s", path)
		}
	}
	for _, path := range strings.Split(index, "`") {
		if strings.HasPrefix(path, ".agents/") {
			read(t, filepath.Join("..", path))
		}
	}
}

func TestGoFormatting(t *testing.T) {
	for _, name := range repositoryFiles(t) {
		if !strings.HasSuffix(name, ".go") {
			continue
		}
		source := read(t, filepath.Join("..", name))
		formatted, err := format.Source(source)
		if err != nil {
			t.Errorf("%s: %v", name, err)
		} else if !bytes.Equal(formatted, source) {
			t.Errorf("run gofmt on %s", name)
		}
	}
}

func repositoryFiles(t *testing.T) []string {
	t.Helper()
	output := command(t, "..", "git", "ls-files", "--cached", "--others", "--exclude-standard", "-z")
	return strings.Split(strings.TrimSuffix(output, "\x00"), "\x00")
}

// Feed Go's ZIP writer the unfiltered repository paths. A hand-picked list of
// product files would hide missing module boundaries and accidental additions.
type sourceFile struct {
	name     string
	diskPath string
}

func (f sourceFile) Path() string                 { return f.name }
func (f sourceFile) Lstat() (fs.FileInfo, error)  { return os.Lstat(f.diskPath) }
func (f sourceFile) Open() (io.ReadCloser, error) { return os.Open(f.diskPath) }

func TestModuleBoundaries(t *testing.T) {
	workspace, err := filepath.Abs("../go.work")
	if err != nil {
		t.Fatal(err)
	}
	t.Setenv("GOWORK", workspace)
	for _, dir := range modules {
		name := strings.TrimSuffix(framework+"/"+dir, "/")
		t.Run(name, func(t *testing.T) {
			manifest := filepath.Join("..", dir, "go.mod")
			mod, err := modfile.Parse(manifest, read(t, manifest), nil)
			if err != nil {
				t.Fatal(err)
			}
			if mod.Module == nil || mod.Module.Mod.Path != name || len(mod.Replace) > 0 {
				t.Fatalf("%s must declare %s without replacements", manifest, name)
			}
			var allowed []string
			if dir != "" {
				allowed = append(allowed, framework)
			}
			if dir == "async/redis" {
				allowed = append(allowed, framework+"/async", framework+"/connectors/redis")
			}
			for _, req := range mod.Require {
				dep := req.Mod.Path
				if (dep == framework || strings.HasPrefix(dep, framework+"/")) && !slices.Contains(allowed, dep) {
					t.Errorf("unexpected dependency on %s", dep)
				}
			}
			// A workspace import can succeed even when go.mod omits the dependency.
			const format = "{{if and .Module .Module.Main}}{{.Module.Path}}{{end}}"
			list := command(t, filepath.Join("..", dir), "go", "list", "-deps", "-f", format, "./...")
			for _, dep := range slices.Compact(strings.Fields(list)) {
				if dep != name && !slices.Contains(allowed, dep) {
					t.Errorf("unexpected import from %s", dep)
				}
			}
		})
	}
}

func TestModuleArchives(t *testing.T) {
	paths := repositoryFiles(t)
	for _, dir := range modules {
		name := strings.TrimSuffix(framework+"/"+dir, "/")
		t.Run(name, func(t *testing.T) {
			var files []modzip.File
			for _, path := range paths {
				relative := path
				if dir != "" {
					var ok bool
					relative, ok = strings.CutPrefix(path, dir+"/")
					if !ok {
						continue
					}
				}
				files = append(files, sourceFile{relative, filepath.Join("..", path)})
			}
			var buf bytes.Buffer
			version := module.Version{Path: name, Version: "v1.0.0"}
			if err := modzip.Create(&buf, version, files); err != nil {
				t.Fatal(err)
			}
			archive, err := zip.NewReader(bytes.NewReader(buf.Bytes()), int64(buf.Len()))
			if err != nil {
				t.Fatal(err)
			}
			for _, file := range archive.File {
				rejectContributorPaths(t, file.Name)
			}
			if _, err := fs.Stat(archive, name+"@"+version.Version+"/go.mod"); err != nil {
				t.Fatal(err)
			}
		})
	}
}

func rejectContributorPaths(t *testing.T, path string) {
	t.Helper()
	for _, part := range strings.Split(filepath.ToSlash(path), "/") {
		switch part {
		case ".agents", ".claude", "AGENTS.md", "CLAUDE.md", ".github":
			t.Errorf("contributor file in client output: %s", path)
		}
	}
}

func buildCLI(t *testing.T, root string) string {
	t.Helper()
	binary := filepath.Join(t.TempDir(), "gogo")
	// Build exactly the root module, independently of example and service manifests.
	t.Setenv("GOWORK", "off")
	command(t, root, "go", "build", "-trimpath", "-o", binary, "./cmd/gogo")
	return binary
}

func generateApplication(t *testing.T, binary, root string) string {
	t.Helper()
	t.Setenv("GOWORK", "off")
	tmp := t.TempDir()
	project := filepath.Join(tmp, "consumer")
	command(t, tmp, binary, "startproject", project, "--module", "example.com/consumer")
	useLocalModules(t, project, root, "", "connectors/postgres")
	command(t, project, "go", "mod", "tidy")
	command(t, project, "go", "run", "manage.go", "startapp", "catalog")
	command(t, project, "go", "run", "manage.go", "startservice", "sessions")
	return project
}

func TestGeneratedProject(t *testing.T) {
	root, err := filepath.Abs("..")
	if err != nil {
		t.Fatal(err)
	}
	binary := buildCLI(t, root)
	executable := read(t, binary)
	for _, path := range []string{"AGENTS.md", "skills/release/SKILL.md"} {
		if bytes.Contains(executable, read(t, path)) {
			t.Errorf("CLI includes %s", path)
		}
	}
	project := generateApplication(t, binary, root)
	if err := filepath.WalkDir(project, func(path string, entry fs.DirEntry, err error) error {
		if err == nil {
			rejectContributorPaths(t, path)
		}
		return err
	}); err != nil {
		t.Fatal(err)
	}
}
