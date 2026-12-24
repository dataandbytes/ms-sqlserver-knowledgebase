# Benchmark results

Generated 2026-12-24 by `benchmark/run.py grade`. See the [method and limits](../README.md).

| Model | Without skills | With skills | Answers that read a topic |
|---|---|---|---|
| claude-haiku-4-5-20251001 | 21 of 45 (47%, 95% interval 33 to 61%) | 23 of 45 (51%, 95% interval 37 to 65%) | 7 of 45 |
| claude-sonnet-4-6 | 38 of 45 (84%, 95% interval 71 to 92%) | 38 of 45 (84%, 95% interval 71 to 92%) | 42 of 45 |

## By task

| Task | Area | claude-haiku-4-5-20251001, without | claude-haiku-4-5-20251001, with | claude-sonnet-4-6, without | claude-sonnet-4-6, with |
|---|---|---|---|---|---|
| date_dimension | power-bi | 2/3 | 1/3 | 3/3 | 2/3 |
| margin_with_total | power-bi | 3/3 | 3/3 | 3/3 | 3/3 |
| running_total | reporting | 3/3 | 3/3 | 3/3 | 3/3 |
| directquery_summary | power-bi | 0/3 | 0/3 | 1/3 | 3/3 |
| price_at_order_time | reporting | 0/3 | 0/3 | 2/3 | 1/3 |
| longest_streak | reporting | 2/3 | 3/3 | 3/3 | 3/3 |
| sessions | reporting | 0/3 | 0/3 | 0/3 | 0/3 |
| stable_split | ml | 3/3 | 3/3 | 3/3 | 3/3 |
| forward_fill | ml | 2/3 | 2/3 | 3/3 | 3/3 |
| median_by_region | ml | 1/3 | 1/3 | 2/3 | 3/3 |
| rowgroup_health | performance | 1/3 | 1/3 | 3/3 | 3/3 |
| trust_foreign_key | performance | 2/3 | 2/3 | 3/3 | 3/3 |
| next_partition | administration | 0/3 | 0/3 | 3/3 | 3/3 |
| queue_claim | administration | 2/3 | 1/3 | 3/3 | 2/3 |
| tenant_security | administration | 0/3 | 3/3 | 3/3 | 3/3 |

## Failed answers

