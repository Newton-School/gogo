package documentation_test

import (
	"context"
	"encoding/json"
	"net/http"
	"time"

	"github.com/Newton-School/gogo/admin"
	"github.com/Newton-School/gogo/admin/admindocs"
	"github.com/Newton-School/gogo/async"
	fakes "github.com/Newton-School/gogo/async/testing"
	"github.com/Newton-School/gogo/core/models"
)

// docs:begin register-accounts
func registerAccounts(site *admin.Site, accounts *admin.AccountStore) error {
	if err := site.Register(accounts.UserAdmin()); err != nil {
		return err
	}
	return site.Register(accounts.GroupAdmin())
}

// docs:end register-accounts

// docs:begin staff-docs
func staffDocs(site *admin.Site, options admindocs.Options) (http.Handler, error) {
	options.Models = []admin.DocumentationModel{{
		Key: "catalog.Product",
		Fields: []admin.DocumentationField{
			{Name: "name", Description: "Product name shown in the storefront"},
		},
	}}
	return admindocs.New(site, options)
}

// docs:end staff-docs

func configureCatalog(config *admin.ModelAdmin) {
	// docs:begin admin-sort
	config.ListDisplay = []string{"name", "price", "published"}
	config.Ordering = []string{"name", "id"}
	config.SortableBy = []string{"name", "price"}
	// docs:end admin-sort
	// docs:begin admin-paging
	config.ListPerPage = 25
	config.ListMaxShowAll = 100
	// docs:end admin-paging
	// docs:begin admin-placeholder
	missing := "Not supplied"
	config.EmptyValueDisplay = &missing
	// docs:end admin-placeholder
	// docs:begin admin-controls
	config.SaveOnTop = true
	// docs:end admin-controls
	// docs:begin admin-help
	config.SearchFields = []string{"name"}
	config.SearchHelpText = "Search by product name, for example Notebook."
	// docs:end admin-help
}

// docs:begin admin-choices
func categoryChoices(config *admin.ModelAdmin,
	resolve func(context.Context, models.Field, []string) ([]any, error),
) {
	config.Fields = []string{"name", "category"}
	config.ResolveRelation = resolve
}

// docs:end admin-choices

// docs:begin async-group-wait
func waitForBatch(ctx context.Context, batch *async.GroupResult) ([]json.RawMessage, error) {
	wait, cancel := context.WithTimeout(ctx, 10*time.Second)
	defer cancel()
	return batch.Join(wait)
}

// docs:end async-group-wait

// docs:begin async-result-wait
func waitForReport(ctx context.Context, job *async.Result[string]) (string, error) {
	wait, cancel := context.WithTimeout(ctx, 3*time.Second)
	defer cancel()
	return job.Get(wait)
}

// docs:end async-result-wait

// docs:begin publish-retries
func configurePublisher(config *async.ClientConfig) {
	config.PublishRetry = &async.PublishRetryPolicy{
		MaxAttempts: 3, InitialDelay: 100 * time.Millisecond,
		MaxDelay: time.Second, MaxElapsed: 3 * time.Second,
	}
}

// docs:end publish-retries

// docs:begin periodic-test
func scheduleTest(ctx context.Context, now time.Time, task async.Signature) error {
	memory := fakes.NewMemory()
	memory.Clock = func() time.Time { return now }
	return memory.UpsertSchedule(ctx, async.PeriodicSchedule{
		ID: async.StableID("catalog", "refresh"), Signature: task,
		Rule: async.Every(time.Minute), NextDue: now.Add(time.Minute),
		Enabled: true, Revision: 1, Misfire: "coalesce",
		CatchUpLimit: 1, Overlap: "allow",
	}, 0)
}

// docs:end periodic-test
