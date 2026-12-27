package main

import (
	"encoding/json"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestApps(t *testing.T) {
	for _, name := range []string{"rack", "roda", "sinatra"} {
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
	for _, name := range []string{"rack", "roda", "sinatra"} {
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
