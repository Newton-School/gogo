# Write idiomatic Go

**Use when editing Go source or generators that emit Go.**

## Before editing

Read the neighboring function, its receiver type and callers. Check whether the caller owns the value, borrows it or expects an independent result.

## Code conventions

- Keep the successful path easy to read. Return early on invalid input or errors. Give each branch one visible effect and keep error checks next to the operation.
- Use concrete typed values for known shapes. Reserve `any`, reflection and type switches for genuine dynamic boundaries such as codecs. Use generics when they preserve a caller's type through real operations.
- Use pointer receivers for shared mutable state. A value receiver still shares slices and maps. Copy the mutable parts that must be independent. Never copy a used lock.
- Document exported behavior, ownership, zero values and non-obvious ordering. Skip comments that narrate syntax. Format touched Go files with `gofmt`.

## Example

`Query.Only` in `core/orm/query.go` returns a derived query. Assigning `q.selectAST.Fields = fields` would let later changes to the caller's slice change the query. Clone the query and copy caller-owned fields before adding required keys.

```go
q = q.clone()
q.selectAST.Fields = append([]string(nil), fields...)
```

## Verify

Derive two queries from one base and check each result independently when changing query state. Run targeted tests and `go vet` on the affected packages.
