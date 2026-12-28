# Sinatra database example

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

The offline profile uses in-memory SQLite. It exercises HTML and XML
parsing, a pipe selector, bcrypt, HMAC and transaction rollback. Try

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
