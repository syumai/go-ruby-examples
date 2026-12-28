# Sinatra database example

## Build

Install [gruby](https://github.com/syumai/go-ruby#the-gruby-command) with Go 1.27.5+ and build from this directory.

```sh
go install github.com/syumai/go-ruby/cmd/gruby@latest
gruby rack build -o server -env APP_ENV=production -env RACK_ENV=production -env GRUBY_LOCAL=1 config.ru
```

gruby downloads the versions in [gems.txt](gems.txt), checks their SHA-256
digests and compiles the application, dependencies and CRuby into `./server`.
GNU Make users can also run `make build`. Rebuild after source changes. Once the Go and gem caches are populated,
`GRUBY_OFFLINE=1 GOPROXY=off make build` works offline. Run `make clean` to remove build outputs.

### Build without external C gems

Run `make build PUREGO=1` or add `-purego` immediately after `gruby rack build`
in the command above. This uses Go bcrypt and in-memory Go SQLite. Use the
same run and test commands for both builds.

## Run

```sh
./server
```

Copy just `server` to another directory or machine with the same OS and
architecture. No gruby, Go, Ruby, gems or source tree are needed at runtime.
`make run` starts the existing binary. The default URL is http://127.0.0.1:9292.
Use `./server -addr 127.0.0.1:9293` for a different port. Stop with Ctrl-C.
Use `./server licenses` to print embedded notices.

The offline profile uses in-memory SQLite. It exercises HTML and XML
parsing, a pipe selector, bcrypt, HMAC and transaction rollback. The app
checks the selected profile. Standard builds load bcrypt 3.1.22 and its compiled bcrypt_ext. Try

```sh
curl --data-urlencode 'html=<main><p class="note">Hello</p></main>' \
     --data-urlencode 'xml=<note id="42"/>' -d secret=demo http://127.0.0.1:9292/notes
curl http://127.0.0.1:9292/notes/42
```

## Test

After building, run the HTTP tests with Python 3.10+ (standard library).

```sh
make test
```

## Optional PostgreSQL and MySQL integration

Run `make integration` here to exercise both real database drivers.
This extra target needs Bash, Docker, OpenSSL CLI and the postgres:17-alpine
and mysql:8.4 images. Docker may pull them if missing. The integration
test starts PostgreSQL 17 and MySQL 8.4 with temporary storage, random
passwords and loopback-only ports. It starts a Sinatra application on a
real HTTP listener, sends requests, then removes its two containers.
No existing database or credentials are required.

The two bound inserts and reads use explicitly granted Go database pools.
The low bcrypt cost and local database transport are for testing only.
