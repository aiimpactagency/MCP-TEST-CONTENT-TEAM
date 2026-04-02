"""
Add a new client to the database.
Run: python scripts/add_client.py
Fill in answers from the client's brand profile questionnaire.
"""
import json
import secrets
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "clients.db"

RAILWAY_URL = "https://YOUR-APP.railway.app/mcp"  # Update once Railway is live


def prompt(label, required=True):
    while True:
        val = input(f"{label}: ").strip()
        if val or not required:
            return val
        print("  This field is required.")


def prompt_list(label):
    raw = prompt(label)
    return [x.strip() for x in raw.split(",") if x.strip()]


def prompt_examples():
    print("Example posts (paste each one, press Enter twice when done):")
    examples = []
    while True:
        line = input("> ").strip()
        if not line:
            if examples:
                break
            print("  Add at least one example.")
        else:
            examples.append(line)
    return examples


def main():
    print("\n=== Add New Client ===\n")

    name         = prompt("Internal name (e.g. 'Acme Corp')")
    brand_name   = prompt("Brand name")
    niche        = prompt("Niche / what they do")
    icp          = prompt("Ideal client profile (ICP)")
    tone         = prompt("Tone of voice")
    content_style = prompt("Content style")
    platforms    = prompt_list("Platforms (comma-separated, e.g. linkedin, tiktok)")
    avoid        = prompt_list("Words/topics to avoid (comma-separated)")
    examples     = prompt_examples()

    own_perplexity = prompt("Client's own Perplexity key (leave blank to use server key)", required=False) or None
    own_firecrawl  = prompt("Client's own Firecrawl key (leave blank to use server key)", required=False) or None

    client_id = str(uuid.uuid4())
    token = secrets.token_urlsafe(32)
    created_at = datetime.utcnow().isoformat()

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO clients (id, name, token, active, created_at) VALUES (?, ?, ?, 1, ?)",
        (client_id, name, token, created_at)
    )
    conn.execute(
        """INSERT INTO profiles
           (client_id, brand_name, niche, icp, tone, platforms, content_style, avoid, examples, perplexity_key, firecrawl_key)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (client_id, brand_name, niche, icp, tone,
         json.dumps(platforms), content_style,
         json.dumps(avoid), json.dumps(examples),
         own_perplexity, own_firecrawl)
    )
    conn.commit()
    conn.close()

    print(f"\n✓ Client '{name}' added.\n")
    print("--- Config snippet to send to client ---\n")
    print("Claude Desktop — paste into %APPDATA%\\Claude\\claude_desktop_config.json:")
    print(json.dumps({
        "mcpServers": {
            "ai-impact": {
                "url": RAILWAY_URL,
                "headers": {"Authorization": f"Bearer {token}"}
            }
        }
    }, indent=2))
    print("\nClaude Code — paste into ~/.claude/settings.json under mcpServers:")
    print(json.dumps({
        "ai-impact": {
            "type": "http",
            "url": RAILWAY_URL,
            "headers": {"Authorization": f"Bearer {token}"}
        }
    }, indent=2))
    print("\n(Replace YOUR-APP in the URL with your Railway domain before sending)")


if __name__ == "__main__":
    main()
