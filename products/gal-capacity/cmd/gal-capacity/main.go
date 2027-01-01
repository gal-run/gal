// Copyright 2027 GAL Runtime. Licensed under Apache-2.0.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"os"
	"strconv"

	capacity "github.com/gal-run/gal/products/gal-capacity"
)

func main() {
	epoch := flag.String("epoch", "", "authority incarnation")
	revision := flag.String("revision", "", "expected revision in decimal")
	at := flag.String("at", "", "decision tick in decimal")
	version := flag.Bool("version", false, "show version")
	flag.Parse()
	if *version {
		fmt.Println(capacity.Version)
		return
	}
	rev, e1 := strconv.ParseInt(*revision, 10, 64)
	tick, e2 := strconv.ParseInt(*at, 10, 64)
	if e1 != nil || e2 != nil || *epoch == "" || flag.NArg() != 0 {
		flag.Usage()
		os.Exit(2)
	}
	raw, err := io.ReadAll(io.LimitReader(os.Stdin, capacity.MaxBytes+1))
	if err != nil {
		os.Exit(3)
	}
	reply := capacity.Evaluate(raw, capacity.Reference{Epoch: *epoch, Revision: rev, At: tick})
	if err := json.NewEncoder(os.Stdout).Encode(reply); err != nil {
		os.Exit(3)
	}
	switch reply.Status {
	case "exact":
		return
	case "invalid":
		os.Exit(2)
	default:
		os.Exit(3)
	}
}
