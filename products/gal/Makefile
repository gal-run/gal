# GAL: the command, the service and the web app. Needs Rust 1.80, Go 1.26 and Node 24.
.DEFAULT_GOAL := help
.PHONY: help build test run

help: ## list the targets
	@awk -F':.*## ' '/^[a-z]+:.*## /{printf "  %-6s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## the gal command, the configurations API and the web app
	cd cli && cargo build --release --locked
	cd services/configurations-api && go build -buildvcs=false -o configurations-api .
	cd web && npm ci --no-fund --no-audit && npm run build

test: build ## all tests; those of the web app run against the real service
	cd enforcement && cargo test --locked
	cd cli && cargo test --locked
	cd services/configurations-api && go vet ./... && go test ./...
	cd web && npm test

run: build ## the service and the web app, on http://127.0.0.1:3000 (Ctrl+C stops both)
	@services/configurations-api/configurations-api & service=$$!; trap 'kill $$service 2>/dev/null' EXIT INT TERM; cd web && npm start
