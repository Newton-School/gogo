import React, {useEffect, useRef, useState} from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import CodeBlock from '@theme/CodeBlock';
import editions from '@site/.generated/editions.json';
import examples from '@site/.generated/storefront.json';
import {Arrow, CopyIcon, GitHub, ModuleIcon} from '../home/Icons';
import stack from '../home/gogo-stack.webp';
import styles from '../home/home.module.css';

const repository = 'https://github.com/Newton-School/gogo';
const version = editions.current.version;
const install = 'go install github.com/Newton-School/gogo/cmd/gogo@' + version;

function InstallCommand() {
  const [message, setMessage] = useState('');
  const command = useRef(null);
  useEffect(() => {
    if (!message) return undefined;
    const timeout = setTimeout(() => setMessage(''), 2400);
    return () => clearTimeout(timeout);
  }, [message]);

  async function copy() {
    try {
      await navigator.clipboard.writeText(install);
      setMessage('Copied');
    } catch {
      const range = document.createRange();
      range.selectNodeContents(command.current);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      setMessage('Selected. Copy manually.');
    }
  }

  return (
    <div className={styles.install}>
      <span aria-hidden="true">$</span>
      <code ref={command}>{install}</code>
      <button type="button" onClick={copy} aria-label="Copy install command" title="Copy install command">
        <CopyIcon done={message === 'Copied'} />
      </button>
      <span role="status">{message}</span>
    </div>
  );
}

function Hero() {
  return (
    <section className={styles.hero} aria-labelledby="gogo-title">
      <div className={styles.artwork} aria-hidden="true">
        <img src={stack} alt="" width="1254" height="1254" fetchPriority="high" />
      </div>
      <div className={styles.container}>
        <div className={styles.intro}>
          <a className={styles.release} href={repository + '/releases/tag/' + version}>
            <span>{version}</span> Release notes <Arrow diagonal />
          </a>
          <h1 id="gogo-title">Build web apps<br />with <em>Go.</em></h1>
          <p>Gogo brings a typed ORM, migrations, HTTP APIs, an admin site, and background jobs together in one Go framework.</p>
          <div className={styles.actions}>
            <Link className={styles.primary} to="/docs/quickstart/">Get started <Arrow /></Link>
            <a className={styles.secondary} href={repository}><GitHub /> View on GitHub</a>
          </div>
          <InstallCommand />
        </div>
      </div>
    </section>
  );
}

const components = [
  {
    name: 'Core', path: '/docs/index/',
    detail: 'Define models, migrate PostgreSQL schemas, and serve HTTP APIs.',
  },
  {
    name: 'Admin', path: '/docs/admin-wiring/',
    detail: 'Give your team a staff interface with forms, filters, and permissions.',
  },
  {
    name: 'Async', path: '/docs/async-wiring/',
    detail: 'Run background tasks, schedule jobs, and retry failed work with Redis.',
  },
];

function FrameworkLinks() {
  return (
    <nav aria-label="Explore the framework" className={styles.features}>
      <div className={styles.container}>
        {components.map(({name, path, detail}) => (
          <Link key={name} to={path} className={styles.feature}>
            <ModuleIcon name={name} />
            <div>
              <h2>{name} <Arrow /></h2>
              <p>{detail}</p>
            </div>
          </Link>
        ))}
      </div>
    </nav>
  );
}

const steps = [
  {
    title: 'Define a product', file: 'models.go', code: examples.model,
    detail: 'Start with a Go struct. Its schema maps each field to a PostgreSQL column.',
    link: '/docs/quickstart/#quickstart-3-declare-a-model',
  },
  {
    title: 'Publish a draft', file: 'queries.go', code: examples.publish,
    detail: 'Update just the published flag so another editor’s price changes stay intact.',
    link: '/docs/queries/#queries-publish-one-product',
  },
  {
    title: 'Shape the response', file: 'serializers.go', code: examples.serializer,
    detail: 'Choose which fields customers see. Keep the publishing flag private.',
    link: '/docs/tutorial-api/#tutorial-api-1-choose-the-public-representation',
  },
];

function Storefront() {
  const [step, setStep] = useState(0);
  const current = steps[step];
  return (
    <section className={styles.tour} aria-labelledby="tour-title">
      <div className={styles.container}>
        <div className={styles.lesson}>
          <span className={styles.eyebrow}>Storefront tutorial</span>
          <h2 id="tour-title">From model to API.</h2>
          <div className={styles.steps}>
            {steps.map(({title}, index) => (
              <button type="button" key={title} onClick={() => setStep(index)} aria-pressed={step === index}
                aria-controls="storefront-example">
                <span>0{index + 1}</span>{title}<Arrow />
              </button>
            ))}
          </div>
        </div>
        <div className={styles.example} id="storefront-example">
          <CodeBlock key={current.file} language="go" title={'apps/catalog/' + current.file}>
            {current.code}
          </CodeBlock>
          <p aria-live="polite">{current.detail} <Link to={current.link}>See the guide <Arrow /></Link></p>
        </div>
      </div>
    </section>
  );
}

export default function Home() {
  return (
    <Layout title="The Go web framework" noFooter
      description="Build web applications in Go with Gogo. Start with models, migrations and HTTP APIs, then add a staff admin or background workers.">
      <main className={styles.home}>
        <Hero />
        <FrameworkLinks />
        <Storefront />
        <footer className={styles.footer}>
          <div className={styles.container}>
            <span>Gogo · MIT license</span>
            <nav aria-label="Resources">
              <Link to="/docs/index/">Documentation</Link>
              <Link to="/docs/packages/">Go packages</Link>
              <Link to="/docs/showcase/">Showcase</Link>
              <a href={repository}>GitHub <Arrow diagonal /></a>
            </nav>
          </div>
        </footer>
      </main>
    </Layout>
  );
}
