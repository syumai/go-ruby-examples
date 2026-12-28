.DEFAULT_GOAL := run
EXAMPLE := libraries
# Offline commands. Keep all extracted files under this example.
export CGO_ENABLED := 0
export GOWORK := off
export GOENV := off
export GOPROXY := off
export GOSUMDB := off
export GOTOOLCHAIN := local
export GOFLAGS := -mod=vendor -buildvcs=false -trimpath
export GOTELEMETRY := off
ADDR ?= 127.0.0.1:9292
export EXAMPLE
flags = $(shell cd .local/vendor/github.com/syumai/go-ruby && sh flags.sh)
.PHONY: run test build stage clean
.local/ready: runtime.tar.gz guest.tar.gz
	mkdir -p .local
	@if test -f .local/ready; then rm -r .local && mkdir .local; fi
	tar -xzf runtime.tar.gz -C .local
	tar -xzf guest.tar.gz -C .local
	touch $@

clean:
	@if test -d .local; then rm -r .local; fi
build: .local/ready
	@cd .local && go build $(flags) -o gruby ./cmd/gruby
run test: build
	@set -e; for file in $(if $(FILE),$(FILE),*.rb); do \
		test -f "$$file"; echo "$$file"; \
		.local/gruby -root .local/app -e "require '/setup'; require 'rubygems'" -e "$$(cat "$$file")"; \
	done
