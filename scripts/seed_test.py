"""
Seeds the database with The AI Impact as a local test client.
Run once after first setting up the server: python scripts/seed_test.py
"""
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "clients.db"

if not DB_PATH.exists():
    print("Database not found. Start the server once first to initialise it, then re-run this script.")
    sys.exit(1)

TEST_TOKEN = "ai-impact-local-test"
CLIENT_ID = "ai-impact-test"

conn = sqlite3.connect(DB_PATH)
conn.execute("DELETE FROM profiles WHERE client_id = ?", (CLIENT_ID,))
conn.execute("DELETE FROM clients WHERE id = ?", (CLIENT_ID,))
conn.execute(
    "INSERT INTO clients (id, name, token, active, created_at) VALUES (?, ?, ?, 1, ?)",
    (CLIENT_ID, "The AI Impact (Test)", TEST_TOKEN, datetime.utcnow().isoformat())
)
conn.execute(
    """INSERT INTO profiles
       (client_id, brand_name, niche, icp, tone, platforms, content_style, avoid, examples)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
    (
        CLIENT_ID,
        "The AI Impact",
        "Practical AI education and automation for business owners and marketers",
        "Solopreneurs, SMB owners, and marketing professionals aged 28-45 who want to use AI practically in their business without the hype. They are action-oriented, time-poor, and skeptical of overpromised AI tools.",
        "Direct, no-hype, utility-first. Practical over theoretical. Confident without being arrogant. Like a smart friend who actually uses these tools, not a guru selling a course.",
        json.dumps(["linkedin", "tiktok", "newsletter"]),
        "Short punchy sentences. Lead with the result or the insight, not the setup. Educational with personality. Real examples over hypothetical ones. Never use the word 'leverage'.",
        json.dumps(["hype language (game-changer, revolutionary, unlock your potential)", "corporate jargon", "excessive hashtags", "vague takeaways with no actionable step", "starting posts with 'I' on LinkedIn"]),
        json.dumps([
            "Most people use AI like a search engine. They ask it questions and accept whatever comes back. The people getting real results treat it like a junior team member — they brief it properly, check its work, and iterate.",
            "We tested 6 AI tools for content research last month. 4 of them were slower than just doing it manually. Here's what actually saved us time."
        ])
    )
)
conn.commit()
conn.close()

print("✓ Test client seeded.\n")
print(f"Token: {TEST_TOKEN}\n")
print("Add this to ~/.claude/settings.json under mcpServers:\n")
print(json.dumps({
    "ai-impact": {
        "type": "http",
        "url": "http://localhost:8000/mcp",
        "headers": {"Authorization": f"Bearer {TEST_TOKEN}"}
    }
}, indent=2))
