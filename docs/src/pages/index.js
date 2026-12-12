import React from 'react';
import {Redirect} from '@docusaurus/router';
import Link from '@docusaurus/Link';
import useBaseUrl from '@docusaurus/useBaseUrl';

export default function Home() {
  const introduction = useBaseUrl('/docs/index/');
  return <><Redirect to={introduction} /><main><Link to={introduction}>Gogo documentation</Link></main></>;
}
