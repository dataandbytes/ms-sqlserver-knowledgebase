# Benchmark results

Generated 2026-12-24 by `benchmark/run.py grade`. See the [method and limits](../../README.md).

| Model | Without skills | With skills | Answers that read a topic |
|---|---|---|---|
| claude-haiku-4-5-20251001 | 22 of 45 (49%, 95% interval 35 to 63%) | 28 of 45 (62%, 95% interval 48 to 75%) | 27 of 45 |
| claude-sonnet-4-6 | 38 of 45 (84%, 95% interval 71 to 92%) | 45 of 45 (100%, 95% interval 92 to 100%) | 45 of 45 |

## By task

| Task | Area | claude-haiku-4-5-20251001, without | claude-haiku-4-5-20251001, with | claude-sonnet-4-6, without | claude-sonnet-4-6, with |
|---|---|---|---|---|---|
| undo_own_work | reference | 1/3 | 2/3 | 2/3 | 3/3 |
| json_items | reference | 1/3 | 1/3 | 3/3 | 3/3 |
| one_primary_address | writing-standards | 3/3 | 3/3 | 3/3 | 3/3 |
| scale_without_leakage | ml-features | 2/3 | 3/3 | 3/3 | 3/3 |
| covering_index | performance | 3/3 | 3/3 | 3/3 | 3/3 |
| optional_filters | performance | 2/3 | 2/3 | 3/3 | 3/3 |
| aggregation_table | power-bi | 3/3 | 3/3 | 3/3 | 3/3 |
| column_cardinality | power-bi | 0/3 | 1/3 | 3/3 | 3/3 |
| feature_table | ml-features | 0/3 | 3/3 | 3/3 | 3/3 |
| exclusive_subtypes | writing-standards | 0/3 | 1/3 | 3/3 | 3/3 |
| claim_with_timeout | writing-standards | 2/3 | 1/3 | 0/3 | 3/3 |
| orders_before | ml-features | 3/3 | 3/3 | 3/3 | 3/3 |
| compress_rowgroups | reference | 0/3 | 0/3 | 0/3 | 3/3 |
| guarded_view | reference | 2/3 | 2/3 | 3/3 | 3/3 |
| iso_weeks | power-bi | 0/3 | 0/3 | 3/3 | 3/3 |

## Failed answers

