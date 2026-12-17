\# Demo #1: Lead-to-CRM \& BI Engine



An end-to-end B2B lead automation pipeline that captures incoming webhook events, routes them simultaneously into an operational CRM and an analytical PostgreSQL warehouse, deduplicates and scores leads in Python/SQL, and surfaces executive KPIs in Power BI.



\## Architecture



```text

Webhook (JSON) --> Make.com Router

&#x20;                     |-- Airtable CRM (Operational view for sales)

&#x20;                     `-- Aiven PostgreSQL (lead\_bi.raw\_leads)

&#x20;                                |

&#x20;                                v

&#x20;                      score\_leads.py (SQL dedup + Python scoring)

&#x20;                                |

&#x20;                                v

&#x20;                      lead\_bi.scored\_leads + v\_pipeline\_summary

&#x20;                                |

&#x20;                                v

&#x20;                      Power BI Executive Dashboard

```



\## Key Features

\- \*\*ELT Separation:\*\* Raw webhook events are preserved unmodified in `lead\_bi.raw\_leads` before transformation into `lead\_bi.scored\_leads`.

\- \*\*SQL Deduplication:\*\* Normalizes emails with `LOWER(TRIM(email))`, keeps the latest submission details per lead, and tracks `submission\_count` as an engagement signal.

\- \*\*Rule-Based B2B Scoring (0-100):\*\* Weighted across budget fit (40 pts), decision-maker seniority (30 pts), channel intent (20 pts), and repeat engagement (10 pts), assigning `Hot` (70+), `Warm` (40-69), or `Cold` (<40) tiers.

\- \*\*Idempotent Upserts:\*\* `ON CONFLICT (email) DO UPDATE` allows safe re-runs without creating duplicates.

\- \*\*Pure-Python DB Driver:\*\* Uses `pg8000` (no native DLL dependencies) for compatibility on restricted Windows environments.



\## Project Structure

\- `schema.sql` - PostgreSQL DDL for `lead\_bi.raw\_leads`, `lead\_bi.scored\_leads`, and `lead\_bi.v\_pipeline\_summary`.

\- `send\_mock\_leads.py` - Simulates B2B leads (including messy duplicates) hitting the Make.com webhook.

\- `score\_leads.py` - Deduplicates, scores, and upserts leads into `lead\_bi.scored\_leads`.

\- `demo1\_lead\_bi\_dashboard.pbix` - Power BI executive pipeline dashboard.

\- `.env.example` - Template for required environment variables.



\## Quick Start

1\. Run `schema.sql` against your PostgreSQL database.

2\. Copy `.env.example` to `.env` and fill in your Aiven PostgreSQL credentials and Make.com webhook URL.

3\. Install dependencies: `pip install pg8000 python-dotenv`

4\. Simulate incoming leads: `python send\_mock\_leads.py`

5\. Deduplicate and score leads: `python score\_leads.py`

