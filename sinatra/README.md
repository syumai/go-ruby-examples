# Sinatra on go-ruby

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

In another shell try

```sh
curl 'http://127.0.0.1:9292/?name=Ruby'
```

The separate [database example](databases/) has its own commands.

## Test

After building, run the HTTP tests with Python 3.10+ (standard library).

```sh
make test
```
