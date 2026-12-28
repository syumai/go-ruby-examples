guest := app
include rails/assets.mk
FLAGS := $(shell cd ../go-ruby && sh flags.sh)
.PHONY: prepare build test suites
prepare:
	python3 fetch.py
	cp gems.txt app/gems.txt
	for dir in rack roda sinatra; do mkdir -p app/$$dir; cp $$dir/*.ru app/$$dir/; if test -f $$dir/app.rb; then cp $$dir/app.rb app/$$dir/; fi; done
	mkdir -p app/rails
	cp -R rails/config.ru rails/app rails/db rails/config rails/tmp rails/log rails/Gemfile app/rails/
	$(copy_hotwire)
build: prepare
	CGO_ENABLED=0 go build $(FLAGS) -o bin/serve .
test: prepare
	CGO_ENABLED=0 go test $(FLAGS) -count=1 -v .
suites: prepare gruby
	python3 prepare.py
	python3 suites.py

.PHONY: libraries bench verify gruby
gruby:
	$(MAKE) -C ../go-ruby gruby
libraries: prepare gruby
	bash libraries.sh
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
	bash rails-url-shortener/native.sh
shortener-test: shortener
	python3 rails-url-shortener/verify.py

.PHONY: native-plan native-compat
native-plan: gruby
	python3 compatibility/run.py --plan
native-compat: gruby
	python3 compatibility/run.py

.PHONY: database-test
database-test: prepare
	bash sinatra/databases/test.sh go test $(FLAGS) -count=1 -v ./sinatra/databases

.PHONY: database-native-test
database-native-test: gruby prepare
	bash sinatra/databases/native.sh

.PHONY: bcrypt-spec nio-spec
bcrypt-spec:
	bash compatibility/bcrypt-spec.sh
nio-spec: gruby
	bash compatibility/nio-spec.sh
