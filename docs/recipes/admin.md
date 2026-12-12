# detail-admin-accounts

Give account administrators dedicated user and group screens. These screens use the account service so that a change to a grant can be audited alongside the underlying account update.

## Register both screens

After wiring authentication and the database in [Admin setup](admin-wiring.md), pass the same site and account store to this startup function. Finish registration before requesting the site handler.

{{snippet examples/showcase/recipes/documentation/operations_test.go register-accounts}}

Stop startup if either registration fails. Sign in as a staff user with account permissions and check the two lists. Repeat with a user without account permissions to verify that knowing a URL does not grant access.

# detail-admin-admindocs-readme

Use a staff-only reference to explain your application to operators. Choose the models and fields they need to see without publishing the rest of the registry.

## Describe a product field

Use your registered app label, model name and schema field name. Supply the configured router and template engine through `options` if you also want those sections.

{{snippet examples/showcase/recipes/documentation/operations_test.go staff-docs}}

Mount the returned handler at `/admin/doc/` inside the same authentication middleware as Admin. The default policy requires `admindocs.view_documentation`. See the [complete registration](admindocs.md) for route setup.

# detail-admin-empty-display

A missing description should look different from a real zero price. Choose the text for empty cells when you register the model.

## Change the product placeholder

Apply this to your product's `admin.ModelAdmin` before `site.Register`.

{{snippet examples/showcase/recipes/documentation/operations_test.go admin-placeholder}}

An empty description now displays **Not supplied**. A numeric price of `0` stays visible. To inherit the site default, leave the pointer nil. An explicit pointer to an empty string hides the label.

# detail-admin-inline-relations

An inline lets staff edit child records without leaving their parent. A product note belongs to the product on the page, so only the note body should be editable.

## Add notes to the product form

Use the showcase's registered `catalog.ProductNote` schema. Set the following on the parent `admin.ModelAdmin` before registration.

{{snippet examples/showcase/recipes/documentation/admin_test.go admin-inline}}

The form displays an extra blank row. Leaving it empty creates no note. Saving text associates the new row with the current product on the server. For a second relationship on the child, supply an inline resolver and register the target model too.

# detail-admin-list-ordering

Decide which columns staff can sort and which order to use on the first visit. Use a unique tie-breaker to keep equal names in a predictable order.

## Sort by name or price

Set these fields on the product's `admin.ModelAdmin` before registration.

{{snippet examples/showcase/recipes/documentation/operations_test.go admin-sort}}

The first page sorts by name and then ID. Staff can change the order using **Name** and **Price**. **Published** stays visible without a sort control. Use an empty `SortableBy` slice to disable user sorting altogether.

# detail-admin-list-pagination

Use short pages for everyday work and put an upper bound on the number of records staff can request at once.

## Limit the product list

Set these values on the product's `admin.ModelAdmin` before registration.

{{snippet examples/showcase/recipes/documentation/operations_test.go admin-paging}}

A filtered result of 70 products fits on three pages and can be shown together. A result of 101 products must stay paginated. The limit applies to the authorized, filtered list.

# detail-admin-relation-select

Use a relation select when staff can choose a product's category from a small set of permitted categories. Both the list of choices and the submitted value need a scope check.

## Bind the category field

Register the target category on the same site. Pass a resolver that checks the current principal and returns the exact permitted identities, rejecting hidden or missing values.

{{snippet examples/showcase/recipes/documentation/operations_test.go admin-choices}}

Call this before registering the product. Check that an inaccessible category is absent from the menu and that a forged submission cannot bind it. Use autocomplete for a large catalog.

# detail-admin-save-on-top

On long edit forms, give staff a way to save without scrolling past every field and inline.

## Repeat the save controls

Set this option on the model before registering it with the site.

{{snippet examples/showcase/recipes/documentation/operations_test.go admin-controls}}

The top and bottom controls submit the same form. A user with view-only access still cannot save. Try submitting an invalid field from each row and confirm that both show the same validation error.

# detail-admin-search-help

A search hint tells staff which values the search box accepts. Pair it with the actual searchable fields to avoid suggesting unsupported lookups.

## Explain the name search

Configure both properties on the product's `admin.ModelAdmin` before registration.

{{snippet examples/showcase/recipes/documentation/operations_test.go admin-help}}

The hint appears below the search input. It has no effect on the query. If you remove `SearchFields`, the hint disappears with the input.

# detail-admin-third-party-notices

Admin bundles third-party assets with your application. Check the notices in the exact version your project selects when preparing a distribution.

## Locate the bundled notices

Run these commands in a Go module that depends on Admin. The first command finds the module directory in your local cache or workspace.

```sh
admin_dir=$(go list -m -f '{{.Dir}}' github.com/Newton-School/gogo/admin)
cat "$admin_dir/THIRD_PARTY_NOTICES.md"
cat "$admin_dir/internal/assets/django/LICENSE"
```

The second file contains the Django license included with the embedded UI.
