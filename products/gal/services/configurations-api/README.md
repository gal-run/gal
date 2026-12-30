# Configurations API

Keeps the reports that `gal send` brings, one per source in each project, and which number of a company's rules each computer has, and answers what our studies know about 27 coding agents. The [web app](../../web/) shows both.

How to run it, its settings and its requests: [For your team](../../docs/service.md).

## How it is built

- **One file for each project**, in one folder. There is no database. The first line of a file is what the list shows, so the list of 1,000 projects reads only their first lines. The service replaces the entry for one computer label or the repository. It writes the updated set to a temporary file and atomically replaces the project file, so readers see a complete set.
- **Only names and answers come in.** A report with a field that isn't listed in [`projects.go`](projects.go) is refused, and so is a line that is too long for a name.
- **Without a token it is for this computer only.** It doesn't start on an address that others can reach, it refuses a page of another site, and it answers only as `localhost`.
- **The tables of the studies are read when it is built** and can't be changed while it runs. Each answer under `/v1/studies/` is the study's own file.
- It makes no requests of its own and uses only Go's standard library.

```
go run .
go test -race ./...
```
