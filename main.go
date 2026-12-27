package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"path/filepath"
	"time"

	ruby "github.com/syumai/go-ruby"
	"github.com/syumai/go-ruby/rack"
)

func open(ctx context.Context, dir string) (*rack.Handler, error) {
	root, err := os.OpenRoot("app")
	if err != nil {
		return nil, err
	}
	defer root.Close()
	var paths []string
	for _, pattern := range []string{"app/vendor/*/lib", "app/vendor/concurrent-ruby-*/lib/concurrent-ruby"} {
		libs, err := filepath.Glob(pattern)
		if err != nil {
			return nil, err
		}
		for _, lib := range libs {
			paths = append(paths, filepath.ToSlash(lib[3:]))
		}
	}
	if len(paths) == 0 {
		return nil, fmt.Errorf("run make prepare first")
	}
	return rack.New(ctx, ruby.Config{FS: root.FS(), LoadPaths: paths, Env: []string{"APP_ENV=production", "RACK_ENV=production"}}, "/"+dir+"/config.ru")
}

func main() {
	addr := flag.String("addr", "127.0.0.1:9292", "HTTP listen address")
	flag.Parse()
	dir := flag.Arg(0)
	h, err := open(context.Background(), dir)
	if err != nil {
		log.Fatal(err)
	}
	defer h.Close(context.Background())
	log.Printf("%s listening on %s", dir, *addr)
	srv := http.Server{Addr: *addr, Handler: h, ReadHeaderTimeout: 5 * time.Second}
	if err := srv.ListenAndServe(); err != nil {
		log.Print(err)
	}
}
