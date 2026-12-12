package examples_test

import (
	"context"
	"encoding/json"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/Newton-School/gogo/core/i18n"
	"github.com/Newton-School/gogo/core/templates"
)

func TestTemplateLanguageExamples(t *testing.T) {
	data, err := os.ReadFile("../template-language.json")
	if err != nil {
		t.Fatal(err)
	}
	var entries map[string]map[string][3]string
	if err := json.Unmarshal(data, &entries); err != nil {
		t.Fatal(err)
	}
	locale, err := i18n.New(i18n.Config{
		Languages: []string{"en"}, TimeZones: []string{"UTC"}, DefaultTimeZone: "UTC",
	})
	if err != nil {
		t.Fatal(err)
	}
	engine := templates.New(templates.Config{
		LocaleResolver: locale, Debug: true,
		Loaders: []templates.Loader{templates.MapLoader{
			"base.html": "{% block title %}Catalog{% endblock %}",
			"item.html": "{{ title }}",
		}},
	})
	// docs:begin template-data
	values := templates.Context{
		"created": time.Date(2026, 3, 12, 9, 0, 0, 0, time.UTC),
		"products": []any{
			templates.Context{"name": "Pen", "category": "Tools"},
			templates.Context{"name": "Notebook", "category": "Paper"},
		},
		"csrf_token":   "example",
		"names":        []string{"Notebook", "Pen", "Eraser"},
		"name":         "Blue notebook",
		"title":        "back in stock",
		"quote":        "Pat's pen",
		"markup":       "<b>Pen</b>",
		"trusted":      templates.SafeHTML("<b>Pen</b>"),
		"trustedNames": []templates.SafeHTML{"Pen"},
		"stock":        24, "price": 12.5,
		"category": "Paper",
		"note":     "Blue cover\nA5 size",
		"size":     2048,
		"active":   true,
	}
	// docs:end template-data
	for family, examples := range entries {
		for name, entry := range examples {
			t.Run(family+"/"+name, func(t *testing.T) {
				if !strings.Contains(entry[0], name) || entry[1] == "" {
					t.Fatal("expected a demonstration and explanation")
				}
				out, err := engine.RenderString(context.Background(), entry[0], values)
				if err != nil {
					t.Fatal(err)
				}
				if family == "Tags" && name == "now" {
					if _, err := time.Parse("2006", out); err != nil {
						t.Fatalf("expected four-digit year, got %q", out)
					}
				} else if out != entry[2] {
					t.Fatalf("rendered %q, guide promises %q", out, entry[2])
				}
			})
		}
	}
}
