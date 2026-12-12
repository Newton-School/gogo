# Start with the caller

**Use for every implementation.** Translate the request into an observable change. For a bug, identify the failing input, the expected result and one neighboring case that already works.

## Before editing

Trace a real caller through the public entry point to the function that decides the result. Read its closest test and the relevant guide. Check the current diff so you can distinguish unfinished work from the reported problem.

## How to change it

- Fix the first incorrect decision in the owning package. Keep a client-specific policy in the client. A shared fix should work for a second application with different names, routes and configuration.
- Use the smallest complete change. Include the failure path and caller wiring. Leave unrelated refactors, placeholder APIs and speculative extension points out.
- Treat Django and Celery as behavioral references when relevant. Check Gogo's documented semantics, including deliberate differences, before changing a working path.

## Example

A generated app cannot load a widget. Reproduce from an installed Admin module and inspect its embedded files and URL mapping. Copying JavaScript into the sample would leave the next generated client broken. See `admin/django_assets.go` and `releases/v1.0.0-alpha.4.md`.

## Verify

Exercise the original caller again and check the neighboring case. Describe the behavior actually observed and any gap in coverage.
