# Rack with native C extensions

This server runs CRuby on wasm64-wasi. It uses four unmodified gems from
[Gemfile.lock](Gemfile.lock). Only their C extensions execute natively.

| Gem | What the example checks |
| --- | --- |
| bcrypt | Verifies a password and rejects a different password at startup |
| websocket-driver | Masks and unmasks a binary payload at startup |
| fast_blank | Uses a default greeting for whitespace, including a full-width space |
| erb | Escapes the name in the HTML response |

The startup checks use fixed demonstration data. The server refuses to
start if the methods come from a different implementation.

## Build

Work in this directory. Install Go 1.27.5+, GNU Make, a C compiler and
linker, and Ruby with RubyGems and mkmf. Linux also needs objcopy.
Set `GRUBY_RUBY` to choose the Ruby that runs extconf.rb. Only build
trusted extensions. Their C code runs with host privileges in both modes.

```sh
go install github.com/syumai/go-ruby/cmd/gruby@v0.2.0
make build
```

Put Go's binary directory on PATH before invoking make. The tested gruby
revision is `4b10d91`. The first build downloads and verifies the source
gems and builds the extension package in `.local/gems.grubyext`. Rack
comes from [gems.txt](gems.txt). Make rebuilds the package when the
gruby build ID or Gemfile.lock changes. No sibling checkout is required.

The default `link` build links the C objects into the server using cgo.
To use the same package with embedded shared libraries, rebuild the server:

```sh
make build GRUBYNATIVE=load
```

The loader needs an executable temporary directory. To switch back, run
`make build GRUBYNATIVE=link`. Run `make clean` before changing the C
toolchain or SDK. After warming the caches, both builds work with
`GRUBY_OFFLINE=1 GOPROXY=off`.

## Run

```sh
./server
```

Open http://127.0.0.1:9292/ or use another terminal:

```sh
curl 'http://127.0.0.1:9292/?name=%3CRuby%3E'
curl http://127.0.0.1:9292/status
```

The status response reports `wasm64-wasi`, the selected mode and all four
gem versions. Stop with Ctrl-C. Move just `server` to a compatible machine.
No Ruby, gruby, compiler, gem directory or package is needed at runtime.

## Test and notices

With Python 3.10+ installed, run the tests after building. They start a
separate copy of the server on a loopback port with an empty PATH.

```sh
make test
GRUBY_SNAPSHOT=2 make test
./server licenses -strict
```

Review the notices under `licenses/native-sdk` and the licenses of any
additional linked libraries before redistribution.
