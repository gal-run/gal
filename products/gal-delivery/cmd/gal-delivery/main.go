// Command gal-delivery reports a proposal without opening a writer.
package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"

	delivery "github.com/gal-run/gal/products/gal-delivery"
)

func run(args []string, stdin io.Reader, stdout, stderr io.Writer) int {
	if len(args) == 1 && args[0] == "--version" {
		fmt.Fprintln(stdout, "gal-delivery", delivery.Version)
		return 0
	}
	if len(args) != 1 || args[0] == "--help" {
		fmt.Fprintln(stderr, "usage: gal-delivery POLICY.json < observation.json")
		if len(args) == 1 {
			return 0
		}
		return 2
	}
	policy, err := os.Open(args[0])
	if err != nil {
		fmt.Fprintln(stderr, err)
		return 2
	}
	defer policy.Close()
	p, o, err := delivery.Read(policy, stdin)
	if err != nil {
		fmt.Fprintln(stderr, err)
		return 2
	}
	result, err := delivery.Assess(p, o)
	if err != nil {
		fmt.Fprintln(stderr, err)
		return 2
	}
	if err := json.NewEncoder(stdout).Encode(result); err != nil {
		fmt.Fprintln(stderr, err)
		return 2
	}
	if result.Outcome != "ready" || result.Action == "retire" {
		return 1
	}
	return 0
}
func main() { os.Exit(run(os.Args[1:], os.Stdin, os.Stdout, os.Stderr)) }
