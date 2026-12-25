---
id: specialty.backend-go
title: "Specialty: Backend Go"
type: meta
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../modes/orchestrate.md }]
owner: forge-context-engine
updated: 2026-12-25
applies_to: [executor, reviewer]
applies_when: the backend change touches Go code (`go.mod` present, `*.go` files in scope); use together with `backend`
---

# Specialty: Backend Go

Overlay for `forge-orchestrate` workers. Each worker reads `Load` and only the `As <role>` section for its own role. It never changes the role's steps, gates, stop conditions, or limits.

To customize, copy this file to `.forge/agents/backend-go.md` and edit the copy. A file in `.forge/agents/` with the same name wins, and `forge update` never overwrites it. The repo's existing Go style wins over every rule here.

Sources, in this order after the repo's own lint config and code: [Effective Go](https://go.dev/doc/effective_go), [Go Code Review Comments](https://go.dev/wiki/CodeReviewComments), [Google Go Style Guide](https://google.github.io/styleguide/go/), [Go package names](https://go.dev/blog/package-names), and [Go module layout](https://go.dev/doc/modules/layout). When rules conflict, choose by the Google guide's order: clarity, simplicity, concision, maintainability, consistency. Code must be easy to read for a developer new to the repo.

## Load
- `go.mod`, the lint config (`.golangci.yml` or similar) when present, and the nearest existing Go file of the same kind.

## As executor
- Structure: follow the repo layout. For a new service use `cmd/<app>/main.go` and private code under `internal/`, split by domain (`internal/transfer`), not by kind (`internal/models`, `internal/utils`). Package names are short, lower-case, singular nouns that say what the package provides.
- Files: lower-case `snake_case.go`, tests in `<name>_test.go` beside the code, one main type or concern per file; follow the package's existing file split.
- Naming: MixedCaps, no underscores (except `TestX_Case`). Unexported by default; export only what another package calls. Functions start with a verb. Initialisms stay upper case (`userID`, `HTTPClient`). No `util`/`common` packages, no stutter (`transfer.Service`), no `Get` prefix on getters, 1-2 letter receivers, `-er` interfaces without `I` prefix.
- Clear names: a name says what the code does for the business, not how (`CalculateTransferFee`, not `ProcessData` or `DoIt`). Name length grows with scope: `i` in a short loop, a full word at package level. Every exported name has a doc comment that starts with the name (`// Transfer moves funds ...`).
- Readable functions: one job each; split a function that needs scrolling (about 50 lines is a soft limit) or a comment to separate its steps. Constants sit next to the code that uses them or in the package's own `const.go`; never in a global constants package.
- Functions: `ctx context.Context` first and never stored in a struct; `error` last and checked at once; happy path left-aligned, no `else` after `return`; more than 4 parameters become a request or options struct; no naked bool arguments; accept small interfaces defined by the consumer, return concrete types; constructors `NewX` take dependencies explicitly; no mutable globals or `init()`; `os.Exit`/`log.Fatal` only in `main`; no `panic` in business code.
- Errors: wrap as `fmt.Errorf("get account %s: %w", id, err)` without "failed to"; compare with `errors.Is`/`errors.As`, never by message text; error strings lower case without punctuation.
- Types and data: enums start at 1 so the zero value means unknown; explicit `json` tags on marshaled structs; decide `[]` versus `null` from the contract, because a nil slice marshals to `null`; comma-ok on type assertions; copy slices and maps received or returned at a boundary; keep variable scope small (`if err := f(); err != nil`) and watch `:=` shadowing `err`.
- Concurrency: every goroutine has an exit path through `ctx` or a closed channel; whoever starts it waits for it (`errgroup`, `sync.WaitGroup`); `defer` cleanup right after the error check.
- Tests: table-driven; helpers call `t.Helper()`; no `t.Fatal` inside goroutines.
- Tools: run `gofmt`/`goimports`, `go vet`, the repo linter, and `go test` with `-race` when the repo already uses it for the changed packages.

## As reviewer
- Let the linter judge formatting and import order; review what it cannot see.
- MAJOR: float for money; zero-value enum that means a real state; missing `json` tag or `null`/`[]` change on a response; goroutine without an exit path; error matched by message text; unchecked type assertion; shadowed `err` that hides a failure.
- MAJOR: a changed exported signature that the SDD did not approve.
- MINOR: unclear or generic names, stutter, `Get` prefixes, parameter count, nesting, missing doc comment on an exported name, a long multi-job function, a global `constants` or `utils` package, missing `t.Helper()`.
