import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";
import reactHooks from "eslint-plugin-react-hooks";

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  // Override default ignores of eslint-config-next.
  globalIgnores([
    // Default ignores of eslint-config-next:
    ".next/**",
    "out/**",
    "build/**",
    "next-env.d.ts",
    // Nested git worktrees (repo convention) contain full copies — don't double-lint.
    "worktrees/**",
    // Vendored, minified three.js build (THREE-LICENSE.txt beside it). Third-party code, and pinned by sha256 in
    // tests/paper-simulation.test.cjs and verification/python/condensate_expansion_3d.py, so it is never edited to suit a lint rule.
    "whitepaper/figures/vendor/**",
  ]),
  {
    // React Compiler advisory diagnostics → warnings, not CI-blocking errors.
    // These flag missed auto-memoization and a state-machine setState-in-effect in
    // the solver UI; the app is functionally correct (the compiler simply skips
    // optimizing those callbacks). Kept visible as warnings for incremental cleanup.
    plugins: {
      "react-hooks": reactHooks,
    },
    rules: {
      "react-hooks/preserve-manual-memoization": "warn",
      "react-hooks/set-state-in-effect": "warn",
    },
  },
]);

export default eslintConfig;
