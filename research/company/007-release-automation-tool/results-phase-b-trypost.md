# Phase B result, candidate 3: TryPost (21 December 2026, 22:19 IST): not runnable on this seat

Candidate: TryPost `a4eb1d1` (2026-12-21), AGPL-3.0, Laravel 13. Phase A (static) found 8 of 8 target platforms with publisher code (`results-phase-a.md`).

## Why it was not run

Its own `composer.json` requires PHP `^8.2` but also requires `symfony/css-selector ^8.0` and `symfony/dom-crawler ^8.0` in the runtime section (not only the test section), and Symfony 8
needs **PHP 8.4.1 or newer**. The seat's official Ubuntu 24.04 PHP is 8.3.6. Tried, in order:

1. `composer install` from its lock file: refused (the lock pins Symfony 8.1 packages).
2. `composer update` against PHP 8.3: refused (the root requirements above).
3. `composer update` on a copy of its composer file with the 10 test-only packages removed: refused (the two runtime requirements remain).

Not tried, on purpose: a community-built static PHP 8.4 binary, or a third-party package repository's PHP 8.4. Either is unsigned code from outside the vendor running on a machine that holds credentials. A source build of
PHP 8.4 needs development headers that cannot be installed without root. So TryPost is **not measured**. This is a limit of the environment, not a finding about the tool.

## What was set up and is reusable

PHP 8.3 with the Laravel extensions from unpacked Ubuntu packages, Composer 2, Redis 7, Postgres 16, a Temporal development server (for Postiz).
