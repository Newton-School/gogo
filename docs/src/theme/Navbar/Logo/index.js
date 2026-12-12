import React from 'react';
import {useHistory, useLocation} from '@docusaurus/router';
import useBaseUrl from '@docusaurus/useBaseUrl';
import Link from '@docusaurus/Link';
import Logo from '@theme-original/Navbar/Logo';
import editions from '@site/.generated/editions.json';
import routes from '@site/.generated/edition-routes.json';

function VersionSelector() {
  const history = useHistory();
  const {pathname} = useLocation();
  const base = useBaseUrl('/docs/');
  const [first, second] = pathname.slice(base.length).split('/');
  const selected = Object.hasOwn(editions, first) ? first : 'current';
  const page = selected === 'current' ? first : second;
  if (Object.keys(editions).length === 1) {
    return <Link to="/docs/compatibility/" className="gogo-version">{editions.current.version}</Link>;
  }
  function changeVersion(event) {
    const key = event.target.value;
    const prefix = key === 'current' ? '' : key + '/';
    history.push(base + prefix + (Object.hasOwn(routes[key], page) ? page : 'index') + '/');
  }
  return (
    <select className="gogo-version" aria-label="Documentation version" value={selected} onChange={changeVersion}>
      {Object.entries(editions).map(([key, {version}]) => (
        <option key={key} value={key}>{version}{key === 'current' ? ' · Latest' : ''}</option>
      ))}
    </select>
  );
}

export default function NavbarLogo() {
  const home = useBaseUrl('/');
  const {pathname} = useLocation();
  return <div className="gogo-brand"><Logo />{pathname !== home && <VersionSelector />}</div>;
}
