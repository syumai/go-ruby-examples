package main

import (
	"context"
	"crypto/rand"
	"encoding/hex"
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
	return openWithData(ctx, dir, "")
}

func openWithData(ctx context.Context, dir, dataDir string) (*rack.Handler, error) {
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
	env := []string{"APP_ENV=production", "RACK_ENV=production"}
	if _, err := root.Stat(filepath.Join(dir, "config/application.rb")); err == nil {
		paths = append([]string{"/rails_support"}, paths...)
		if dataDir != "" {
			env = append(env, "RAILS_DATABASE=/data/production.sqlite3")
		}
		secret := os.Getenv("SECRET_KEY_BASE")
		if secret == "" {
			var b [64]byte
			rand.Read(b[:])
			secret = hex.EncodeToString(b[:])
		}
		env = append(env, "SECRET_KEY_BASE="+secret, "RAILS_ENV=production", "GEM_PATH=/rails_gems:/usr/local/lib/ruby/gems/4.1.0")
	}
	return rack.New(ctx, ruby.Config{DataDir: dataDir, FS: root.FS(), LoadPaths: paths, Env: env}, "/"+dir+"/config.ru")
}

func main() {
	addr := flag.String("addr", "127.0.0.1:9292", "HTTP listen address")
	dataDir := flag.String("data-dir", "", "mount an existing writable directory at /data for persistent storage")
	flag.Parse()
	dir := flag.Arg(0)
	h, err := openWithData(context.Background(), dir, *dataDir)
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
