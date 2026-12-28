guest := .local/app
include assets.mk
GRUBY ?= gruby
export GRUBY

.PHONY: build run test test-browser clean
ifeq ($(PUREGO),1)
build: ; @echo "This application requires the native SQLite profile" >&2; exit 1
else
build:
	@if test -d .local; then rm -r .local; fi
	mkdir -p .local/app/rails
	cp LICENSE .local/app/
	"$$GRUBY" gem install -dir .local/app/vendor gems.txt
	cp -R config.ru Gemfile app config db log tmp .local/app/rails/
	$(copy_hotwire)
	cp -R rails_gems rails_support .local/app/
	mkdir -p .local/app/rails_gems/gems/rails-8.1.4.1
	cp .local/app/vendor/rails-8.1.4.1/MIT-LICENSE .local/app/rails_gems/gems/rails-8.1.4.1/LICENSE
	cp LICENSE.minitest $$(echo .local/app/vendor/minitest-*)/LICENSE
	"$$GRUBY" rack build -root .local/app -o server \
	  -I /rails_support -I '/vendor/*/lib' -env APP_ENV=production -env RACK_ENV=production \
	  -I '/vendor/concurrent-ruby-*/lib/concurrent-ruby' -env RAILS_ENV=production \
	  -env SECRET_KEY_BASE -env GEM_PATH=/rails_gems:/usr/local/lib/ruby/gems/4.1.0 /rails/config.ru

endif

run:
	@exec ./server

test:
	python3 test.py

test-browser:
	node hotwire.test.cjs

clean:
	@if test -d .local; then rm -r .local; fi
	@if test -f server; then rm server; fi
