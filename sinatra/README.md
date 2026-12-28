# Sinatra on go-ruby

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

In another shell try

```sh
curl 'http://127.0.0.1:9292/?name=Ruby'
```

The separate [database example](databases/) has its own commands.
