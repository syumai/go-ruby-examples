# Sinatra with PostgreSQL and MySQL

Run from the examples root with sibling go-ruby and ruby-wasm checkouts,
Docker, OpenSSL CLI and the normal Go build dependencies. The integration
test starts PostgreSQL 17 and MySQL 8.4 with temporary storage, random
passwords and loopback-only ports. It starts a Sinatra application on a
real HTTP listener, sends requests, then removes its two containers.
No existing database or credentials are required.

```sh
make database-test
# Also use the native bcrypt extension after preparing the WASI SDK
make -C ../ruby-wasm wasm
make database-native-test
```

The local Gemfile and lock select the native bcrypt build only. The harness
loads Sinatra, Rack and the remaining Ruby dependencies from the examples
repository's verified gems.txt. Set REBUILD_NATIVE=1 to rebuild the native
profile after changing the SDK.

POST /notes extracts text and an ID with Nokogiri, passes bytes through a
pipe monitored by NIO, verifies a bcrypt password and compares OpenSSL HMACs.
The handler issues bound INSERTs to both databases. GET /notes/42 checks the
same Unicode text in both databases. GET /notes/43 checks the missing record.
The startup test also rolls back a PostgreSQL transaction and checks the table.

The application uses explicitly granted Go database pools. The Ruby interfaces
and limitations are documented in [go-ruby](https://github.com/syumai/go-ruby#database-and-gem-adapters).
The low bcrypt cost and local database transport here are for testing only.
