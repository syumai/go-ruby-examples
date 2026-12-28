GRUBY ?= gruby
export GRUBY
GEMS := .local/gems.grubyext

.PHONY: build prepare run test clean
build: $(GEMS)/gruby-extension.json
	"$$GRUBY" rack build -ext $(GEMS) -o server config.ru

prepare: $(GEMS)/gruby-extension.json
	"$$GRUBY" mod download gems.txt

$(GEMS)/gruby-extension.json: Gemfile.lock
	@if test -d $(GEMS); then rm -r $(GEMS); fi
	mkdir -p .local
	"$$GRUBY" ext build -lock Gemfile.lock -o $(GEMS)

run:
	@exec ./server

test:
	python3 test.py

clean:
	@if test -f server; then rm server; fi
	@if test -d $(GEMS); then rm -r $(GEMS); fi
