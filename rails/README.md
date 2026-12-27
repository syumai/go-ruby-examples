# Rails 8.1.4.1 on CRuby 4.1.0

Run from the repository root with go-ruby checked out beside this project.

```sh
make build
bin/serve rails
```

From another shell, try an ERB view, two visits in one cookie session and
a write followed by a read through Active Record.

```sh
url=http://127.0.0.1:9292
curl "$url/hello/Ruby"
jar=$(mktemp)
curl -c "$jar" "$url/visits"
curl -b "$jar" "$url/visits"
curl -H 'Content-Type: application/json' -d '{"product":{"name":"Coffee"}}' "$url/products"
curl "$url/products/1"
```

The Go host loads config.ru through Rack and detects config/application.rb.
The application boots through bundler/setup, rails/all and Bundler.require.
The host sets RAILS_ENV to production and generates a random SECRET_KEY_BASE
unless one is supplied. Use a stable secret if sessions must survive restarts.
SQLite is linked into Ruby. The schema initializer creates the products table
in the guest filesystem. By default each handler starts from a fresh snapshot
and loses its writes on close. The sample disables background connection reaping and
image variants and uses SQLite's delete journal mode.

## Keep data across restarts

Use a dedicated directory outside the application source tree. The host
mounts it read-write at /data and sets RAILS_DATABASE to
/data/production.sqlite3. Start only one writer per database.

```sh
mkdir -p -m 700 "$HOME/.local/share/gruby-store"
export SECRET_KEY_BASE="$(openssl rand -hex 64)"
bin/serve -data-dir "$HOME/.local/share/gruby-store" rails
```

To restart, repeat just the last command in the same shell. Reusing the
secret lets Rails read existing cookies. Changing the secret invalidates
cookies while leaving the database intact.

```sh
curl "$url/products"
curl -X PATCH -H 'Content-Type: application/json' -d '{"product":{"name":"Tea"}}' "$url/products/1"
curl -X DELETE "$url/products/1"
```

## Trying an existing application

Place a trusted app under app/myapp and run `bin/serve myapp`. Its dependencies
must already be present. The host adds the pinned vendor paths and minimal
[RubyGems specifications](../app/rails_gems/specifications) for Bundler and Rails.
It does not install arbitrary Gemfiles. Check versions and runtime requirements
first. Sockets, native threads and dynamic extensions are unavailable. The
[HTML adapters](../app/rails_support) use Go HTML parsing, bluemonday and
REXML. They implement a subset of Nokogiri and Rails HTML sanitization.
Do not rely on equivalent DOM, CSS, custom sanitizer or HTML5 behavior.
This example is intended for local testing with trusted inputs.

## Tests

`make test` exercises the app through Go HTTP handlers. `make suites` runs
[unchanged upstream files](../app/rails_suites.rb) from the pinned Rails tag.
Coverage includes validation, routing, cookies, view helpers, Arel, paths and
job serialization. The Active Record selection covers Arel plus the SQLite adapter's quoting,
collation and transaction tests. A [test helper](../app/rails_support/sqlite/cases/helper.rb)
boots a single in-memory database for these three upstream files. The HTTP
tests exercise product CRUD, validation and persistence across handlers.
Run `make restart` for a two-process check with a temporary directory.
It checks cookie continuity and runs SQLite integrity checks from Python
after each server stops.
The runner uses serial execution, a Fiber adapter for selected thread APIs,
TZInfo and date compatibility, and explicit Psych ordered map support for
trusted Active Support fixtures. These test helpers are separate from app boot.
