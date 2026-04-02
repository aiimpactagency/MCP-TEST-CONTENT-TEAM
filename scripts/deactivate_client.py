"""
Deactivate a client (revokes their access immediately).
Run: python scripts/deactivate_client.py "Client Name"
To reactivate: python scripts/deactivate_client.py "Client Name" --reactivate
"""
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "clients.db"

if len(sys.argv) < 2:
    print("Usage: python deactivate_client.py \"Client Name\" [--reactivate]")
    sys.exit(1)

name = sys.argv[1]
reactivate = "--reactivate" in sys.argv
new_status = 1 if reactivate else 0
action = "reactivated" if reactivate else "deactivated"

conn = sqlite3.connect(DB_PATH)
result = conn.execute("UPDATE clients SET active = ? WHERE name = ?", (new_status, name))
conn.commit()
conn.close()

if result.rowcount:
    print(f"✓ Client '{name}' {action}.")
else:
    print(f"Client '{name}' not found. Run list_clients.py to see exact names.")
