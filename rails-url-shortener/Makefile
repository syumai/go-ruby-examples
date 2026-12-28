GRUBY ?= gruby-shortener
export GRUBY
ADDR ?= 127.0.0.1:9292
export ADDR DATA_DIR

.PHONY: build run test clean
build: clean
	@"$$GRUBY" serve -h >/dev/null 2>&1 || { echo 'Install the locked gruby with serve support (see README)'; exit 1; }
	@"$$GRUBY" -e 'abort "Expected the shortener runtime" unless GRUBY_NATIVE_GEMS["sqlite3"] == "2.9.6" && GRUBY_NATIVE_GEMS["json"] == "2.21.2"'
	mkdir -p .local/results
	tar -xzf guest.tar.gz -C .local
	cp -R host .local/.cache/oss-guest/
	(echo 'ENV["BUNDLE_WITHOUT"] = "development:test"'; cat host/boot.rb) >.local/.cache/oss-guest/host/boot.rb
	touch .local/ready

run:
	@exec ./run

test:
	@test -f .local/ready || { echo 'Run make build first'; exit 1; }
	cd .local && OFFLINE_EXAMPLE=1 python3 ../verify.py

clean:
	@if test -d .local; then rm -r .local; fi
