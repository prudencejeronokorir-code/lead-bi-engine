import os
import ssl
import pg8000.dbapi
from dotenv import load_dotenv

load_dotenv()  # Reads values from your local .env file

# SSL context for Aiven PostgreSQL (for production, pass cafile="ca.pem")
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

DB_CONFIG = {
    "host": os.environ["PG_HOST"],
    "port": int(os.environ["PG_PORT"]),
    "database": os.environ["PG_DB"],
    "user": os.environ["PG_USER"],
    "password": os.environ["PG_PASSWORD"],
    "ssl_context": ssl_context,
}
CREATE_SCORED_TABLE_SQL = """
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
"""

DEDUPLICATE_SQL = """
WITH normalized AS (
    SELECT
        id,
        LOWER(TRIM(email)) AS clean_email,
        TRIM(full_name) AS full_name,
        TRIM(company) AS company,
        TRIM(job_title) AS job_title,
        TRIM(lead_source) AS lead_source,
        COALESCE(estimated_budget, 0) AS estimated_budget,
        notes,
        received_at
    FROM lead_bi.raw_leads
    WHERE email IS NOT NULL AND TRIM(email) <> ''
),
aggregated AS (
    SELECT
        clean_email,
        COUNT(*) AS submission_count,
        MIN(received_at) AS first_seen_at,
        MAX(received_at) AS last_seen_at
    FROM normalized
    GROUP BY clean_email
),
latest_record AS (
    SELECT DISTINCT ON (clean_email)
        clean_email,
        full_name,
        company,
        job_title,
        lead_source,
        estimated_budget,
        notes
    FROM normalized
    ORDER BY clean_email, received_at DESC, id DESC
)
SELECT
    l.clean_email,
    l.full_name,
    l.company,
    l.job_title,
    l.lead_source,
    l.estimated_budget,
    l.notes,
    a.submission_count,
    a.first_seen_at,
    a.last_seen_at
FROM latest_record l
JOIN aggregated a ON l.clean_email = a.clean_email;
"""

UPSERT_SQL = """
INSERT INTO lead_bi.scored_leads (
    email, full_name, company, job_title, lead_source,
    estimated_budget, notes, submission_count,
    lead_score, lead_tier, first_seen_at, last_seen_at, scored_at
)
VALUES (
    %s, %s, %s, %s, %s,
    %s, %s, %s,
    %s, %s, %s, %s, NOW()
)
ON CONFLICT (email) DO UPDATE SET
    full_name = EXCLUDED.full_name,
    company = EXCLUDED.company,
    job_title = EXCLUDED.job_title,
    lead_source = EXCLUDED.lead_source,
    estimated_budget = EXCLUDED.estimated_budget,
    notes = EXCLUDED.notes,
    submission_count = EXCLUDED.submission_count,
    lead_score = EXCLUDED.lead_score,
    lead_tier = EXCLUDED.lead_tier,
    first_seen_at = EXCLUDED.first_seen_at,
    last_seen_at = EXCLUDED.last_seen_at,
    scored_at = NOW();
"""


def calculate_lead_score(budget: float, job_title: str, source: str, submissions: int) -> tuple[int, str]:
    """Rule-based B2B lead scoring (0-100 scale)."""
    score = 0

    # 1. Budget fit (up to 40 pts)
    if budget >= 50000:
        score += 40
    elif budget >= 20000:
        score += 30
    elif budget >= 5000:
        score += 15
    elif budget > 0:
        score += 5

    # 2. Decision-maker seniority (up to 30 pts)
    title = (job_title or "").lower()
    if any(k in title for k in ["ceo", "cto", "ciso", "cfo", "chief", "vp", "vice president", "head", "director", "founder"]):
        score += 30
    elif any(k in title for k in ["manager", "lead"]):
        score += 18
    elif any(k in title for k in ["coordinator", "analyst", "specialist"]):
        score += 8

    # 3. Channel intent (up to 20 pts)
    src = (source or "").lower()
    if "referral" in src:
        score += 20
    elif "website" in src:
        score += 15
    elif "linkedin" in src:
        score += 12
    elif "cold" in src:
        score += 8
    elif "webinar" in src:
        score += 5

    # 4. Repeat engagement bonus (up to 10 pts)
    if submissions >= 2:
        score += 10

    score = min(score, 100)

    if score >= 70:
        tier = "Hot"
    elif score >= 40:
        tier = "Warm"
    else:
        tier = "Cold"

    return score, tier


def main():
    conn = pg8000.dbapi.connect(**DB_CONFIG)
    try:
        cur = conn.cursor()

        # Ensure target table exists
        cur.execute(CREATE_SCORED_TABLE_SQL)

        # Pull deduplicated leads from raw_leads
        cur.execute(DEDUPLICATE_SQL)
        rows = cur.fetchall()

        scored_records = []
        for row in rows:
            (
                email, full_name, company, job_title, lead_source,
                estimated_budget, notes, submission_count,
                first_seen_at, last_seen_at
            ) = row

            score, tier = calculate_lead_score(
                float(estimated_budget), job_title, lead_source, submission_count
            )

            scored_records.append((
                email, full_name, company, job_title, lead_source,
                estimated_budget, notes, submission_count,
                score, tier, first_seen_at, last_seen_at,
            ))

        if scored_records:
            cur.executemany(UPSERT_SQL, scored_records)

        conn.commit()
    finally:
        conn.close()

    print(f"Processed and scored {len(scored_records)} unique lead(s) into lead_bi.scored_leads.")


if __name__ == "__main__":
    main()