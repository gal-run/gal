# GAL, the product part of questions 001 to 006, 008, 009, 011 and 012. Needs Rust 1.80, Go 1.26 and Node 24.
.DEFAULT_GOAL := help
.PHONY: help build test run

help: ## list the targets
	@awk -F':.*## ' '/^[a-z]+:.*## /{printf "  %-6s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## the gal command, the registry service and the web app
	cd cli && cargo build --release --locked
	cd services/registry && go build -buildvcs=false -o registry .
	cd web && npm ci --no-fund --no-audit && npm run build

test: build ## the tests of all three; the web app's run against the real service
	cd cli && cargo test --locked
	cd services/registry && go vet ./... && go test ./...
	cd web && npm test

run: build ## the service and the web app, on http://127.0.0.1:3000 (Ctrl+C stops both)
	@services/registry/registry & service=$$!; trap 'kill $$service 2>/dev/null' EXIT INT TERM; cd web && npm start
