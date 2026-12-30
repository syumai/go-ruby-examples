.DEFAULT_GOAL := build
BASE_GRUBY ?= gruby
LOCAL_GRUBY := $(CURDIR)/.runtime/current/go-ruby/bin/gruby
GRUBY ?= $(if $(wildcard .runtime/current/go-ruby/bin/gruby),$(LOCAL_GRUBY),gruby-shortener)
export GRUBY
export GRUBY_VM_PACKAGE := p14
GUEST := .local/.cache/oss-guest
BUNDLER_SHA := 1f76de64e7c5b5260d5e144f3f709a4369286f9154af08b3199702639860bb3b

.PHONY: runtime build run test test-full clean
runtime:
	GRUBY="$(BASE_GRUBY)" bash native.sh

build:
	@"$$GRUBY" -e 'abort "Expected the shortener runtime" unless GRUBY_NATIVE_GEMS["sqlite3"] == "2.9.6" && GRUBY_NATIVE_GEMS["json"] == "2.21.2"'
	@if test -d .local; then rm -r .local; fi
	mkdir -p .local/results $(GUEST)/usr/share
	cp -R url host rails_support LICENSE $(GUEST)/
	cp -R zoneinfo $(GUEST)/usr/share/
	(echo 'ENV["BUNDLE_WITHOUT"] = "development:test"'; cat host/boot.rb) >$(GUEST)/host/boot.rb
	"$$GRUBY" gem install -dir $(GUEST)/locked -platform arm64-darwin \
	  -exclude brakeman,bundler-audit,rubocop-rails-omakase -bundler-sha256 $(BUNDLER_SHA) url/Gemfile.lock
	cp LICENSE.net-http-persistent $(GUEST)/locked/gems/bundler-4.0.9/lib/bundler/vendor/net-http-persistent/LICENSE
	cp LICENSE.minitest $$(echo $(GUEST)/locked/gems/minitest-*)/LICENSE
	"$$GRUBY" rack build -root $(GUEST) -o server -env RAILS_ENV=production \
	  -env RACK_ENV=production -env SECRET_KEY_BASE -I /locked/gems/rack-3.2.7/lib \
	  -I /locked/gems/json-2.21.2/lib /host/config.ru

run:
	@exec ./server

test:
	cd .local && OFFLINE_EXAMPLE=1 python3 ../verify.py

# Keep development tools out of the deployable executable.
test-full: GUEST := .local/full/.cache/oss-guest
test-full:
	@if test -d .local/full; then rm -r .local/full; fi
	mkdir -p .local/full/results $(GUEST)/usr/share
	cp -R url host rails_support LICENSE $(GUEST)/
	cp -R zoneinfo $(GUEST)/usr/share/
	"$$GRUBY" gem install -dir $(GUEST)/locked -platform arm64-darwin \
	  -bundler-sha256 $(BUNDLER_SHA) url/Gemfile.lock
	cd .local/full && python3 ../../verify.py

clean:
	@if test -d .local; then rm -r .local; fi
	@if test -f server; then rm server; fi

.PHONY: test-lock
test-lock:
	@set -eu; work=$$(mktemp -d); trap 'rm -rf "$$work"' EXIT; \
	cp url/Gemfile url/Gemfile.lock check_lock.rb "$$work/"; \
	export GRUBY_GEM_PLATFORM=arm64-darwin GRUBY_BUNDLER_SHA256=$(BUNDLER_SHA); \
	unset GRUBY_BUNDLE_WITH GRUBY_BUNDLE_WITHOUT; \
	"$(BASE_GRUBY)" run "$$work/check_lock.rb"; \
	GRUBY_BUNDLE_PRUNE=1 GRUBY_BUNDLE_WITHOUT=development:test "$(BASE_GRUBY)" run "$$work/check_lock.rb"; \
	cmp url/Gemfile "$$work/Gemfile"; cmp url/Gemfile.lock "$$work/Gemfile.lock"
