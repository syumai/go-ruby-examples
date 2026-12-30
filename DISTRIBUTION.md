# Distributing examples and applications

The original examples use the MIT license in LICENSE. Ship that license
and [the notices for the exact Go runtime](https://github.com/syumai/go-ruby/blob/main/DISTRIBUTION.md)
you built, including the embedded CRuby and native components. Include all
applicable dependency notices in your release materials.

## Standalone builds

The generated server or CLI contains the application and its installed
dependencies. Run `./server licenses` or `./examples licenses` to export their
notices. Inspect REVIEW entries and verify source availability obligations
before shipping. The libraries example uses colorize 1.1.0. Keep its
original source gem from the download cache and address GPL requirements.
For [Rack with native C extensions](rack/native/), check the server's own
`licenses -strict` output under `licenses/native-sdk` for gem notices and
the selected link mode. Review vendored C sources and linked libraries too.
The build Ruby is excluded from the server.

The standalone shortener excludes Brakeman, bundler-audit and rubocop-rails-omakase.
Their names remain in the original lockfile. The full developer installation
below is separate.

## Mastodon

The [local Mastodon demo](mastodon/README.md#notices) downloads Mastodon's
AGPLv3 sources and builds a modified Rails application with frontend assets.
This repository contains the integration code and pinned build inputs.
The binary and upstream archives stay local. Review the notices and source
availability for the exact build before sharing it or offering network access.

## What leaves the build machine

* The root-level development server opens app/ at runtime. The full
  URL shortener development workflow uses .cache/oss-guest separately. Sending an executable, container or archive
  with those trees can distribute additional software. Review the actual
  contents of each layer, including application code, RubyGems, zoneinfo,
  examples and test data. The gem staging scripts select code and data and
  can omit license files. Recover notices from the matching source archives.
* The URL shortener is Copyright (c) 2026 Rodzman under MIT. Keep
  [its license](licenses/rails-url-shortener) with upstream code.
  The frozen test installation includes development dependencies even
  when auto-loading is disabled. **Do not ship the test directory as a
  production bundle without review.** Brakeman 8.1.0 uses the
  [Brakeman Public Use License](https://github.com/presidentbeef/brakeman/blob/v8.1.0/LICENSE.md).
  It restricts commercial redistribution and certain services. Remove
  it from the distributed artifact or secure appropriate permission.
  bundler-audit 0.9.3 declares GPL-3.0-or-later. If distributing it,
  address its [license and corresponding source requirements](https://www.gnu.org/licenses/gpl-3.0.html).
  Verify the resulting production profile separately. The frozen tests
  expect all 88 specs.
* The database test links lib/pq, go-sql-driver/mysql and edwards25519.
  Their notices are in licenses/go. When distributing a binary containing
  the MySQL driver, include its MPL-2.0 terms and inform recipients how to
  obtain the covered source. This example uses the unmodified
  [go-sql-driver/mysql v1.11.0 source](https://github.com/go-sql-driver/mysql/tree/v1.11.0).
  Keep the exact source available and supply any covered modifications
  under MPL-2.0. See [sections 3.1–3.3](https://www.mozilla.org/MPL/2.0/).
  Check the binary's actual module list with `go version -m`. The test
  runs separate PostgreSQL and MySQL containers. Review image and server
  licenses if delivering those images to others.
* Native bcrypt profiles need the matching gem notices, including
  [bcrypt 3.1.22](licenses/bcrypt). The pinned Rails profile uses a specific
  Git revision. Include the notices from that build. Fetching an upstream
  lockfile to run tests does not establish permission to ship its contents.

Exclude local caches and development/test trees from release packaging by
default. Recheck the final application bundle and any linked or vendored
code for missing attribution, redistribution restrictions and source offers.
