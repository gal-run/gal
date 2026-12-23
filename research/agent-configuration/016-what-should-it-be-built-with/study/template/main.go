// The project page of the web app, made by a template instead of Next.js: the same words, the same style sheet, and one small script for the copy button.
//
//	page LISTEN SERVICE GLOBALS.CSS
package main

import (
	"encoding/json"
	"html/template"
	"log"
	"net/http"
	"net/url"
	"os"
	"slices"
	"time"
)

type agent struct{ ID, Name string }
type cell struct{ Answer, Why string }
type row struct {
	Name   string
	Files  int
	Agents map[string]cell
}
type report struct {
	Project       string
	Agents        []agent
	Arrives       []row
	Holds         []row
	Documentation string `json:"documentation_read"`
	Fixes         []struct {
		What, Do  string
		IsCommand bool `json:"is_command"`
	}
}
type project struct {
	ID     string
	SentAt string `json:"sent_at"`
	Report report
}
type table struct {
	Title  string
	Rows   []row
	Agents []agent
}

var page = template.Must(template.New("page").Funcs(template.FuncMap{
	"day": func(s string) string {
		t, err := time.Parse(time.RFC3339, s)
		if err != nil {
			t, _ = time.Parse(time.DateOnly, s)
		}
		return t.Format("2 January 2006")
	},
	"mark":  func(a string) string { return map[string]string{"yes": "✓", "partly": "–", "no": "✕"}[a] },
	"table": func(title string, rows []row, agents []agent) table { return table{title, rows, agents} },
}).Parse(`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Project | GAL</title><link rel="stylesheet" href="/globals.css"></head><body>
<aside><div class="brand">gal.run</div><nav aria-label="Main"><a href="/projects" aria-current="page">Projects</a><a href="/agents">Agents</a><a href="/docs">Docs</a></nav></aside>
<main>{{with .Project}}<p class="muted"><a href="/projects">Projects</a></p><h1>{{.Report.Project}}</h1><p class="muted">Sent on {{day .SentAt}}</p>
<section class="fixes"><h2>{{if .Report.Fixes}}{{len .Report.Fixes}} to fix{{else}}Nothing to fix{{end}}</h2>{{if .Report.Fixes}}<ol>{{range .Report.Fixes}}<li><p>{{.What}}</p>
{{if .IsCommand}}<span class="command"><code>{{.Do}}</code><button type="button" data-copy="{{.Do}}">Copy</button></span>{{else}}<p class="muted">{{.Do}}</p>{{end}}</li>{{end}}</ol>{{end}}</section>
{{if .Report.Arrives}}{{template "answers" table "Does it arrive?" .Report.Arrives $.Shown}}{{end}}{{if .Report.Holds}}{{template "answers" table "Does it hold?" .Report.Holds $.Shown}}{{end}}
<form class="add">{{range $.Added}}<input type="hidden" name="with" value="{{.ID}}">{{end}}<label for="with">Thinking of another agent?</label> <select id="with" name="with"><option value="" disabled selected>Choose one</option>{{range $.Others}}<option value="{{.ID}}">{{.Name}}</option>{{end}}</select> <button type="submit">Show it here</button></form>
<p class="note">Read from the settings and from the agents' documentation of {{day .Report.Documentation}}, not tried. <code>gal try</code> tests it on your computer. <a href="/docs/scan">What the answers mean</a></p>{{end}}</main>
<script>document.addEventListener('click', e => { const b = e.target.closest('[data-copy]'); if (b) navigator.clipboard.writeText(b.dataset.copy).then(() => { b.textContent = 'Copied'; setTimeout(() => b.textContent = 'Copy', 1500) }) })</script></body></html>
{{define "answers"}}{{$t := .}}<section><h2>{{.Title}}</h2><div class="table" role="region" aria-label="{{.Title}}" tabindex="0"><table class="answers"><thead><tr><th scope="col"><span class="hidden">What you wrote</span></th>{{range .Agents}}<th scope="col">{{.Name}}</th>{{end}}</tr></thead>
<tbody>{{range $r := .Rows}}<tr><th scope="row"><code>{{.Name}}</code>{{if gt .Files 1}}<span class="count">{{.Files}}</span>{{end}}</th>{{range $t.Agents}}{{$c := index $r.Agents .ID}}<td><span class="answer" data-answer="{{$c.Answer}}">{{mark $c.Answer}} {{or $c.Answer "not known"}}</span>{{with $c.Why}}<small>{{.}}</small>{{end}}</td>{{end}}</tr>{{end}}</tbody></table></div></section>{{end}}`))

func get(address string, into any) error {
	answer, err := http.Get(address)
	if err != nil {
		return err
	}
	defer answer.Body.Close()
	return json.NewDecoder(answer.Body).Decode(into)
}

func main() {
	service := os.Args[2]
	http.HandleFunc("GET /globals.css", func(w http.ResponseWriter, r *http.Request) { http.ServeFile(w, r, os.Args[3]) })
	http.HandleFunc("GET /projects/{id}", func(w http.ResponseWriter, r *http.Request) {
		var p project
		var all struct{ Agents []agent }
		if get(service+"/v1/projects/"+url.PathEscape(r.PathValue("id")), &p) != nil || get(service+"/v1/agents", &all) != nil {
			http.Error(w, "The service doesn't answer.", http.StatusBadGateway)
			return
		}
		shown, asked := p.Report.Agents, r.URL.Query()["with"]
		var added, others []agent
		for _, a := range all.Agents {
			if slices.ContainsFunc(shown, func(b agent) bool { return a.ID == b.ID }) {
				continue
			}
			if slices.Contains(asked, a.ID) {
				added = append(added, a)
			} else {
				others = append(others, a)
			}
		}
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		if err := page.Execute(w, map[string]any{"Project": p, "Shown": slices.Concat(shown, added), "Added": added, "Others": others}); err != nil {
			log.Print(err)
		}
	})
	log.Fatal(http.ListenAndServe(os.Args[1], nil))
}
