# How to build a feature

Use these shared rules with the [frontend feature guide](../frontend/docs/how-to-build-a-feature.md) or the [backend feature guide](../backend/docs/how-to-build-a-feature.md). If a feature changes both sides, follow both guides.

Keep `.env` out of Git.

## Choose the owner

1. Identify the actor, operation, required result, and rejection cases.
2. Use the [module map](architecture.md#module-boundaries) to find the owner. Extend an existing feature if it owns the rule.
3. Check the full operation before you choose the owner.

## Code conventions

- Give each file one responsibility. Keep types together when they define one concept, such as `Actor` and `Role`.
- Use the type that describes the value. Let the compiler infer it when inference preserves that type. Never use type casts or type assertions.
- Validate external data at its entry point. Use the validated result with its domain type.
- Use `UPPER_SNAKE_CASE` for named string constants, for example `STORAGE_KEY`.
- Use the owner's enum or constant in comparisons, defaults, DTOs, and responses. Keep exact wire values in contract tests.

## Test conventions

1. Select cases from the contract and acceptance criteria. Name the owner and observable result for each case.
2. Test a shared rule at its owner.
3. Obtain separate approval before you create, edit, or remove tests, fixtures, or snapshots. You can run existing tests without that approval.
4. Mark each phase with `Arrange`, `Act`, and `Assert`. Combine `Act` and `Assert` when an assertion must wrap the operation.

## Check and document the change

1. For a backend feature, update the README beside the code that owns its contract. For a frontend feature, update the relevant [topic guide](../frontend/README.md). Verify the final behavior and links.
2. If a page moves or a module gains a page, update [`docs_index.yaml`](../docs_index.yaml).
3. If a change affects module boundaries or system rules, obtain an architecture review. Record approved decisions in [the architecture document](architecture.md).
