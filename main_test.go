package main

import (
	"encoding/json"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestApps(t *testing.T) {
	for _, name := range []string{"rack", "roda", "sinatra", "rails"} {
		t.Run(name, func(t *testing.T) {
			h, err := open(t.Context(), name)
			if err != nil {
				t.Fatal(err)
			}
			defer h.Close(t.Context())
			for _, who := range []string{"Ruby", "Go"} {
				w := httptest.NewRecorder()
				h.ServeHTTP(w, httptest.NewRequest("GET", "http://localhost/?name="+who, nil))
				var x struct{ Framework, Message string }
				if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &x) != nil || x.Framework != name || x.Message != "Hello, "+who+"!" {
					t.Fatal(w.Code, w.Body.String())
				}
			}
			if name == "rails" {
				cookie := ""
				for _, expected := range []string{`{"visits":1}`, `{"visits":2}`} {
					req := httptest.NewRequest("GET", "http://localhost/visits", nil)
					if cookie != "" {
						req.Header.Set("Cookie", cookie)
					}
					w := httptest.NewRecorder()
					h.ServeHTTP(w, req)
					if w.Code != 200 || w.Body.String() != expected {
						t.Errorf("session status %d: %.200s", w.Code, w.Body.String())
					}
					cookie, _, _ = strings.Cut(w.Header().Get("Set-Cookie"), ";")
				}
				for _, tc := range []struct {
					method, path, body string
					status             int
					want               string
				}{
					{"GET", "/hello/World", "", 200, "<h1>Hello, World!</h1>"},
					{"POST", "/products", `{"product":{"name":"Tea"}}`, 201, `"name":"Tea"`},
					{"GET", "/products/1", "", 200, `"name":"Tea"`},
					{"POST", "/products", `{"product":{"name":""}}`, 422, "blank"},
				} {
					w := httptest.NewRecorder()
					req := httptest.NewRequest(tc.method, "http://localhost"+tc.path, strings.NewReader(tc.body))
					req.Header.Set("Content-Type", "application/json")
					h.ServeHTTP(w, req)
					if w.Code != tc.status || !strings.Contains(w.Body.String(), tc.want) {
						t.Fatalf("%s %s: %d %.400s", tc.method, tc.path, w.Code, w.Body.String())
					}
				}
			}
			if name == "roda" {
				w := httptest.NewRecorder()
				h.ServeHTTP(w, httptest.NewRequest("POST", "http://localhost/echo", strings.NewReader("hello")))
				if w.Code != 200 || !strings.Contains(w.Body.String(), "hello") {
					t.Fatal(w.Code, w.Body.String())
				}
			}
		})
	}
}

func BenchmarkApps(b *testing.B) {
	for _, name := range []string{"rack", "roda", "sinatra", "rails"} {
		b.Run(name, func(b *testing.B) {
			h, err := open(b.Context(), name)
			if err != nil {
				b.Fatal(err)
			}
			defer h.Close(b.Context())
			request := func() {
				w := httptest.NewRecorder()
				h.ServeHTTP(w, httptest.NewRequest("GET", "http://localhost/?name=Ruby", nil))
				if w.Code != 200 || !strings.Contains(w.Body.String(), "Hello, Ruby!") {
					b.Fatal(w.Code, w.Body.String())
				}
			}
			request()
			for b.Loop() {
				request()
			}
		})
	}
}
