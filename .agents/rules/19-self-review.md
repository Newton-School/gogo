# Review the final diff as a maintainer

**Use before calling any change complete.**

## Before review

Read the full task diff, including new files and committed checkpoints. Revisit the original request and any corrections. Identify one existing caller most likely to regress.

## Review passes

1. **Correctness.** Trace actual execution from input to result. Check the failure path and what remains durable after a cancellation, partial success or retry.
2. **Compatibility and access.** Look for changed defaults, leaked data, wider permissions, new required dependencies and behavior that existing clients can observe.
3. **Simplicity and cost.** Remove duplication, unused state, accidental exports and unnecessary indirection introduced by this change. Check query count, allocations and unbounded work where relevant.
4. **Evidence.** Compare the actual test and build results with each claim. Fix concrete findings at the owner and rerun affected checks.

## Example

A passing fresh scaffold test can coexist with a broken existing application. Run the old caller against the new implementation before asserting upgrade compatibility. Test a bug at the boundary that previously missed it.

## Verify

Summarize the result, meaningful decisions, checks and any unverified behavior. When a correction exposes a recurring mistake, prefer a regression test for a mechanical invariant or a concise example in its owning rule for a judgment call. Keep one authoritative instruction and remove superseded guidance.
