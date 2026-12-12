# Design the call site first

**Use for exported Go symbols, extension interfaces and client-facing commands.**

## Before editing

Write the smallest realistic call in an external package. Check how the closest existing API handles defaults, validation, context, option ordering, errors and shutdown. Decide which details the framework can keep private.

## Public conventions

- Keep optional behavior opt-in. Use the surrounding API family’s constructor and typed option pattern. Give zero, omitted and explicitly empty values deliberate meanings.
- Expose only types an external module can name. Keep implementation structs, compiler details and provider handles private unless a caller needs that contract.
- Prefer existing capability interfaces over adding methods to a widely implemented interface. Reject unsupported requests before side effects. Keep imports free of network connections and background work.
- Document the contract and a short working call. Include any required registration, cleanup and resource selection.

## Example

`models.CharField("name", models.WithMaxLength(80))` in the style of `core/models/fields.go` makes the option visible at the call site. Adding a required positional length to every existing call would break client code.

## Verify

Exercise the default and opt-in cases from a package ending in `_test` or a generated client. Compile an existing implementation of each affected interface. Follow rule 06 before changing a published surface.
