// The part of `gal scan` that costs time: walk a folder, read the settings files and the skills' headers, print a line for each file.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"strings"

	"github.com/pelletier/go-toml/v2"
)

var skip = []string{"node_modules", ".git", "dist", "target"}

func walk(folder, name string, depth int, files []string) []string {
	entries, err := os.ReadDir(folder) // sorted by name
	if err != nil {
		return files
	}
	for _, entry := range entries {
		if len(files) == 5000 {
			return files
		}
		path := entry.Name()
		if name != "" {
			path = name + "/" + path
		}
		if entry.Type().IsRegular() {
			files = append(files, path)
		} else if entry.IsDir() && depth < 8 && !slices.Contains(skip, entry.Name()) {
			files = walk(filepath.Join(folder, entry.Name()), path, depth+1, files)
		}
	}
	return files
}

func skill(text string) string {
	rest, ok := strings.CutPrefix(text, "---\n")
	if !ok {
		return "no name"
	}
	header, _, _ := strings.Cut(rest, "\n---")
	has := func(key string) bool {
		for line := range strings.Lines(header) {
			if value, ok := strings.CutPrefix(line, key); ok && strings.TrimSpace(value) != "" {
				return true
			}
		}
		return false
	}
	if !has("name:") {
		return "no name"
	}
	if !has("description:") {
		return "no description"
	}
	return "ok"
}

func answer(root, path string) string {
	read := func() []byte { raw, _ := os.ReadFile(filepath.Join(root, path)); return raw }
	said := func(err error) string {
		if err != nil {
			return "can't be read"
		}
		return "ok"
	}
	switch {
	case strings.HasSuffix(path, ".json"):
		var v any
		return said(json.Unmarshal(read(), &v))
	case strings.HasSuffix(path, ".toml"):
		var v map[string]any
		return said(toml.Unmarshal(read(), &v))
	case filepath.Base(path) == "SKILL.md":
		return skill(string(read()))
	}
	return "-"
}

func main() {
	root := os.Args[1]
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for _, path := range walk(root, "", 0, nil) {
		fmt.Fprintf(out, "%s\t%s\n", path, answer(root, path))
	}
}
