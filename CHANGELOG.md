# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - Unreleased

### Fixed
- Nested filtering now works inside lists (`many=True`) and plain
  `Serializer` classes. Previously only a single nested `ModelSerializer` was
  filtered, so `?fields=items.name` returned every field of each item.
  **Requests that already use such paths will now get the filtered response.**
- Requests naming both a field and something nested inside it, such as
  `?fields!=province,province.name`, now always give the same result: the
  broader path wins. Previously the result could differ between server
  processes.
- The FAQ now shows the setting names the package actually reads
  (`DRF_NESTEDQUERYFIELDS_*`), and a delimiter that works unescaped in a URL.

### Added
- Declare support for Django 6.1, and add the missing Django 5.2 classifier.
- CI now tests Django 6.0 explicitly, since "latest" has moved on to 6.1.

### Security
- Updated all pinned GitHub Actions to their latest releases. This includes
  `pypa/gh-action-pypi-publish` 1.14.3, which fixes
  [GHSA-5xjx-3w67-w9x9](https://github.com/pypa/gh-action-pypi-publish/security/advisories/GHSA-5xjx-3w67-w9x9).

## [1.0.1] - 2026-05-20

### Fixed
- Declare `Django>=4.2` and `djangorestframework>=3.14` as runtime
  dependencies. Previously `pip install drf-nestedqueryfields` left these
  to the caller, which meant a fresh install failed to import.

### Added
- Expose `__version__` from `drf_nestedqueryfields` for tooling that
  introspects installed package versions.
- PyPI sidebar links to Documentation, Source, Issues, and Changelog.
- CI now tests against Django 4.2 LTS, 5.2 LTS, and the latest release,
  plus declared-floor combinations (Django 4.2 with DRF 3.14 and 3.15) to
  verify the lower bounds work end-to-end rather than just being claimed.

### Security
- Pinned third-party GitHub Actions (`actions/checkout`,
  `actions/setup-python`, `actions/upload-artifact`,
  `actions/download-artifact`, `codecov/codecov-action`,
  `pypa/gh-action-pypi-publish`) to specific commit SHAs across all
  workflows, mitigating supply-chain risk from action tag re-pointing.

## [1.0.0] - 2026-05-20

First release under the new maintainer (forked from
[djangorestframework-queryfields](https://github.com/wimglenn/djangorestframework-queryfields)).

### Added
- Nested field filtering at arbitrary depth using dot notation, e.g.
  `?fields=province.region.name` or `?fields!=province.region.id`.
- Tests covering depth 3-5, malformed specifications, and large numbers of
  non-existent deep paths.
- Documentation page describing the deep-nesting behaviour
  (`docs/deepnesting.rst`).

### Changed
- Recursive tree-based implementation of include/exclude filtering,
  replacing the previous single-level handler.
- `setup.py` metadata: explicit Python 3.11-3.14 and Django 4.2-6.0
  classifiers, `python_requires=">=3.11"`, RST `long_description` content
  type for correct PyPI rendering.

### Fixed
- When a field name appears in both `fields=` and `fields!=`, exclude now
  wins. The intermediate refactor had regressed this behaviour for
  overlapping include/exclude specifications.
