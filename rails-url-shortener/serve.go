// Run the upstream Rails URL shortener with the embedded Rack host.
package main

import (
	"context"
	"crypto/rand"
	"encoding/hex"
	"flag"
	"fmt"
	"log"
	"net"
	"net/http"
	"os"
	"time"

	ruby "github.com/syumai/go-ruby"
	"github.com/syumai/go-ruby/rack"
)

func main() {
	addr := flag.String("addr", "127.0.0.1:9292", "HTTP listen address")
	data := flag.String("data-dir", "", "dedicated directory for the SQLite database")
	flag.Parse()
	key := os.Getenv("SECRET_KEY_BASE")
	if key == "" {
		var buf [64]byte
		rand.Read(buf[:])
		key = hex.EncodeToString(buf[:])
	}
	root, err := os.OpenRoot(".cache/oss-guest")
	if err != nil {
		log.Fatal(err)
	}
	defer root.Close()
	env := []string{"RAILS_ENV=production", "RACK_ENV=production", "SECRET_KEY_BASE=" + key}
	if *data != "" {
		env = append(env, "DATABASE_URL=sqlite3:/data/shortener.sqlite3?reaping_frequency=0")
	}
	ctx := context.Background()
	h, err := rack.New(ctx, ruby.Config{FS: root.FS(), LoadPaths: []string{"/locked/gems/rack-3.2.7/lib", "/locked/gems/json-2.21.2/lib"}, Env: env, DataDir: *data}, "/host/config.ru")
	if err != nil {
		log.Fatal(err)
	}
	defer h.Close(ctx)
	listener, err := net.Listen("tcp", *addr)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(listener.Addr())
	server := http.Server{Handler: h, ReadHeaderTimeout: 5 * time.Second}
	if err := server.Serve(listener); err != nil {
		log.Print(err)
	}
}
