Demo #1: Lead-to-CRM \& BI Engine



An end-to-end B2B lead automation pipeline that captures incoming webhook events, routes them simultaneously into an operational CRM and an analytical PostgreSQL warehouse, deduplicates and scores leads in Python/SQL, and surfaces executive KPIs in Power BI.



\## Architecture



```text

Webhook (JSON) --> Make.com Router

                     |-- Airtable CRM (Operational view for sales)

                     `-- Aiven PostgreSQL (lead_bi.raw_leads)

                                |

                                v

                      score_leads.py (SQL dedup + Python scoring)

                                |

                                v

                      lead_bi.scored_leads + pipeline_summary

                                |

                                v

                      Power BI Executive Dashboard

```



Key Features

\- ELT Separation: Raw webhook events are preserved unmodified in `lead_bi.raw_leads` before transformation into `lead_bi.scored_leads`.

\- SQL Deduplication: Normalizes emails with `LOWER(TRIM(email))`, keeps the latest submission details per lead, and tracks `submission_count` as an engagement signal.

\- Rule-Based B2B Scoring (0-100): Weighted across budget fit (40 pts), decision-maker seniority (30 pts), channel intent (20 pts), and repeat engagement (10 pts), assigning `Hot` (70+), `Warm` (40-69), or `Cold` (<40) tiers.

\- Idempotent Upserts: `ON CONFLICT (email) DO UPDATE` allows safe re-runs without creating duplicates.

\- Pure-Python DB Driver: Uses `pg8000` (no native DLL dependencies) for compatibility on restricted Windows environments.



 Project Structure

\- `schema.sql` - PostgreSQL DDL for `lead_bi.raw_leads`, `lead_bi.scored_leads`, and `lead_bi.v_pipeline_summary`.

\- `send_mock_leads.py` - Simulates B2B leads (including messy duplicates) hitting the Make.com webhook.

\- `score_leads.py` - Deduplicates, scores, and upserts leads into `lead_bi.scored_leads`.

\- `demo1_lead_bi_dashboard.pbix` - Power BI executive pipeline dashboard.

\- `.env.example` - Template for required environment variables.



\## Quick Start

1\. Run `schema.sql` against your PostgreSQL database.

2\. Copy `.env.example` to `.env` and fill in your Aiven PostgreSQL credentials and Make.com webhook URL.

3\. Install dependencies: `pip install pg8000 python-dotenv`

4\. Simulate incoming leads: `python send_mock_leads.py`

5\. Deduplicate and score leads: `python score_leads.py`

