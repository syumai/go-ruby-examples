# Rails 8.1.4.1 on CRuby 4.1.0

Use an installed [gruby](https://github.com/syumai/go-ruby#gruby) with
`gruby serve` support, GNU Make, tar and gzip. Copy this directory anywhere.
All commands below run here, offline. No Go toolchain or system Ruby is required.

## Build

```sh
make build
```

This prepares a fresh `.local/` tree from the application and the bundled
Ruby dependencies in `guest.tar.gz`. Repeat after editing the source.
Keep persistent data outside `.local/`. Use `make clean` to remove it.

## Run

```sh
make run
```

The launcher starts `gruby serve` at http://127.0.0.1:9292. Use
`make run ADDR=127.0.0.1:9293` for another port. Stop with Ctrl-C.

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

The launcher runs config.ru through Rack.
The application boots through bundler/setup, rails/all and Bundler.require.
The launcher sets RAILS_ENV to production. The app generates a random SECRET_KEY_BASE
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
make run DATA_DIR="$HOME/.local/share/gruby-store"
```

To restart, repeat just the last command in the same shell. Reusing the
secret lets Rails read existing cookies. Changing the secret invalidates
cookies while leaving the database intact.

```sh
curl "$url/products"
curl -X PATCH -H 'Content-Type: application/json' -d '{"product":{"name":"Tea"}}' "$url/products/1"
curl -X DELETE "$url/products/1"
```

## Test

After building, run the HTTP tests with Python 3.10+ (standard library).

```sh
make test
```

## Scope

`make test` covers JSON, ERB, sessions, product CRUD and persistence across
two gruby processes. The vendor tree contains a fixed set of gems and
minimal Bundler and Rails specifications. The HTML adapters implement a
subset of Nokogiri and Rails sanitization. Use trusted local inputs. Native
threads, arbitrary dynamic extensions and sockets are unavailable.
