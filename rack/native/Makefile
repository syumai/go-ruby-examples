GRUBY ?= gruby
export GRUBY
GEMS := .local/gems.grubyext

.PHONY: build prepare run test clean extensions
build: extensions
	"$$GRUBY" rack build -ext $(GEMS) -o server config.ru

prepare: extensions
	"$$GRUBY" mod download gems.txt

extensions:
	@set -eu; mkdir -p .local; \
	cli=$$(command -v "$$GRUBY"); \
	key=$$(go tool buildid "$$cli"; cksum Gemfile.lock); \
	if test -f $(GEMS)/gruby-extension.json && test -f .local/sdk-id && test "$$key" = "$$(cat .local/sdk-id)"; then exit 0; fi; \
	if test -d $(GEMS); then rm -r $(GEMS); fi; \
	"$$GRUBY" ext build -lock Gemfile.lock -o $(GEMS); \
	printf '%s\n' "$$key" >.local/sdk-id

run:
	@exec ./server

test:
	python3 test.py

clean:
	@if test -f server; then rm server; fi
	@if test -d $(GEMS); then rm -r $(GEMS); fi
