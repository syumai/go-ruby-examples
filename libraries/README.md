# Ruby library examples

Copy this directory anywhere. Use Go 1.26+ with GNU Make, tar and gzip.
The first build compiles the bundled CRuby interpreter and may take several
minutes. Go module fetching and toolchain downloads are disabled. No Ruby,
sibling checkout, running service or internet access is required.

```sh
make test
make run
```

Both commands run all seven scripts in separate gruby processes. Run a
single script with `make run FILE=storage.rb`. The SQLite database is
private to the guest. Use `make clean` to remove generated files.

Keep LICENSE, LICENSE.minitest and all bundled notices with copies.
The original colorize source gem and GPL are included in guest.tar.gz.
