const {themes} = require('prism-react-renderer');
const pages = process.env.DOCS_TARGET === 'github-pages';

/** @type {import('@docusaurus/types').Config} */
module.exports = {
  title: 'Gogo',
  tagline: 'A structured Go backend, from your first app to background workers.',
  url: pages ? 'https://newton-school.github.io' : 'http://localhost:3000',
  baseUrl: pages ? '/gogo/' : '/',
  trailingSlash: true,
  favicon: 'img/gogo.svg',
  plugins: [require.resolve('./tools/consolidated-pages.cjs')],
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  onDuplicateRoutes: 'throw',
  markdown: {
    format: 'detect',
    hooks: {onBrokenMarkdownLinks: 'throw', onBrokenMarkdownImages: 'throw'},
  },
  presets: [['classic', {
    docs: {
      path: '.generated/content',
      sidebarPath: require.resolve('./sidebars.js'),
      showLastUpdateAuthor: false,
      showLastUpdateTime: false,
      beforeDefaultRemarkPlugins: [require('./tools/remark-image-policy.cjs')],
    },
    pages: {beforeDefaultRemarkPlugins: [require('./tools/remark-image-policy.cjs')]},
    blog: false,
    theme: {customCss: require.resolve('./src/css/custom.css')},
    sitemap: false,
  }]],
  themes: [['@easyops-cn/docusaurus-search-local', {
    hashed: true,
    language: ['en'],
    indexBlog: false,
    indexPages: true,
    docsDir: '.generated/content',
    docsRouteBasePath: '/docs',
    highlightSearchTermsOnTargetPage: true,
    searchResultLimits: 8,
    searchResultContextMaxLength: 70,
  }]],
  themeConfig: {
    colorMode: {defaultMode: 'light', respectPrefersColorScheme: true},
    docs: {sidebar: {autoCollapseCategories: true, hideable: true}},
    tableOfContents: {minHeadingLevel: 2, maxHeadingLevel: 3},
    navbar: {
      title: 'Gogo',
      logo: {alt: '', src: 'img/gogo.svg'},
      items: [
        {type: 'docSidebar', sidebarId: 'docsSidebar', label: 'Docs', position: 'left'},
        {type: 'docSidebar', sidebarId: 'adminSidebar', label: 'Admin', position: 'left'},
        {type: 'docSidebar', sidebarId: 'asyncSidebar', label: 'Async', position: 'left'},
      ],
    },
    footer: {
      style: 'light',
      copyright: 'Gogo · MIT license',
    },
    prism: {theme: themes.vsDark, darkTheme: themes.vsDark, additionalLanguages: ['go', 'bash', 'sql', 'diff', 'docker', 'toml']},
  },
};