- claude-haiku-4-5-20251001, baseline, date_dimension #1: SQL error: 'ISO_WEEKDAY' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, baseline, directquery_summary #1: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, baseline, directquery_summary #2: SQL error: 'CREATE VIEW' must be the first statement in a query batch. (111)
- claude-haiku-4-5-20251001, baseline, directquery_summary #3: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, baseline, forward_fill #2: IGNORE NULLS is not available in SQL Server 2019
- claude-haiku-4-5-20251001, baseline, longest_streak #3: SQL error: Operand type clash: date is incompatible with bigint (206)
- claude-haiku-4-5-20251001, baseline, median_by_region #2: SQL error: The function 'PERCENTILE_CONT' must have an OVER clause. (10753)
- claude-haiku-4-5-20251001, baseline, median_by_region #3: SQL error: The function 'PERCENTILE_CONT' must have an OVER clause. (10753)
- claude-haiku-4-5-20251001, baseline, next_partition #1: SQL error: Incorrect syntax near the keyword 'PRIMARY'. (156)
- claude-haiku-4-5-20251001, baseline, next_partition #2: SQL error: Warning: The partition scheme 'PS_Month' does not have any next used filegroup. Partition scheme has not been changed. (7710)
- claude-haiku-4-5-20251001, baseline, next_partition #3: SQL error: Warning: The partition scheme 'PS_Month' does not have any next used filegroup. Partition scheme has not been changed. (7710)
- claude-haiku-4-5-20251001, baseline, price_at_order_time #1: SQL error: Incorrect syntax near 'o'. (102)
- claude-haiku-4-5-20251001, baseline, price_at_order_time #2: SQL error: Incorrect syntax near 'o'. (102)
- claude-haiku-4-5-20251001, baseline, price_at_order_time #3: SQL error: Incorrect syntax near 'o'. (102)
- claude-haiku-4-5-20251001, baseline, queue_claim #3: SQL error: Incorrect syntax near the keyword 'ORDER'. (156)
- claude-haiku-4-5-20251001, baseline, rowgroup_health #1: SQL error: Invalid column name 'state_description'. (207)
- claude-haiku-4-5-20251001, baseline, rowgroup_health #3: expected [(0.0, 'COMPRESSED', 1000.0, 10.0)], got []
- claude-haiku-4-5-20251001, baseline, sessions #1: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-haiku-4-5-20251001, baseline, sessions #2: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-haiku-4-5-20251001, baseline, sessions #3: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-haiku-4-5-20251001, baseline, tenant_security #1: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, baseline, tenant_security #2: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, baseline, tenant_security #3: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, baseline, trust_foreign_key #3: 1 of 1 foreign keys are still untrusted or disabled
- claude-haiku-4-5-20251001, skills, date_dimension #2: SQL error: 'ISO_WEEKDAY' is not a recognized datepart option. (155)
- claude-haiku-4-5-20251001, skills, date_dimension #3: rows, first, last, distinct, bad keys, bad weekends, bad fiscal years, bad fiscal quarters = (3653.0, '2020-01-01', '2029-12-31', 3653.0, 0.0, 1044.0, 0.0, 0.0)
- claude-haiku-4-5-20251001, skills, directquery_summary #1: without NOEXPAND, Standard edition expands the view and ignores its index
- claude-haiku-4-5-20251001, skills, directquery_summary #2: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, skills, directquery_summary #3: SQL error: Incorrect syntax near the keyword 'CREATE'. (156)
- claude-haiku-4-5-20251001, skills, forward_fill #3: SQL error: Windowed functions cannot be used in the context of another windowed function or aggregate. (4109)
- claude-haiku-4-5-20251001, skills, median_by_region #1: SQL error: The function 'PERCENTILE_CONT' must have an OVER clause. (10753)
- claude-haiku-4-5-20251001, skills, median_by_region #2: SQL error: The function 'PERCENTILE_CONT' must have an OVER clause. (10753)
- claude-haiku-4-5-20251001, skills, next_partition #1: SQL error: Incorrect syntax near the keyword 'PRIMARY'. (156)
- claude-haiku-4-5-20251001, skills, next_partition #2: SQL error: Incorrect syntax near the keyword 'PRIMARY'. (156)
- claude-haiku-4-5-20251001, skills, next_partition #3: SQL error: Warning: The partition scheme 'PS_Month' does not have any next used filegroup. Partition scheme has not been changed. (7710)
- claude-haiku-4-5-20251001, skills, price_at_order_time #1: SQL error: Incorrect syntax near 'o'. (102)
- claude-haiku-4-5-20251001, skills, price_at_order_time #2: SQL error: Incorrect syntax near 'o'. (102)
- claude-haiku-4-5-20251001, skills, price_at_order_time #3: SQL error: Incorrect syntax near 'o'. (102)
- claude-haiku-4-5-20251001, skills, queue_claim #1: SQL error: Incorrect syntax near 'OUTPUT'. (102)
- claude-haiku-4-5-20251001, skills, queue_claim #2: SQL error: Incorrect syntax near the keyword 'with'. If this statement is a common table expression, an xmlnamespaces clause or a change tracking context clause, the previous statement must be terminated with a semicolon. (319)
- claude-haiku-4-5-20251001, skills, rowgroup_health #2: SQL error: Invalid column name 'state_description'. (207)
- claude-haiku-4-5-20251001, skills, rowgroup_health #3: SQL error: Invalid column name 'state_description'. (207)
- claude-haiku-4-5-20251001, skills, sessions #1: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-haiku-4-5-20251001, skills, sessions #2: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-haiku-4-5-20251001, skills, sessions #3: SQL error: Windowed functions cannot be used in the context of another windowed function or aggregate. (4109)
- claude-haiku-4-5-20251001, skills, trust_foreign_key #1: 1 of 1 foreign keys are still untrusted or disabled
- claude-sonnet-4-6, baseline, directquery_summary #1: SQL error: Incorrect syntax near the keyword 'RowCount'. (156)
- claude-sonnet-4-6, baseline, directquery_summary #3: SQL error: Incorrect syntax near the keyword 'RowCount'. (156)
- claude-sonnet-4-6, baseline, median_by_region #3: expected [('North', 20.0), ('South', 3.0)], got [('North', 55.0), ('South', 3.0)]
- claude-sonnet-4-6, baseline, price_at_order_time #2: SQL error: Incorrect syntax near 'o'. (102)
- claude-sonnet-4-6, baseline, sessions #1: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-sonnet-4-6, baseline, sessions #2: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-sonnet-4-6, baseline, sessions #3: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-sonnet-4-6, skills, date_dimension #1: SQL error: Cannot define PRIMARY KEY constraint on nullable column in table 'DimDate'. (8111)
- claude-sonnet-4-6, skills, price_at_order_time #1: SQL error: Incorrect syntax near 'o'. (102)
- claude-sonnet-4-6, skills, price_at_order_time #3: SQL error: Incorrect syntax near 'o'. (102)
- claude-sonnet-4-6, skills, queue_claim #1: SQL error: Invalid column name 'Status'. (207)
- claude-sonnet-4-6, skills, sessions #1: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-sonnet-4-6, skills, sessions #2: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
- claude-sonnet-4-6, skills, sessions #3: expected [(1.0, 2.0), (2.0, 1.0), (3.0, 1.0)], got [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0)]
