# SQL Server Knowledge Base for AI Agents

[![Check docs](https://github.com/dataandbytes/ms-sqlserver-knowledgebase/actions/workflows/check-docs.yml/badge.svg)](https://github.com/dataandbytes/ms-sqlserver-knowledgebase/actions/workflows/check-docs.yml)

**SQL Server and Power BI skills for AI coding agents, with the SQL checked against real SQL Server 2022 and 2025 on every pull request.**

Language models write T-SQL that looks right and often is not: options that do not exist, columns that are not in the system view, features from the wrong version. This project gives an agent 100 short, focused topics to read before it writes SQL, and tests those topics the way you would test code.

It installs into Claude Code, Codex, Kiro and OpenCode from one set of files.

## Why trust it

The content was written with AI. The first time every example was sent to a real SQL Server, **79 of 276 failed to parse**. Of those, 24 only lacked variable declarations, and some were deliberate fragments. Others were real errors, and some of the worst mistakes parsed perfectly and only showed up when the SQL was reviewed and run:

| What the AI-written version said | What testing showed |
|---|---|
| A calendar table that covers 100 years | It stopped in March 2011, with no error |
| A 70/15/15 train/test split | It produced 70/10/20 |
| Diagnostic queries for log size, blocking and encryption | They selected columns that SQL Server does not have |
| An `INT` column compared to a `VARCHAR` parameter forces a scan | The query plan shows a seek. The real problem is `VARCHAR` against `NVARCHAR` |
| `TOP ... WITH APPROXIMATE` for vector search on SQL Server 2025 | SQL Server 2025 rejects it. It needs `TOP_N` |
| Row-level security and an indexed view on the same table | SQL Server does not allow the combination (error 33265) |

The last two were caught while building this project, by the checks described below.

## Install

| Tool | Command or action |
|---|---|
| Claude Code | `claude plugin marketplace add dataandbytes/ms-sqlserver-knowledgebase`, then `claude plugin install sqlserver-knowledge@dataandbytes` |
| Codex | `npx skills add dataandbytes/ms-sqlserver-knowledgebase --skill '*' -a codex` |
| Kiro CLI | `npx skills add dataandbytes/ms-sqlserver-knowledgebase --skill '*' -a kiro-cli` |
| Kiro IDE | **Import a skill** from the URL of one folder in [skills/](skills/) |
| OpenCode | `npx skills add dataandbytes/ms-sqlserver-knowledgebase --skill '*' -a opencode` |

The `npx` commands use the open source [skills](https://github.com/vercel-labs/skills) installer and need Node.js. They install into the current project; add `-g` to install for your user. To install by hand, copy the folders in `skills/` to `.agents/skills/` (Codex, OpenCode), `.kiro/skills/` or `.claude/skills/`.

Then ask as you normally would:

> Create a date dimension with a fiscal year starting in July for Power BI. We are on SQL Server 2019.

> This DirectQuery report takes 40 seconds to load. Where do I start?

## Skills

| Skill | Topics | Covers |
|---|---|---|
| [sqlserver-power-bi](skills/sqlserver-power-bi/SKILL.md) | 12 | Storage modes, star schemas, query folding, incremental refresh, DirectQuery tuning, aggregations, row-level security |
| [sqlserver-performance](skills/sqlserver-performance/SKILL.md) | 29 | Execution plans, waits, indexes, statistics, parameter sniffing, blocking and deadlocks |
| [sqlserver-reference](skills/sqlserver-reference/SKILL.md) | 30 | Core T-SQL, security, partitioning, backup, availability groups, 2022 and 2025 features |
| [sqlserver-bi-reporting](skills/sqlserver-bi-reporting/SKILL.md) | 10 | Window functions, calendar tables, gaps and islands, cohorts, pivots |
| [sqlserver-ml-features](skills/sqlserver-ml-features/SKILL.md) | 8 | Feature tables, imputation, deterministic splits, data leakage |
| [sqlserver-writing-standards](skills/sqlserver-writing-standards/SKILL.md) | 11 | An opinionated design standard for application databases |

## How it works

```mermaid
flowchart LR
    Q[User request] --> D{Skill description<br/>matches?}
    D -->|yes| S[SKILL.md<br/>index of topics]
    S --> T[Agent reads the<br/>1 to 3 topics it needs]
    T --> A[SQL for the user's<br/>version and schema]
    subgraph CI [Every pull request]
        P[Parse every example] --> M[Compile system-view queries]
        M --> E[Run the Power BI topics<br/>and check the results]
    end
    CI -.->|verifies| T
```

**Context is loaded in stages.** An agent always sees six short descriptions, opens one index when a request matches, and reads only the topics it needs. Loading everything would crowd out the user's own code.

**One copy of each topic.** Agents differ in where they look for skills, but share the [Agent Skills](https://agentskills.io/specification) format. Each skill folder is self-contained with relative links, so every tool installs the same files. CI fails if an index and its topics disagree.

**Checks in order of cost:**

| Check | Catches | How |
|---|---|---|
| Links and skill format | Broken links, missing topics | [check_docs.py](scripts/check_docs.py) |
| Parse | Bad syntax, reserved words, invalid options | `SET PARSEONLY ON`, so nothing runs |
| Compile | System-view columns that do not exist | `sp_describe_first_result_set` |
| Execute | Wrong results, features that conflict | [test_power_bi.py](scripts/test_power_bi.py) builds a star schema, runs the topics, checks 15 results and rolls everything back |

## What is not proven

- Only the Power BI topics are executed in CI. The other SQL is parsed, and its system-view queries are compiled.
- The M and DAX examples are not run automatically.
- Explanations are not machine-checked. If you find one that is wrong, please open an issue.
- **The skills have not been shown to improve an agent's SQL.** In the first [benchmark](benchmark/README.md), with 180 answers run on SQL Server, Sonnet scored 38 of 45 both with and without them, and Haiku went from 21 to 23. The benchmark page explains what went wrong and what a fair retest needs.

## Run the checks

You need Python, an ODBC driver and any SQL Server 2022 or later. The scripts leave nothing on the server.

```bash
pip install pyodbc
export MSSQL_CONNECTION="Driver={ODBC Driver 18 for SQL Server};Server=localhost;Database=tempdb;Trusted_Connection=yes;TrustServerCertificate=yes"
python scripts/check_docs.py
python scripts/test_power_bi.py
```

**To add a topic,** create a file in a skill's `references/` folder with `topic`, `keywords` and `use_when` at the top, and list it in that skill's `SKILL.md`. Tag a block `sql fragment` if it is deliberately incomplete or wrong, or `sql 2025` if it needs that version.

## Other ways to use it

- **Retrieval (RAG):** index `skills/*/references/`. Each file is one topic with metadata for filtering.
- **Claude Projects:** connect this repository as a project source.
- **Reading:** the long-form guides cover [core T-SQL](mssql-server/mssql-server-knowledge-base.md), [performance](mssql-performancetuning/sql-server-performance-knowledge-base.md), [reporting](mssql-bireporting/sql-bi-reporting-knowledge-base.md), [ML features](mssql-ml/sql-ml-features-knowledge-base.md) and [writing standards](mssql-writing-standards/mssql-writing-Standards.md).

## Authors

- **KK** - domain expertise, content direction, and review
- **Claude (Anthropic)** — knowledge base authoring and RAG chunk generation
