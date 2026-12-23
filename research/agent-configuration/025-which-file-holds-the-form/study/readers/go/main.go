// Reads lines {"format", "text"} and prints what a Go reader makes of each text.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"time"

	"github.com/BurntSushi/toml"
	"github.com/tailscale/hujson"
	"go.yaml.in/yaml/v3"
)

func plain(v any) any {
	switch x := v.(type) {
	case map[string]any:
		for k := range x {
			x[k] = plain(x[k])
		}
	case map[any]any:
		out := map[string]any{}
		for k, y := range x {
			out[fmt.Sprint(k)] = plain(y)
		}
		return out
	case []map[string]any:
		out := []any{}
		for _, y := range x {
			out = append(out, plain(y))
		}
		return out
	case []any:
		for i := range x {
			x[i] = plain(x[i])
		}
	case time.Time:
		return map[string]any{"date": true}
	case float64:
		if math.IsNaN(x) || math.IsInf(x, 0) {
			return map[string]any{"number": fmt.Sprint(x)}
		}
	}
	return v
}

func main() {
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(nil, 1<<26)
	for in.Scan() {
		var line struct{ Format, Text string }
		if err := json.Unmarshal(in.Bytes(), &line); err != nil {
			panic(err)
		}
		var v any
		var err error
		name := map[string]string{"TOML": "BurntSushi/toml", "JSON": "encoding/json", "JSON with Comments": "hujson", "YAML": "yaml.v3"}[line.Format]
		switch line.Format {
		case "TOML":
			m := map[string]any{}
			_, err = toml.Decode(line.Text, &m)
			v = m
		case "JSON":
			err = json.Unmarshal([]byte(line.Text), &v)
		case "JSON with Comments":
			var b []byte
			if b, err = hujson.Standardize([]byte(line.Text)); err == nil {
				err = json.Unmarshal(b, &v)
			}
		case "YAML":
			err = yaml.Unmarshal([]byte(line.Text), &v)
		}
		out := map[string]any{"value": plain(v)}
		if err != nil {
			out = map[string]any{"refused": true}
		}
		b, err := json.Marshal(map[string]any{name: out})
		if err != nil {
			panic(err)
		}
		fmt.Println(string(b))
	}
}
