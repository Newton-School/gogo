import React from 'react';
import Link from '@docusaurus/Link';
import Logo from '@theme-original/Navbar/Logo';
import manifest from '@site/package.json';

export default function NavbarLogo() {
  return (
    <div className="gogo-brand">
      <Logo />
      <Link to="/docs/compatibility/" className="gogo-version" title="Compatibility and upgrades">v{manifest.version}</Link>
    </div>
  );
}
