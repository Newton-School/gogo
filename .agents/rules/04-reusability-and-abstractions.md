# Reuse before extending

**Use before adding a helper, option, interface, wrapper, registry or dependency.**

## Before editing

Search by behavior and error text as well as by the proposed name. Compare existing handling of defaults, permissions, context, nil values and side effects. Check whether the code belongs in a shared package or has deliberately different policies.

## Decisions

- Extend one authoritative implementation where the contract matches. Keep one-use parsing local if a helper would only relay arguments. Extract a function for a named invariant, repeated behavior or a clearer ownership boundary.
- Keep interfaces as small as the consumer requires. Use a concrete function for a single callback. Introduce a new layer only when its caller can explain the responsibility it removes.
- Avoid parallel configuration readers, transaction coordinators and lifecycle managers. Reuse the owner even when a wrapper would be quicker. Preserve the checks performed by the old path.

## Example

`gogo.Script` in `gogo.go` reuses the normal command dispatcher with a private command registration. Reimplementing startup inside a script runner would duplicate resource validation, hooks and cleanup.

## Verify

Compare existing and new callers under success and failure. Inspect the final diff for pass-through helpers, unused abstractions and new dependencies that can be removed.
