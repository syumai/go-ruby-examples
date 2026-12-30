guest := app
include rails/assets.mk
GRUBY ?= gruby
# Use the same per-package compiler flags as the pinned gruby module.
FLAGS ?= $(shell sh "$$(go list -mod=readonly -f '{{.Dir}}' github.com/syumai/go-ruby)/flags.sh")
.PHONY: prepare build test suites
prepare: gruby
	rm -rf app/vendor app/rails app/rack app/roda app/sinatra
	"$(GRUBY)" gem install -dir app/vendor gems.txt
	cp gems.txt app/gems.txt
	for dir in rack roda sinatra; do mkdir -p app/$$dir; cp $$dir/*.ru app/$$dir/; if test -f $$dir/app.rb; then cp $$dir/app.rb app/$$dir/; fi; done
	mkdir -p app/rails
	cp -R rails/config.ru rails/app rails/db rails/config rails/tmp rails/log rails/Gemfile app/rails/
	$(copy_hotwire)
build: prepare
	CGO_ENABLED=0 go build $(FLAGS) -o bin/serve .
test: prepare
	CGO_ENABLED=0 go test $(FLAGS) -count=1 -v .
suites: prepare
	python3 prepare.py
	python3 suites.py

.PHONY: libraries bench verify gruby
gruby:
	@"$(GRUBY)" -v
libraries: prepare
	"$(GRUBY)" -root app -e 'load "/versions.rb"'
	"$(GRUBY)" run libraries/main.rb
bench: prepare
	CGO_ENABLED=0 go test $(FLAGS) -run '^$$' -bench . -benchtime=20x -benchmem -count=3 .
verify: test libraries suites

.PHONY: restart
restart: build
	python3 restart_test.py

.PHONY: shortener shortener-build shortener-test
shortener: shortener-build
shortener-build: gruby
	python3 rails-url-shortener/prepare.py
	GRUBY_VM_PACKAGE=p14 bash rails-url-shortener/native.sh .cache/oss-guest/url/Gemfile.lock .cache/locked-sdk
shortener-test: shortener
	GRUBY=.cache/locked-sdk/current/go-ruby/bin/gruby python3 rails-url-shortener/verify.py

.PHONY: native-plan native-compat
native-plan: gruby
	python3 compatibility/run.py --plan
native-compat: gruby
	python3 compatibility/run.py

.PHONY: database-test
database-test: prepare
	bash sinatra/databases/test.sh go test $(FLAGS) -count=1 -v ./sinatra/databases

.PHONY: database-native-test
database-native-test: prepare
	bash sinatra/databases/native.sh

.PHONY: bcrypt-spec nio-spec bcrypt-release-spec
bcrypt-release-spec: gruby
	bash compatibility/bcrypt-release-spec.sh

bcrypt-spec:
	bash compatibility/bcrypt-spec.sh
nio-spec: gruby
	bash compatibility/nio-spec.sh

STANDARD_EXAMPLES := rack roda sinatra sinatra/databases rails libraries
.PHONY: check-examples
check-examples: gruby
	@set -e; for dir in $(STANDARD_EXAMPLES); do "$(GRUBY)" mod download "$$dir/gems.txt"; done
	python3 tools/check_offline.py $(STANDARD_EXAMPLES)

.PHONY: check-native
check-native: gruby
	$(MAKE) -C rack/native prepare
	python3 tools/check_offline.py rack/native