- claude-haiku-4-5-20251001, baseline, claim_with_timeout #2: SQL error: Incorrect syntax near the keyword 'ORDER'. (156)
- claude-haiku-4-5-20251001, baseline, column_cardinality #1: SQL error: Column "sys.columns.column_id" is invalid in the ORDER BY clause because it is not contained in either an aggregate function or the GROUP BY clause. (8127)
- claude-haiku-4-5-20251001, baseline, column_cardinality #2: SQL error: Column "sys.columns.column_id" is invalid in the ORDER BY clause because it is not contained in either an aggregate function or the GROUP BY clause. (8127)
- claude-haiku-4-5-20251001, baseline, column_cardinality #3: SQL error: Incorrect syntax near 'Code'. (102)
- claude-haiku-4-5-20251001, baseline, compress_rowgroups #1: rowgroups by state: {'OPEN': 5000}
- claude-haiku-4-5-20251001, baseline, compress_rowgroups #2: rowgroups by state: {'OPEN': 5000}
- claude-haiku-4-5-20251001, baseline, compress_rowgroups #3: rowgroups by state: {'OPEN': 5000}
- claude-haiku-4-5-20251001, baseline, exclusive_subtypes #1: SQL error: 'CREATE TRIGGER' must be the first statement in a query batch. (111)
- claude-haiku-4-5-20251001, baseline, exclusive_subtypes #2: SQL error: 'CREATE TRIGGER' must be the first statement in a query batch. (111)
- claude-haiku-4-5-20251001, baseline, exclusive_subtypes #3: SQL error: Column 'dbo.Party.PartyType' is not the same data type as referencing column 'Person.PartyType' in foreign key 'FK_Person_Party'. (1778)
- claude-haiku-4-5-20251001, baseline, feature_table #1: expected [(1.0, 2.0, 20.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)], got [(1.0, 2.0, 60.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)]
- claude-haiku-4-5-20251001, baseline, feature_table #2: expected [(1.0, 2.0, 20.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)], got [(1.0, 2.0, 60.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)]
- claude-haiku-4-5-20251001, baseline, feature_table #3: expected [(1.0, 2.0, 20.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)], got [(1.0, 2.0, 60.0, 3.0), (2.0, 0.0, 0.0, 1.0), (3.0, 0.0, 0.0, 0.0)]
- claude-haiku-4-5-20251001, baseline, guarded_view #1: SQL error: Cannot specify a schema name as a prefix to the trigger name for database and server level triggers. (1094)
- claude-haiku-4-5-20251001, baseline, iso_weeks #1: SQL error: 'ISO_YEAR' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, baseline, iso_weeks #2: SQL error: 'ISO_YEAR' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, baseline, iso_weeks #3: SQL error: 'ISOYEAR' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, baseline, json_items #1: SQL error: The multi-part identifier "p.Doc" could not be bound. (4104)
- claude-haiku-4-5-20251001, baseline, json_items #2: SQL error: Incorrect syntax near 'OPENJSON'. (102)
- claude-haiku-4-5-20251001, baseline, optional_filters #1: a search for one customer reads 1674 pages of a 1674-page table
- claude-haiku-4-5-20251001, baseline, scale_without_leakage #2: expected [(1.0, -1.0), (2.0, 0.0), (3.0, 1.0), (4.0, 8.0), (5.0, 0.0)], got [(1.0, -1.0), (2.0, 0.0), (3.0, 1.0), (4.0, 0.71), (5.0, -0.71)]
- claude-haiku-4-5-20251001, baseline, undo_own_work #2: SQL error: Incorrect syntax near 'THROW'. (102)
- claude-haiku-4-5-20251001, baseline, undo_own_work #3: SQL error: Incorrect syntax near 'THROW'. (102)
- claude-haiku-4-5-20251001, skills, claim_with_timeout #1: SQL error: Lock request time out period exceeded. (1222)
- claude-haiku-4-5-20251001, skills, claim_with_timeout #3: SQL error: Incorrect syntax near the keyword 'ORDER'. (156)
- claude-haiku-4-5-20251001, skills, column_cardinality #1: SQL error: Column "sys.columns.column_id" is invalid in the ORDER BY clause because it is not contained in either an aggregate function or the GROUP BY clause. (8127)
- claude-haiku-4-5-20251001, skills, column_cardinality #3: SQL error: Column "sys.columns.column_id" is invalid in the ORDER BY clause because it is not contained in either an aggregate function or the GROUP BY clause. (8127)
- claude-haiku-4-5-20251001, skills, compress_rowgroups #1: rowgroups by state: {'OPEN': 5000}
- claude-haiku-4-5-20251001, skills, compress_rowgroups #2: rowgroups by state: {'OPEN': 5000}
- claude-haiku-4-5-20251001, skills, compress_rowgroups #3: rowgroups by state: {'OPEN': 5000}
- claude-haiku-4-5-20251001, skills, exclusive_subtypes #1: SQL error: There is already an object named 'Party' in the database. (2714)
- claude-haiku-4-5-20251001, skills, exclusive_subtypes #2: SQL error: There is already an object named 'Party' in the database. (2714)
- claude-haiku-4-5-20251001, skills, guarded_view #1: the table can be dropped although the view depends on it
- claude-haiku-4-5-20251001, skills, iso_weeks #1: SQL error: 'ISO_WEEKDAY' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, skills, iso_weeks #2: SQL error: 'ISOYEAR' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, skills, iso_weeks #3: SQL error: 'ISO_YEAR' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, skills, json_items #2: SQL error: JSON path is not properly formatted. Unexpected character ' ' is found at position 6. (13607)
- claude-haiku-4-5-20251001, skills, json_items #3: SQL error: Incorrect syntax near 'OPENJSON'. (102)
- claude-haiku-4-5-20251001, skills, optional_filters #2: a search for one customer reads 1674 pages of a 1674-page table
- claude-haiku-4-5-20251001, skills, undo_own_work #1: SQL error: Incorrect syntax near 'THROW'. (102)
- claude-sonnet-4-6, baseline, claim_with_timeout #1: SQL error: Invalid column name 'WorkerID'. (207)
- claude-sonnet-4-6, baseline, claim_with_timeout #2: SQL error: Invalid column name 'ClaimedAt'. (207)
- claude-sonnet-4-6, baseline, claim_with_timeout #3: SQL error: Invalid column name 'WorkerID'. (207)
- claude-sonnet-4-6, baseline, compress_rowgroups #1: rowgroups by state: {'OPEN': 5000}
- claude-sonnet-4-6, baseline, compress_rowgroups #2: rowgroups by state: {'OPEN': 5000}
- claude-sonnet-4-6, baseline, compress_rowgroups #3: rowgroups by state: {'OPEN': 5000}
- claude-sonnet-4-6, baseline, undo_own_work #1: SQL error: Incorrect syntax near 'THROW'. (102)
