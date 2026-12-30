import next from 'eslint-config-next/core-web-vitals';

const config = [
  ...next,
  {
    // Advice for the React Compiler, which this app does not use.
    rules: {
      'react-hooks/set-state-in-effect': 'warn',
      'react-hooks/preserve-manual-memoization': 'warn',
    },
  },
  { ignores: ['.next/**', 'next-env.d.ts'] },
];

export default config;
