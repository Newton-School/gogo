package examples_test

import (
	"context"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"

	views "github.com/Newton-School/gogo/core/http"
	"github.com/Newton-School/gogo/core/serialization"
	"github.com/Newton-School/gogo/core/templates"
)

// docs:begin help-page
func helpPage() (http.Handler, error) {
	return views.NewTemplateView(views.TemplateViewOptions{
		ReadViewOptions: views.ReadViewOptions{
			// The catalog help page is public.
			Authorize: func(r *http.Request) error { return r.Context().Err() },
		},
		TemplateName: "help.html",
		Templates: templates.Config{
			Loaders: []templates.Loader{templates.MapLoader{
				"help.html": "<h1>{{ title }}</h1>",
			}},
		},
		ExtraContext: templates.Context{"title": "Catalog help"},
	})
}

// docs:end help-page

func TestPublicHelpPage(t *testing.T) {
	page, err := helpPage()
	if err != nil {
		t.Fatal(err)
	}
	response := httptest.NewRecorder()
	page.ServeHTTP(response, httptest.NewRequest("GET", "/help/", nil))
	if response.Code != http.StatusOK || response.Body.String() != "<h1>Catalog help</h1>" {
		t.Fatalf("unexpected help response %d %q", response.Code, response.Body.String())
	}
}

// docs:begin create-page
func createProductPage(options views.CreateViewOptions) (http.Handler, error) {
	options.TemplateName = "catalog/create.html"
	options.Fields = []string{"name", "price"}
	options.AllowAnonymous = false
	options.MaxBodyBytes = 64 << 10
	options.SuccessURL = func(context.Context, map[string]any) (string, error) {
		return "/catalog/", nil
	}
	return views.NewCreateView(options)
}

// docs:end create-page

// docs:begin update-page
func changePricePage(options views.UpdateViewOptions,
	key func(*http.Request) (map[string]any, error),
) (http.Handler, error) {
	options.TemplateName = "catalog/price.html"
	options.Key = key
	options.Fields = []string{"price"}
	options.AllowAnonymous = false
	options.SuccessURL = func(context.Context, map[string]any) (string, error) {
		return "/catalog/", nil
	}
	return views.NewUpdateView(options)
}

// docs:end update-page

// docs:begin validate-fixture
func checkNotes(ctx context.Context, fixtures *serialization.Fixtures,
	source io.Reader,
) (serialization.LoadResult, error) {
	return fixtures.Load(ctx, source, serialization.LoadOptions{
		Format: serialization.JSON, Models: []string{"notes.Note"}, DryRun: true,
	})
}

// docs:end validate-fixture
