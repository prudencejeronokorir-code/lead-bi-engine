import json
import os
import time
import urllib.request
from dotenv import load_dotenv

load_dotenv()
WEBHOOK_URL = os.environ["MAKE_WEBHOOK_URL"]

mock_leads = [
    {
        "external_event_id": "evt_1002",
        "full_name": "David Kimani",
        "email": "david.kimani@savannahfintech.co.ke",
        "company": "Savannah FinTech",
        "job_title": "CTO",
        "lead_source": "Referral",
        "estimated_budget": 45000,
        "notes": "Replacing legacy CRM; needs PostgreSQL BI sync before Q2."
    },
    {
        "external_event_id": "evt_1003",
        "full_name": "Sarah Jenkins",
        "email": "sarah.jenkins@northstarcloud.io",
        "company": "Northstar Cloud",
        "job_title": "Head of Revenue Ops",
        "lead_source": "Website Form",
        "estimated_budget": 28000,
        "notes": "Inbound demo request for multi-region pipeline tracking."
    },
    {
        "external_event_id": "evt_1004",
        "full_name": "Amara Okafor",
        "email": "  AMARA.OKAFOR@acmelogistics.com ",
        "company": "Acme Logistics",
        "job_title": "VP of Operations",
        "lead_source": "Referral",
        "estimated_budget": 22000,
        "notes": "Follow-up submission with revised Q1 budget."
    },
    {
        "external_event_id": "evt_1005",
        "full_name": "Tariq Al-Mansoor",
        "email": "tariq@gulffreight.ae",
        "company": "Gulf Freight Systems",
        "job_title": "Managing Director",
        "lead_source": "LinkedIn",
        "estimated_budget": 85000,
        "notes": "Enterprise fleet logistics; wants executive KPI dashboard."
    },
    {
        "external_event_id": "evt_1006",
        "full_name": "Elena Rostova",
        "email": "elena.r@balticretail.eu",
        "company": "Baltic Retail Group",
        "job_title": "Marketing Coordinator",
        "lead_source": "Webinar",
        "estimated_budget": 3500,
        "notes": "Attended automation webinar; exploring starter options."
    },
    {
        "external_event_id": "evt_1007",
        "full_name": "Marcus Vance",
        "email": "mvance@ironcladsecurity.com",
        "company": "Ironclad Security",
        "job_title": "CISO",
        "lead_source": "Referral",
        "estimated_budget": 60000,
        "notes": "Strict data residency requirements; needs self-hosted BI."
    },
    {
        "external_event_id": "evt_1008",
        "full_name": "Priya Nair",
        "email": "priya.nair@vervehealth.in",
        "company": "Verve Health Tech",
        "job_title": "Operations Manager",
        "lead_source": "Cold Outreach",
        "estimated_budget": 12000,
        "notes": "Replied to outbound sequence; requested pricing sheet."
    },
    {
        "external_event_id": "evt_1009",
        "full_name": "David Kimani",
        "email": "david.kimani@savannahfintech.co.ke",
        "company": "Savannah FinTech",
        "job_title": "CTO",
        "lead_source": "Website Form",
        "estimated_budget": 50000,
        "notes": "Submitted website form to book technical scoping call."
    },
    {
        "external_event_id": "evt_1010",
        "full_name": "Lucas Meyer",
        "email": "lucas.meyer@alpinemanufacturing.de",
        "company": "Alpine Manufacturing",
        "job_title": "IT Director",
        "lead_source": "Website Form",
        "estimated_budget": 32000,
        "notes": "Consolidating ERP and CRM lead pipelines."
    },
    {
        "external_event_id": "evt_1011",
        "full_name": "Chloe Bennett",
        "email": "chloe@sparkstudio.co",
        "company": "Spark Creative Studio",
        "job_title": "Intern",
        "lead_source": "Webinar",
        "estimated_budget": 0,
        "notes": "Researching tools for a class project."
    },
    {
        "external_event_id": "evt_1012",
        "full_name": "Elena Rostova",
        "email": "elena.r@balticretail.eu",
        "company": "Baltic Retail Group",
        "job_title": "Marketing Manager",
        "lead_source": "LinkedIn",
        "estimated_budget": 7500,
        "notes": "Updated role and budget after internal review."
    }
]

for lead in mock_leads:
    data = json.dumps(lead).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        print(f"Sent {lead['external_event_id']} ({lead['full_name']}) -> {resp.status}")
    time.sleep(0.5)  # Gentle pacing so Make.com processes each webhook cleanly