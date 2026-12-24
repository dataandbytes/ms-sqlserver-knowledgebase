---
name: sqlserver-writing-standards
description: "An opinionated design standard for SQL Server application databases: reads through views and writes through procedures, custom types, _trx/_utx/_ut procedure layers, functional constraints, relational queues, idempotent migrations, error codes and naming. Use when the user asks for these standards or the project already follows them, not for general T-SQL questions."
license: MIT
---

# SQL Server Writing Standards

1. Pick the topics below that match the task and read those files before writing SQL. Usually one to three are enough.
2. Check the target SQL Server version. Features marked `2022+` or `2025` fail on older versions, so use the older pattern when the version is lower. If the version matters and is unknown, ask or state the assumption.
3. Adapt the examples to the user's schema. Table and column names in the files are illustrative.
4. Blocks fenced as `sql fragment` are deliberately incomplete or show a mistake. Do not copy them as they are.

These are conventions, not SQL Server rules. If the project has its own conventions, follow those and mention the difference.

## Topics

- [00-two-access-rules](references/00-two-access-rules.md): Understanding or explaining the core architectural rule of the mssql-writing-standards design pattern.
- [01-custom-type-system](references/01-custom-type-system.md): Defining column types using the custom type system, or understanding why columns use type names like Email instead of VARCHAR(100).
- [02-transaction-hierarchy](references/02-transaction-hierarchy.md): Writing a stored procedure that needs a transaction, understanding the _trx/_utx/_ut suffix naming system, or implementing the 5-block procedure structure.
- [03-dml-error-checking](references/03-dml-error-checking.md): Writing INSERT/UPDATE/DELETE inside a stored procedure and needing to check for errors or unexpected zero-row results.
- [04-functional-constraints](references/04-functional-constraints.md): Enforcing a cross-table business rule or complex validation logic as a database constraint rather than application code.
- [05-base-subtype-inheritance](references/05-base-subtype-inheritance.md): Modeling a type hierarchy (e.g., Account→SavingsAccount/LoanAccount) where subtypes share a primary key with the base table.
- [06-hierarchical-composite-keys](references/06-hierarchical-composite-keys.md): Designing child tables whose keys are scoped to a parent, or generating the next line number within an order.
- [07-relational-queues](references/07-relational-queues.md): Implementing a queue backed by a SQL Server table where multiple consumers dequeue rows concurrently without blocking each other.
- [08-idempotent-migrations](references/08-idempotent-migrations.md): Writing database migration scripts that can be safely re-run without errors.
- [09-error-codes](references/09-error-codes.md): Using or registering the application-level error code registry, or raising a named semantic error from a stored procedure.
- [10-naming-conventions](references/10-naming-conventions.md): Naming a new table, view, stored procedure, function, or constraint following the convention.
