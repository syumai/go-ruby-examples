# Sinatra database example

Copy this directory anywhere. Use Go 1.26+ with GNU Make, tar and gzip.
The first build compiles the bundled CRuby interpreter and may take several
minutes. Go module fetching and toolchain downloads are disabled. No Ruby,
sibling checkout, running service or internet access is required.

```sh
make test
make run
```

The server listens on `127.0.0.1:9292`. Set `ADDR=127.0.0.1:9293` on the
make command to change the port. Stop it with Ctrl-C. Run `make clean` to
remove the generated `.local/` tree. Keep the included licenses and the
notices inside both source archives with any copies.

The offline profile uses in-memory SQLite. It exercises HTML and XML
parsing, a pipe selector, bcrypt, HMAC and transaction rollback. Try

```sh
curl --data-urlencode 'html=<main><p class="note">Hello</p></main>' \
     --data-urlencode 'xml=<note id="42"/>' -d secret=demo http://127.0.0.1:9292/notes
curl http://127.0.0.1:9292/notes/42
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
