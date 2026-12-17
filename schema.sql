CREATE SCHEMA IF NOT EXISTS lead_bi;

-- 1. Raw event landing table (untouched audit log from Make.com)
CREATE TABLE IF NOT EXISTS lead_bi.raw_leads (
    id SERIAL PRIMARY KEY,
    external_event_id TEXT,
    full_name TEXT,
    email TEXT NOT NULL,
    company TEXT,
    job_title TEXT,
    lead_source TEXT,
    estimated_budget NUMERIC(12, 2),
    notes TEXT,
    received_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Deduplicated & scored BI table (populated by score_leads.py)
CREATE TABLE IF NOT EXISTS lead_bi.scored_leads (
    email TEXT PRIMARY KEY,
    full_name TEXT,
    company TEXT,
    job_title TEXT,
    lead_source TEXT,
    estimated_budget NUMERIC(12, 2),
    notes TEXT,
    submission_count INT NOT NULL,
    lead_score INT NOT NULL,
    lead_tier TEXT NOT NULL,
    first_seen_at TIMESTAMPTZ,
    last_seen_at TIMESTAMPTZ,
    scored_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Executive summary view for BI validation
CREATE OR REPLACE VIEW lead_bi.v_pipeline_summary AS
SELECT
    lead_tier,
    lead_source,
    COUNT(*) AS unique_leads,
    SUM(estimated_budget) AS total_pipeline_value,
    ROUND(AVG(lead_score), 1) AS avg_lead_score,
    SUM(submission_count) AS total_submissions
FROM lead_bi.scored_leads
GROUP BY lead_tier, lead_source
ORDER BY total_pipeline_value DESC;