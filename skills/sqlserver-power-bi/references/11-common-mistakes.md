---
topic: Common mistakes when SQL Server feeds Power BI, and their fixes
keywords: [common mistakes, Power BI, checklist, review, DirectQuery, folding, date table, star schema, RLS]
use_when: Reviewing a Power BI solution built on SQL Server, or checking a design before release.
---

# Common Mistakes

| Mistake | Fix |
|---|---|
| Choosing DirectQuery "to be real time" when daily is enough | Use Import; agree on the data age first |
| One wide table, or tables copied from the source system | Star schema with views in a reporting schema |
| Date table with gaps or an unknown date row | Whole, contiguous years; NULL for missing dates |
| Month names sorting alphabetically | Sort the label by a numeric column such as `MonthSort` |
| Native SQL without `EnableFolding = true` | Use a view, or pass the option |
| CTE or `ORDER BY` in a folded native query | Move the query into a view |
| `<=` on both `RangeStart` and `RangeEnd` | `>=` on one side, `<` on the other |
| Wrapping the date column in a function to match an integer key | Convert the parameters instead |
| **Assume referential integrity** without checking | Confirm NOT NULL and a trusted foreign key first |
| Relying on automatic use of an indexed view | Wrap it in a view with `NOEXPAND` |
| Averaging a stored percentage | Sum the parts and divide in a measure |
| Summing distinct counts from an aggregation | Count distinct on the detail |
| SQL Server RLS with an Import model | Use model RLS, or DirectQuery with single sign-on |
| Security policy on a table with an indexed view | Not allowed: choose one, or secure the model |
| Testing RLS as a workspace Member | Test as a Viewer: other roles bypass it |
| Importing identity and timestamp columns by default | Drop or round them; they dominate model size |
| Refresh scheduled by clock while the load is still running | Start the refresh when the load finishes |
