package databases

import (
	"database/sql"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"testing/fstest"

	_ "github.com/go-sql-driver/mysql"
	_ "github.com/lib/pq"
	ruby "github.com/syumai/go-ruby"
	"github.com/syumai/go-ruby/rack"
)

func TestSinatraDatabases(t *testing.T) {
	ctx := t.Context()
	if os.Getenv("GRUBY_PG") == "" || os.Getenv("GRUBY_MYSQL") == "" {
		t.Skip("run make database-test to provision disposable servers")
	}
	dbs := map[string]*sql.DB{}
	for _, d := range []struct{ name, driver, env string }{{"pg", "postgres", "GRUBY_PG"}, {"mysql2", "mysql", "GRUBY_MYSQL"}} {
		db, err := sql.Open(d.driver, os.Getenv(d.env))
		if err != nil {
			t.Fatal(err)
		}
		defer db.Close()
		var version string
		if err := db.QueryRowContext(ctx, "SELECT VERSION()").Scan(&version); err != nil {
			t.Fatal(err)
		}
		t.Log(d.name, version)
		dbs[d.name] = db
	}
	src, err := os.ReadFile("config.ru")
	if err != nil {
		t.Fatal(err)
	}
	app := fstest.MapFS{"config.ru": {Data: src}}
	vendor := os.Getenv("GRUBY_VENDOR")
	if vendor == "" {
		vendor = "../../app/vendor"
	}
	var paths []string
	for _, name := range []string{"rack", "rack-protection", "rack-session", "sinatra", "tilt", "logger", "base64", "mustermann"} {
		matches, _ := filepath.Glob(filepath.Join(vendor, name+"-[0-9]*/lib"))
		if len(matches) != 1 {
			t.Fatal(name, matches)
		}
		root := matches[0]
		paths = append(paths, "/"+name)
		err := filepath.WalkDir(root, func(p string, d os.DirEntry, e error) error {
			if e != nil || d.IsDir() {
				return e
			}
			data, e := os.ReadFile(p)
			app[name+strings.TrimPrefix(p, root)] = &fstest.MapFile{Data: data}
			return e
		})
		if err != nil {
			t.Fatal(err)
		}
	}
	env := []string{"GRUBY_NATIVE_BCRYPT=" + os.Getenv("GRUBY_NATIVE_BCRYPT")}
	t.Log(env[0])
	handler, err := rack.New(ctx, ruby.Config{FS: app, LoadPaths: paths, Databases: dbs, Env: env}, "config.ru")
	if err != nil {
		t.Fatal(err)
	}
	defer handler.Close(ctx)
	server := httptest.NewServer(handler)
	defer server.Close()
	check := func(r *http.Response, err error, code int) string {
		t.Helper()
		if err != nil {
			t.Fatal(err)
		}
		defer r.Body.Close()
		data, err := io.ReadAll(r.Body)
		if err != nil || r.StatusCode != code {
			t.Fatalf("%s %v %s", r.Status, err, data)
		}
		t.Log(r.Request.Method, r.Request.URL.Path, code, string(data))
		return string(data)
	}
	const body = "Ruby's 日本語 café & <tea>"
	res, err := server.Client().PostForm(server.URL+"/notes", url.Values{"html": {`<main><p class="note">Ruby's 日本語 café &amp; &lt;tea&gt;</p></main>`}, "xml": {`<notes><note id="42"/></notes>`}, "secret": {"test-only"}})
	check(res, err, 201)
	res, err = server.Client().Get(server.URL + "/notes/42")
	var result map[string]string
	if err := json.Unmarshal([]byte(check(res, err, 200)), &result); err != nil || result["postgres"] != body || result["mysql"] != body {
		t.Fatal(result, err)
	}
	res, err = server.Client().Get(server.URL + "/notes/43")
	check(res, err, 404)
}
