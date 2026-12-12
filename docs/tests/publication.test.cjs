const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');

const read = file => fs.readFileSync(path.join(__dirname, '../build', file), 'utf8');
const editions = JSON.parse(read('versions.json'));
const plan = require('../publication.json');
const base = process.env.DOCS_TARGET === 'github-pages' ? '/gogo/' : '/';

test('build contains precisely the editions selected for publication', () => {
  assert.deepEqual(Object.keys(editions), ['current', ...plan.published]);
  assert.deepEqual(JSON.parse(read('version.json')), editions.current);
  if (process.env.DOCS_VERSION !== 'working') assert.equal(editions.current.version, plan.latest);
});

for (const [key, {version, sourceRevision}] of Object.entries(editions)) {
  test(key + ' keeps installation, navigation and search on its own version', () => {
    const prefix = key === 'current' ? '' : 'docs/' + key + '/';
    const pages = prefix || 'docs/';
    if (prefix) {
      assert.equal(key, version);
      assert.deepEqual(JSON.parse(read(prefix + 'version.json')), {version, sourceRevision});
    }
    const intro = read(pages + 'index/index.html');
    assert.ok(intro.includes('href="' + base + pages + 'installation/"'));
    assert.ok(read(pages + 'installation/index.html').includes('gogo/cmd/gogo@' + version));
    if (plan.published.length) assert.ok(intro.includes('aria-label="Documentation version"'));
    const [titles] = JSON.parse(read(prefix + 'search-index.json'));
    assert.ok(titles.documents.some(entry => entry.u === base + pages + 'installation/'));
    for (const {u: url} of titles.documents) {
      assert.ok(url.startsWith(base + pages), url);
      if (!prefix) assert.ok(!plan.published.some(tag => url.startsWith(base + 'docs/' + tag + '/')), url);
    }
  });
}
