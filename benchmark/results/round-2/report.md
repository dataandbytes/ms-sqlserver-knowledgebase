# Benchmark results

Generated 2026-12-24 by `benchmark/run.py grade`. See the [method and limits](../../README.md).

| Model | Without skills | With skills | Answers that read a topic |
|---|---|---|---|
| claude-haiku-4-5-20251001 | 3 of 5 (60%, 95% interval 23 to 88%) | 3 of 4 (75%, 95% interval 30 to 95%) | 1 of 4 |
| claude-sonnet-4-6 | 3 of 4 (75%, 95% interval 30 to 95%) | 3 of 3 (100%, 95% interval 44 to 100%) | 3 of 3 |

## By task

| Task | Area | claude-haiku-4-5-20251001, without | claude-haiku-4-5-20251001, with | claude-sonnet-4-6, without | claude-sonnet-4-6, with |
|---|---|---|---|---|---|
| undo_own_work | reference | 1/1 | 0/1 | 0/1 | 1/1 |
| json_items | reference | 0/1 | 1/1 | 1/1 | 1/1 |
| one_primary_address | writing-standards | | 1/1 | 1/1 | |
| scale_without_leakage | ml-features | 1/1 | 1/1 | 1/1 | 1/1 |
| covering_index | performance | 1/1 | | | |
| optional_filters | performance | 0/1 | | | |
| aggregation_table | power-bi | | | | |
| column_cardinality | power-bi | | | | |
| feature_table | ml-features | | | | |
| exclusive_subtypes | writing-standards | | | | |
| claim_with_timeout | writing-standards | | | | |
| orders_before | ml-features | | | | |
| compress_rowgroups | reference | | | | |
| guarded_view | reference | | | | |
| iso_weeks | power-bi | | | | |

## Failed answers

- claude-haiku-4-5-20251001, baseline, json_items #1: SQL error: The multi-part identifier "p.Doc" could not be bound. (4104)
- claude-haiku-4-5-20251001, baseline, optional_filters #1: a search for one customer reads 1674 pages of a 1674-page table
- claude-haiku-4-5-20251001, skills, undo_own_work #1: SQL error: Incorrect syntax near 'THROW'. (102)
- claude-sonnet-4-6, baseline, undo_own_work #1: SQL error: Incorrect syntax near 'THROW'. (102)
