import React from 'react';

export function Arrow({diagonal = false}) {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={diagonal ? 'M5 19 19 5M6 5h13v13' : 'M3 12h17m-7-7 7 7-7 7'} />
    </svg>
  );
}

export function GitHub() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path d="M12 .3a12 12 0 0 0-3.79 23.39c.6.11.82-.26.82-.58v-2.23c-3.34.73-4.04-1.41-4.04-1.41-.55-1.39-1.34-1.76-1.34-1.76-1.09-.75.08-.73.08-.73 1.21.09 1.84 1.24 1.84 1.24 1.07 1.83 2.81 1.3 3.49.99.11-.77.42-1.3.76-1.6-2.67-.3-5.47-1.33-5.47-5.93 0-1.31.47-2.38 1.24-3.22-.12-.3-.54-1.52.12-3.18 0 0 1.01-.32 3.3 1.23a11.48 11.48 0 0 1 6.01 0c2.29-1.55 3.3-1.23 3.3-1.23.66 1.66.24 2.88.12 3.18a4.64 4.64 0 0 1 1.24 3.22c0 4.61-2.81 5.62-5.49 5.92.43.37.82 1.11.82 2.24v3.27c0 .32.22.7.83.58A12 12 0 0 0 12 .3Z" />
    </svg>
  );
}

export function CopyIcon({done}) {
  return (
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {done ? <path d="m4 12 5 5L20 6" /> : <>
        <rect x="8" y="8" width="13" height="13" rx="2.5" />
        <path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v9a1 1 0 0 0 1 1h1" />
      </>}
    </svg>
  );
}

const drawings = {
  Core: <>
    <path fill="var(--block)" d="m5 34 23-12 23 12v4L28 50 5 38z" />
    <path d="m5 34 23 12 23-12m-23 12v4" />
    <path fill="var(--paper)" d="m5 25 23-12 23 12v4L28 41 5 29z" />
    <path d="m5 25 23 12 23-12m-23 12v4" />
    <path fill="var(--block)" d="m5 16 23-12 23 12v4L28 32 5 20z" />
    <path fill="var(--tint)" d="m5 16 23-12 23 12-23 12z" />
    <path d="M28 28v4m-1-19-5 3 5 3m3-6 5 3-5 3" />
  </>,
  Admin: <>
    <rect x="8" y="12" width="43" height="36" rx="4" fill="var(--block)" />
    <rect x="4" y="8" width="43" height="36" rx="4" fill="var(--paper)" />
    <path d="M8 8h35a4 4 0 0 1 4 4v6H4v-6a4 4 0 0 1 4-4Z" fill="var(--tint)" />
    <path d="M17 18v26m-8-31h.4m4.1 0h.4m4.1 0h.4M10 24h2m-2 5h2m-2 5h2m11-9h16m-16 6h10m-10 6h14" />
  </>,
  Async: <>
    <path d="M14 20v15q0 6 6 6h12m10-5V21q0-6-6-6H24m4-4-4 4 4 4m0 18 4 4-4 4" />
    <path fill="var(--block)" d="m14 3 10 6v11l-10 6-10-6V9Zm28 27 10 6v11l-10 6-10-6V36Z" />
    <path fill="var(--tint)" d="m14 3 10 6-10 6L4 9Zm28 27 10 6-10 6-10-6Z" />
    <path d="M14 15v11m28 16v11" />
  </>,
};

export function ModuleIcon({name}) {
  return (
    <svg width="56" height="56" viewBox="0 0 56 56" stroke="currentColor" fill="none"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {drawings[name]}
    </svg>
  );
}
