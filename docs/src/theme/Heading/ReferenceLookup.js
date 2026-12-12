import React, {useState} from 'react';
import {useDoc} from '@docusaurus/plugin-content-docs/client';
import Link from '@docusaurus/Link';
import styles from './lookup.module.css';

// Use the same headings and target IDs as the document. Methods are level four
// and still searchable when the page outline only shows top-level sections.
export default function ReferenceLookup() {
  const {frontMatter, toc} = useDoc();
  const [query, setQuery] = useState('');
  const label = frontMatter.lookup;
  if (!label) return null;

  const search = query.trim().toLowerCase();
  const hits = search
    ? toc.filter(item => item.level >= 3 && item.value.toLowerCase().includes(search))
    : [];
  return (
    <div className={styles.lookup} role="search" aria-label={label}>
      <input type="search" aria-label={label} placeholder={label} value={query}
        onChange={event => setQuery(event.target.value)}
        onKeyDown={event => {
          if (event.key === 'Escape') setQuery('');
        }}
      />
      {search && (
        <>
          <div role="status" className={styles.count}>
            {hits.length ? hits.length + (hits.length === 1 ? ' match' : ' matches') : 'No matches on this page. Try a shorter name.'}
          </div>
          {hits.length > 0 && (
            <ul>
              {hits.map(({id, value}) => (
                <li key={id}><Link to={'#' + id}>{value}</Link></li>
              ))}
            </ul>
          )}
        </>
      )}
    </div>
  );
}
