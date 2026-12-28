# Rails 8.1.4.1 on CRuby 4.1.0

## Build

Use Go 1.26+, GNU Make and [gruby](https://github.com/syumai/go-ruby#build-a-standalone-binary)
with `gem install` and `rack build` support. Run here.

```sh
make build
```

gruby downloads the versions in [gems.txt](gems.txt), checks their SHA-256
digests and compiles the application, dependencies and CRuby into `./server`.
Rebuild after source changes. Once the Go and gem caches are populated,
`GRUBY_OFFLINE=1 GOPROXY=off make build` works offline. Keep data outside
the temporary `.local/` directory. Run `make clean` to remove build outputs.

## Run

```sh
./server
```

Copy just `server` to another directory or machine with the same OS and
architecture. No gruby, Go, Ruby, gems or source tree are needed at runtime.
`make run` starts the existing binary. The default URL is http://127.0.0.1:9292.
Use `./server -addr 127.0.0.1:9293` for a different port. Stop with Ctrl-C.
Use `./server licenses` to print embedded notices.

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
./server -data-dir "$HOME/.local/share/gruby-store"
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
two server processes. The vendor tree contains a fixed set of gems and
minimal Bundler and Rails specifications. The HTML adapters implement a
subset of Nokogiri and Rails sanitization. Use trusted local inputs. Native
threads, arbitrary dynamic extensions and sockets are unavailable.
