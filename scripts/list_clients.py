"""List all clients and their status. Run: python scripts/list_clients.py"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "clients.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
rows = conn.execute(
    """SELECT c.name, p.brand_name, c.active, c.created_at,
              u.perplexity_calls, u.scrape_calls
       FROM clients c
       JOIN profiles p ON c.id = p.client_id
       LEFT JOIN usage u ON c.id = u.client_id AND u.date = date('now')
       ORDER BY c.created_at DESC"""
).fetchall()
conn.close()

if not rows:
    print("No clients found.")
else:
    print(f"\n{'Name':<28} {'Brand':<22} {'Active':<8} {'Research today':<16} {'Scrapes today':<14} {'Created'}")
    print("-" * 100)
    for r in rows:
        status = "✓ active" if r["active"] else "✗ inactive"
        research = r["perplexity_calls"] or 0
        scrapes = r["scrape_calls"] or 0
        print(f"{r['name']:<28} {r['brand_name']:<22} {status:<8} {research:<16} {scrapes:<14} {r['created_at'][:10]}")
    print()
