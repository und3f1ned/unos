// The web UI's Caddy: the release that go.mod names with its standard modules, built here so that
// Go and its modules can be newer than those of the published binary (ADR-0537).
package main

import (
	_ "time/tzdata"

	caddycmd "github.com/caddyserver/caddy/v2/cmd"

	_ "github.com/caddyserver/caddy/v2/modules/standard"
)

func main() {
	caddycmd.Main()
}
