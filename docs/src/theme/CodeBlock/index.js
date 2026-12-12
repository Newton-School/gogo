import React from 'react';
import CodeBlock from '@theme-original/CodeBlock';

const labels = {
  sh: 'Terminal', shell: 'Terminal', bash: 'Terminal', console: 'Terminal',
  go: 'Go', sql: 'SQL', json: 'JSON', yaml: 'YAML', toml: 'TOML',
  dotenv: '.env', env: '.env', ini: 'INI', html: 'HTML', http: 'HTTP',
  django: 'Template', mermaid: 'Mermaid',
  docker: 'Dockerfile', dockerfile: 'Dockerfile', text: 'Text',
};

export default function Example(props) {
  const language = props.language || props.className?.match(/language-([\w-]+)/)?.[1];
  const label = props.metastring?.includes('title=') ? undefined : labels[language] || language || 'Example';
  return <CodeBlock {...props} title={props.title || label} />;
}
