GRUBY ?= gruby
export GRUBY
export FILE

.PHONY: build run test clean
build: clean
	@"$$GRUBY" -h >/dev/null 2>&1 || { echo 'Install gruby'; exit 1; }
	mkdir -p .local/app/libraries
	tar -xzf guest.tar.gz -C .local
	cp -R *.rb .local/app/libraries/
	touch .local/ready

clean:
	@if test -d .local; then rm -r .local; fi

run test:
	@test -f .local/ready || { echo 'Run make build first'; exit 1; }
	@set -eu; \
	if test -n "$$FILE"; then set -- "$$FILE"; else set -- *.rb; fi; \
	for file do \
		test -f ".local/app/libraries/$$file"; echo "$$file"; \
		"$$GRUBY" -root .local/app -e "require '/setup'; require 'rubygems'; load ARGV.shift" "/libraries/$$file"; \
	done
