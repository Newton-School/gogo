const fs = require('node:fs/promises');
const path = require('node:path');

// Published paths from the previous GitHub Pages site.
const previousGuides = {
  'getting-started/installation': 'installation',
  'getting-started/create-project': 'quickstart',
  'framework/features': 'features',
  'framework/package-index': 'packages',
  'framework/contrib-cross-cutting': 'contrib',
  'framework/project-layout': 'structure',
  'framework/settings': 'configuration',
  'data/models-fields': 'models',
  'data/orm-queries': 'queries',
  'data/migrations': 'migrations',
  'web/http': 'routing',
  'web/admin': 'admin-wiring',
  'web/api': 'api',
  'web/auth': 'auth',
  'web/forms-templates-static': 'forms',
  'background/queues-workers': 'async-wiring',
  'operations/testing-cli': 'testing',
  'operations/deployment': 'deployment',
};

// Old document URLs remain entry points, not extra articles or search results.
module.exports = function consolidatedPages(context) {
  return {
    name: 'gogo-consolidated-pages',
    getClientModules() {
      return [path.join(context.siteDir, 'src', 'feature-links.js')];
    },
    async postBuild({outDir, baseUrl}) {
      const editions = require('../.generated/editions.json');
      await fs.writeFile(path.join(outDir, 'version.json'), JSON.stringify(editions.current) + '\n');
      await fs.writeFile(path.join(outDir, 'versions.json'), JSON.stringify(editions) + '\n');
      for (const [source, page] of Object.entries(previousGuides)) {
        await fs.access(path.join(outDir, 'docs', page, 'index.html'));
        const output = path.join(outDir, source);
        const target = `${baseUrl}docs/${page}/`;
        await fs.mkdir(output, {recursive: true});
        await fs.writeFile(path.join(output, 'index.html'), `<!doctype html><html lang="en">
<head><meta charset="utf-8"><title>Documentation moved</title>
<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=${target}">
<link rel="canonical" href="${target}"></head>
<body><a href="${target}">Continue to the Gogo documentation</a></body></html>`);
      }
      const fonts = path.join(outDir, 'assets', 'fonts');
      await fs.mkdir(fonts, {recursive: true});
      for (const dependency of ['@fontsource-variable/inter', '@fontsource/ibm-plex-mono']) {
        const name = path.basename(dependency);
        await fs.copyFile(path.join(context.siteDir, 'node_modules', dependency, 'LICENSE'),
          path.join(fonts, name + '-LICENSE.txt'));
      }
      const editionsRoutes = require('../.generated/edition-routes.json');
      for (const [edition, routes] of Object.entries(editionsRoutes)) {
        const prefix = edition === 'current' ? '' : edition + '/';
        if (prefix) {
          const directory = path.join(outDir, 'docs', edition);
          await fs.writeFile(path.join(directory, 'version.json'), JSON.stringify(editions[edition]) + '\n');
          await fs.writeFile(path.join(directory, 'index.html'),
            `<!doctype html><meta http-equiv="refresh" content="0;url=${baseUrl}docs/${prefix}index/"><a href="${baseUrl}docs/${prefix}index/">Open documentation</a>`);
        }
        for (const [source, route] of Object.entries(routes)) {
          if (source === route.page) continue;
          if (![source, route.page, route.anchor].every(value => /^[a-z0-9-]+$/.test(value))) throw new Error('Unsafe documentation redirect');
          const target = `${baseUrl}docs/${prefix}${route.page}/`;
          const data = JSON.stringify({target, anchor: route.anchor, anchors: route.anchors}).replace(/</g, '\\u003c');
          const output = path.join(outDir, 'docs', prefix, source);
          await fs.mkdir(output, {recursive: true});
          await fs.writeFile(path.join(output, 'index.html'), `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Documentation moved</title><link rel="canonical" href="${target}"></head><body><p>This section is now part of <a href="${target}#${route.anchor}">the feature reference</a>.</p><script>const route=${data};let hash='';try{hash=decodeURIComponent(location.hash.slice(1))}catch{}location.replace(route.target+'#'+(Object.hasOwn(route.anchors,hash)?route.anchors[hash]:route.anchor));</script></body></html>`);
        }
      }
    },
  };
};
