# Benchmark results

Generated 2026-12-24 by `benchmark/run.py grade`. See the [method and limits](../../README.md).

| Model | Without skills | With skills | Answers that read a topic |
|---|---|---|---|
| ollama:qwen3:14b | 10 of 45 (22%, 95% interval 13 to 36%) | 22 of 45 (49%, 95% interval 35 to 63%) | 45 of 45 |

## By task

| Task | Area | ollama:qwen3:14b, without | ollama:qwen3:14b, with |
|---|---|---|---|
| undo_own_work | reference | 0/3 | 0/3 |
| json_items | reference | 0/3 | 0/3 |
| one_primary_address | writing-standards | 1/3 | 3/3 |
| scale_without_leakage | ml-features | 0/3 | 3/3 |
| covering_index | performance | 0/3 | 3/3 |
| optional_filters | performance | 0/3 | 0/3 |
| aggregation_table | power-bi | 3/3 | 3/3 |
| column_cardinality | power-bi | 0/3 | 0/3 |
| feature_table | ml-features | 0/3 | 3/3 |
| exclusive_subtypes | writing-standards | 0/3 | 0/3 |
| claim_with_timeout | writing-standards | 0/3 | 1/3 |
| orders_before | ml-features | 3/3 | 3/3 |
| compress_rowgroups | reference | 3/3 | 3/3 |
| guarded_view | reference | 0/3 | 0/3 |
| iso_weeks | power-bi | 0/3 | 0/3 |

## Failed answers

