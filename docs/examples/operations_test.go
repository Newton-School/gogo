package examples_test

import (
	"context"
	"fmt"
	"net/http"
	"net/url"
	"time"

	"github.com/Newton-School/gogo/core/api"
	"github.com/Newton-School/gogo/core/cache"
	"github.com/Newton-School/gogo/core/db"
	"github.com/Newton-School/gogo/core/files"
	"github.com/Newton-School/gogo/core/forms"
	views "github.com/Newton-School/gogo/core/http"
	"github.com/Newton-School/gogo/core/models"
	"github.com/Newton-School/gogo/core/orm"
	"github.com/Newton-School/gogo/core/urls"
)

// docs:begin read-routes
func productRoutes(config api.ResourceConfig) ([]urls.Route, error) {
	resource, err := api.NewResource(config)
	if err != nil {
		return nil, err
	}
	return resource.Routes("products/", "product")
}

// docs:end read-routes

// docs:begin create-route
func createProduct(products *api.Resource, options api.CreateOptions) (urls.Route, error) {
	options.MaxBytes = 64 << 10
	handler, err := products.CreateHandler(options)
	if err != nil {
		return urls.Route{}, err
	}
	return urls.Path("products/", handler, "product-create", "POST"), nil
}

// docs:end create-route

// docs:begin update-route
func editProduct(products *api.Resource, options api.UpdateOptions,
	decode func(*http.Request) (api.Values, error),
) (http.Handler, error) {
	options.RequireMatch = true
	return products.UpdateHandler(decode, options)
}

// docs:end update-route

// docs:begin delete-route
func deleteProduct(products *api.Resource, options api.DeleteOptions,
	decode func(*http.Request) (api.Values, error),
) (http.Handler, error) {
	options.MaxObjects = 100
	return products.DeleteHandler(decode, options)
}

// docs:end delete-route

// docs:begin replay-operation
func submitOrder(ctx context.Context, receipts *api.Idempotency,
	scope, key, cartID string, create func(context.Context) (api.MutationResponse, error),
) (api.IdempotencyResult, error) {
	return receipts.Execute(ctx, api.Operation{
		Scope: scope, Action: "orders.create.v1", Key: key,
		Input: api.Values{"method": "POST", "cart_id": cartID},
	}, create)
}

// docs:end replay-operation

// docs:begin invalidate
func expireCatalog(ctx context.Context, provider cache.Store, alias string) error {
	plan, err := cache.NewInvalidation(cache.InvalidationConfig{
		Store: provider, Namespace: "catalog",
		Keys: []string{cache.Key("catalog", 1, "public", "page-1")},
	})
	if err != nil {
		return err
	}
	return plan.OnCommit(ctx, alias, false)
}

// docs:end invalidate

// docs:begin local-files
func openAttachments(privateDir string) (*files.Local, error) {
	return files.NewLocal(files.LocalConfig{
		Directory: privateDir,
		MaxBytes:  8 << 20,
	})
}

// docs:end local-files

// docs:begin bind-files
func invoiceFiles(backend db.Backend, registry *models.Registry,
	storage files.Storage, invoice files.OwnerBinding,
) (*files.Service, error) {
	return files.NewService(files.ServiceConfig{
		Backend: backend, Registry: registry,
		StorageAlias: "private", Storage: storage,
		Bindings: []files.OwnerBinding{invoice},
	})
}

// docs:end bind-files

// docs:begin download
func invoiceDownload(service *files.Service,
	decodeID func(*http.Request) (string, error),
	checkAccess func(*http.Request) error,
) (http.Handler, error) {
	return files.NewDownloadHandler(service, files.DownloadOptions{
		ID: decodeID, Authorize: checkAccess,
		Filename: "invoice.pdf", Timeout: 15 * time.Second,
	})
}

// docs:end download

func Example_dateTime() {
	// docs:begin bind-datetime
	data := url.Values{"start": {"2026-03-12T14:30:00+05:30"}}
	form, err := forms.New([]forms.Field{forms.NewField("start", forms.DateTime)},
		forms.WithContext(context.Background()), forms.WithData(data))
	if err != nil || !form.IsValid() {
		panic("invalid meeting time")
	}
	start := form.CleanedData()["start"].(time.Time)
	fmt.Println(start.UTC().Format(time.RFC3339))
	// docs:end bind-datetime
	// Output: 2026-03-12T09:00:00Z
}

// docs:begin list-view
func catalogList(options views.ListViewOptions) (http.Handler, error) {
	options.Ordering = []string{"name", "id"}
	return views.NewListView(options)
}

// docs:end list-view

// docs:begin dated-story
func storyDetail(options views.DetailViewOptions,
	day func(*http.Request) (string, error),
) (http.Handler, error) {
	return views.NewDateDetailView(views.DateDetailViewOptions{
		DetailViewOptions: options,
		DateField:         "published_on", Date: day,
	})
}

// docs:end dated-story

// docs:begin dated-archive
func archive(options views.ListViewOptions,
	day func(*http.Request) (string, error),
) (http.Handler, error) {
	return views.NewDayArchiveView(views.DayArchiveViewOptions{
		ListViewOptions: options,
		DateField:       "published_on", Date: day, AllowEmpty: true,
	})
}

// docs:end dated-archive

// docs:begin routed-store
func routedStore(config db.RouterConfig, registry *models.Registry) (*orm.Store, error) {
	router, err := db.NewRouter(config)
	if err != nil {
		return nil, err
	}
	return orm.NewRouted(router, registry)
}

// docs:end routed-store

// docs:begin deletion
func previewRemoval(ctx context.Context, collector orm.DeleteCollector,
	product models.Record,
) (orm.DeletionPlan, error) {
	return collector.Collect(ctx, product)
}

func confirmRemoval(ctx context.Context, collector orm.DeleteCollector,
	product models.Record,
) (map[string]int64, error) {
	return collector.Execute(ctx, product)
}

// docs:end deletion

// docs:begin transition-editor
func transitionEditor(editor db.SchemaEditor, before, after []models.Schema) (db.SchemaEditor, error) {
	transition, ok := editor.(db.SchemaTransitionEditor)
	if !ok {
		return nil, &db.Error{Code: db.UnsupportedFeature, Message: "Schema transition unavailable"}
	}
	return transition.WithSchemaTransition(before, after)
}

// docs:end transition-editor

func Example_slugValidation() {
	// docs:begin clean-slug
	field := models.SlugField("slug", models.WithAllowUnicode(true))
	for _, input := range []string{"café-au-lait", "café au lait"} {
		_, err := field.Clean(context.Background(), input)
		fmt.Println(input, err == nil)
	}
	// docs:end clean-slug
	// Output:
	// café-au-lait true
	// café au lait false
}
