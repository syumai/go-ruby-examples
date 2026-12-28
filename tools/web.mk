stage: .local/ready
	mkdir -p .local/app/$(EXAMPLE)
	cp -R $(SOURCES) .local/app/$(EXAMPLE)/
	cp runner.go.in .local/main.go
	cp runner_test.go.in .local/main_test.go

build: stage
	@cd .local && go build $(flags) -o serve .

run: build
	cd .local && exec ./serve -addr "$(ADDR)" -data-dir "$(DATA_DIR)"

test: stage
	@cd .local && go test $(flags) -count=1 -v .
