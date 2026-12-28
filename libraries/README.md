# Ruby library examples

Use an installed [gruby](https://github.com/syumai/go-ruby#gruby), GNU Make, tar and gzip. Copy this directory anywhere.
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

This runs seven scripts in separate gruby processes. To run a single example,

```sh
make run FILE=storage.rb
```

The SQLite database is private to the guest.

## Test

`make test` runs the same scripts and fails on the first error.

Keep LICENSE, LICENSE.minitest and all bundled notices with copies.
The original colorize source gem and GPL are included in guest.tar.gz.
