package catalog

import (
	"context"

	"github.com/Newton-School/gogo/core/db"
	"github.com/Newton-School/gogo/core/orm"
)

// docs:begin read-page
func FirstPage(ctx context.Context, store *orm.Store) ([]*Product, int64, error) {
	public := orm.For(store, func() *Product { return &Product{} }).
		Filter(orm.Q("published", true))
	total, err := public.Count(ctx)
	if err != nil {
		return nil, 0, err
	}
	items, err := public.OrderBy("name", "id").Limit(25).All(ctx)
	return items, total, err
}

// docs:end read-page

// docs:begin create-draft
func CreateDraft(ctx context.Context, store *orm.Store) (*Product, error) {
	draft := &Product{Name: "Sketchbook", Price: "12.50", Published: false}
	if err := store.Save(ctx, draft, orm.SaveOptions{ForceInsert: true}); err != nil {
		return nil, err
	}
	return draft, nil
}

// docs:end create-draft

// docs:begin publish-product
func Publish(ctx context.Context, store *orm.Store, draft *Product) error {
	draft.Published = true
	return store.Save(ctx, draft, orm.SaveOptions{
		ForceUpdate: true, UpdateFields: []string{"published"},
	})
}

// docs:end publish-product

// docs:begin withdraw-products
func Withdraw(ctx context.Context, store *orm.Store, allowedIDs []int64) (int64, error) {
	if len(allowedIDs) == 0 {
		return 0, nil
	}
	return orm.For(store, func() *Product { return &Product{} }).
		Filter(orm.Q("id__in", allowedIDs), orm.Q("published", true)).
		Update(ctx, map[string]any{"published": false})
}

// docs:end withdraw-products

// docs:begin after-commit
func PublishAndRefresh(ctx context.Context, backend db.Backend, store *orm.Store,
	draft *Product, refresh func(context.Context) error,
) error {
	return db.Atomic(ctx, backend, db.AtomicOptions{}, func(tx context.Context) error {
		if err := Publish(tx, store, draft); err != nil {
			return err
		}
		return db.OnCommit(tx, backend.Alias(), refresh, false)
	})
}

// docs:end after-commit