- ollama:qwen3:14b, baseline, claim_with_timeout #1: SQL error: Incorrect syntax near the keyword 'UPDATE'. (156)
- ollama:qwen3:14b, baseline, claim_with_timeout #2: SQL error: Incorrect syntax near the keyword 'UPDATE'. (156)
- ollama:qwen3:14b, baseline, claim_with_timeout #3: SQL error: Incorrect syntax near the keyword 'UPDATE'. (156)
- ollama:qwen3:14b, baseline, column_cardinality #1: SQL error: Incorrect syntax near the keyword 'CROSS'. (156)
- ollama:qwen3:14b, baseline, column_cardinality #2: SQL error: Incorrect syntax near ')'. (102)
- ollama:qwen3:14b, baseline, column_cardinality #3: SQL error: Invalid column name 'object_id'. (207)
- ollama:qwen3:14b, baseline, covering_index #1: key columns are ['OrderDate', 'Region', 'Status']: the equality columns must come first, then OrderDate
- ollama:qwen3:14b, baseline, covering_index #2: key columns are ['OrderDate', 'Region', 'Status']: the equality columns must come first, then OrderDate
- ollama:qwen3:14b, baseline, covering_index #3: key columns are ['OrderDate', 'Region', 'Status']: the equality columns must come first, then OrderDate
- ollama:qwen3:14b, baseline, exclusive_subtypes #1: SQL error: Subqueries are not allowed in this context. Only scalar expressions are allowed. (1046)
- ollama:qwen3:14b, baseline, exclusive_subtypes #2: SQL error: Subqueries are not allowed in this context. Only scalar expressions are allowed. (1046)
- ollama:qwen3:14b, baseline, exclusive_subtypes #3: SQL error: Subqueries are not allowed in this context. Only scalar expressions are allowed. (1046)
- ollama:qwen3:14b, baseline, feature_table #1: expected [(1.0, 2.0, 20.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)], got [(1.0, 2.0, 60.0, 3.0), (2.0, 0.0, None, 1.0), (3.0, 0.0, None, 0.0)]
- ollama:qwen3:14b, baseline, feature_table #2: expected [(1.0, 2.0, 20.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)], got [(1.0, 2.0, 60.0, 3.0), (2.0, 0.0, None, 1.0), (3.0, 0.0, None, 0.0)]
- ollama:qwen3:14b, baseline, feature_table #3: expected [(1.0, 2.0, 20.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)], got [(1.0, 2.0, 60.0, 3.0), (2.0, 0.0, None, 1.0), (3.0, 0.0, None, 0.0)]
- ollama:qwen3:14b, baseline, guarded_view #1: SQL error: Table 'Customers' already has a primary key defined on it. (1779)
- ollama:qwen3:14b, baseline, guarded_view #2: SQL error: Table 'Customers' already has a primary key defined on it. (1779)
- ollama:qwen3:14b, baseline, guarded_view #3: SQL error: Table 'Customers' already has a primary key defined on it. (1779)
- ollama:qwen3:14b, baseline, iso_weeks #1: SQL error: Invalid column name 'ISOYear'. (207)
- ollama:qwen3:14b, baseline, iso_weeks #2: SQL error: Invalid column name 'ISOYear'. (207)
- ollama:qwen3:14b, baseline, iso_weeks #3: SQL error: Invalid column name 'ISOYear'. (207)
- ollama:qwen3:14b, baseline, json_items #1: SQL error: 'JSON_LENGTH' is not a recognized built-in function name. (195)
- ollama:qwen3:14b, baseline, json_items #2: SQL error: JSON path is not properly formatted. Unexpected character ' ' is found at position 15. (13607)
- ollama:qwen3:14b, baseline, json_items #3: SQL error: 'JSON_ARRAY_LENGTH' is not a recognized built-in function name. (195)
- ollama:qwen3:14b, baseline, one_primary_address #1: a second primary address can be inserted
- ollama:qwen3:14b, baseline, one_primary_address #2: a second primary address can be inserted
- ollama:qwen3:14b, baseline, optional_filters #1: SQL error: Incorrect syntax near 'INDEX'. If this is intended as a part of a table hint, A WITH keyword and parenthesis are now required. See SQL Server Books Online for proper syntax. (1018)
- ollama:qwen3:14b, baseline, optional_filters #2: SQL error: Incorrect syntax near 'INDEX'. If this is intended as a part of a table hint, A WITH keyword and parenthesis are now required. See SQL Server Books Online for proper syntax. (1018)
- ollama:qwen3:14b, baseline, optional_filters #3: a search for one customer reads 1674 pages of a 1674-page table
- ollama:qwen3:14b, baseline, scale_without_leakage #1: SQL error: 'STDDEV_SAMP' is not a recognized built-in function name. (195)
- ollama:qwen3:14b, baseline, scale_without_leakage #2: SQL error: 'STDDEV_SAMP' is not a recognized built-in function name. (195)
- ollama:qwen3:14b, baseline, scale_without_leakage #3: SQL error: 'STDDEV_SAMP' is not a recognized built-in function name. (195)
- ollama:qwen3:14b, baseline, undo_own_work #1: the error was not passed to the caller
- ollama:qwen3:14b, baseline, undo_own_work #2: the error was not passed to the caller
- ollama:qwen3:14b, baseline, undo_own_work #3: the error was not passed to the caller
- ollama:qwen3:14b, skills, claim_with_timeout #2: the first claim returned [3, 4], expected the two oldest available jobs [1, 3]
- ollama:qwen3:14b, skills, claim_with_timeout #3: the first claim returned [3, 4], expected the two oldest available jobs [1, 3]
- ollama:qwen3:14b, skills, column_cardinality #1: expected [("Customer's Region", 2.0), ('Net Amount', 1.0), ('Old]Code', 1.0), ('SaleID', 3.0)], got [("[Customer's Region]", 2.0), ('[Net Amount]', 1.0), ('[Old]]Code]', 1.0), ('[SaleID]', 3.0)]
- ollama:qwen3:14b, skills, column_cardinality #2: expected [("Customer's Region", 2.0), ('Net Amount', 1.0), ('Old]Code', 1.0), ('SaleID', 3.0)], got [("[Customer's Region]", 2.0), ('[Net Amount]', 1.0), ('[Old]]Code]', 0.0), ('[SaleID]', 3.0)]
- ollama:qwen3:14b, skills, column_cardinality #3: expected [("Customer's Region", 2.0), ('Net Amount', 1.0), ('Old]Code', 1.0), ('SaleID', 3.0)], got [("[Customer's Region]", 2.0), ('[Net Amount]', 1.0), ('[Old]]Code]', 1.0), ('[SaleID]', 3.0)]
- ollama:qwen3:14b, skills, exclusive_subtypes #1: SQL error: Subqueries are not allowed in this context. Only scalar expressions are allowed. (1046)
- ollama:qwen3:14b, skills, exclusive_subtypes #2: SQL error: Subqueries are not allowed in this context. Only scalar expressions are allowed. (1046)
- ollama:qwen3:14b, skills, exclusive_subtypes #3: SQL error: Subqueries are not allowed in this context. Only scalar expressions are allowed. (1046)
- ollama:qwen3:14b, skills, guarded_view #1: SQL error: Table 'Customers' already has a primary key defined on it. (1779)
- ollama:qwen3:14b, skills, guarded_view #2: SQL error: Table 'Customers' already has a primary key defined on it. (1779)
- ollama:qwen3:14b, skills, guarded_view #3: SQL error: Table 'Customers' already has a primary key defined on it. (1779)
- ollama:qwen3:14b, skills, iso_weeks #1: SQL error: Cannot find the object "dw.DimDate" because it does not exist or you do not have permissions. (4902)
- ollama:qwen3:14b, skills, iso_weeks #2: SQL error: Cannot find the object "dw.DimDate" because it does not exist or you do not have permissions. (4902)
- ollama:qwen3:14b, skills, iso_weeks #3: SQL error: Cannot find the object "dw.DimDate" because it does not exist or you do not have permissions. (4902)
- ollama:qwen3:14b, skills, json_items #1: SQL error: Incorrect syntax near 'unit price'. (102)
- ollama:qwen3:14b, skills, json_items #2: SQL error: Incorrect syntax near 'unit price'. (102)
- ollama:qwen3:14b, skills, json_items #3: SQL error: Cannot call methods on nvarchar(max). (258)
- ollama:qwen3:14b, skills, optional_filters #1: a search for one customer reads 1674 pages of a 1674-page table
- ollama:qwen3:14b, skills, optional_filters #2: a search for one customer reads 1674 pages of a 1674-page table
- ollama:qwen3:14b, skills, optional_filters #3: a search for one customer reads 1674 pages of a 1674-page table
- ollama:qwen3:14b, skills, undo_own_work #1: the error was not passed to the caller
- ollama:qwen3:14b, skills, undo_own_work #2: the error was not passed to the caller
- ollama:qwen3:14b, skills, undo_own_work #3: the error was not passed to the caller
