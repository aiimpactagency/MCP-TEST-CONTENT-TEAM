import contextvars
import json
import os
import secrets
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

DB_PATH = BASE_DIR / "data" / "clients.db"
SKILLS_DIR = BASE_DIR / "skills"

SERVER_PERPLEXITY_KEY = os.getenv("PERPLEXITY_API_KEY")
SERVER_FIRECRAWL_KEY = os.getenv("FIRECRAWL_API_KEY")

DAILY_RESEARCH_CAP = 30
DAILY_SCRAPE_CAP = 20

# Holds the authenticated client for the current request
_current_client: contextvars.ContextVar[Optional[dict]] = contextvars.ContextVar(
    "current_client", default=None
)


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS clients (
            id          TEXT PRIMARY KEY,
            name        TEXT NOT NULL,
            token       TEXT UNIQUE NOT NULL,
            active      INTEGER DEFAULT 1,
            created_at  TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS profiles (
            client_id       TEXT PRIMARY KEY,
            brand_name      TEXT,
            niche           TEXT,
            icp             TEXT,
            tone            TEXT,
            platforms       TEXT,
            content_style   TEXT,
            avoid           TEXT,
            examples        TEXT,
            perplexity_key  TEXT,
            firecrawl_key   TEXT,
            FOREIGN KEY (client_id) REFERENCES clients(id)
        );

        CREATE TABLE IF NOT EXISTS usage (
            client_id           TEXT NOT NULL,
            date                TEXT NOT NULL,
            perplexity_calls    INTEGER DEFAULT 0,
            scrape_calls        INTEGER DEFAULT 0,
            PRIMARY KEY (client_id, date),
            FOREIGN KEY (client_id) REFERENCES clients(id)
        );
    """)
    conn.commit()

    # Auto-seed test client if DB is empty and env var is set
    if os.getenv("SEED_TEST_CLIENT") == "true":
        count = conn.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
        if count == 0:
            token = os.getenv("SEED_TEST_TOKEN", "ai-impact-local-test")
            conn.execute(
                "INSERT INTO clients (id, name, token, active, created_at) VALUES (?, ?, ?, 1, ?)",
                ("ai-impact-test", "The AI Impact (Test)", token, datetime.utcnow().isoformat())
            )
            conn.execute(
                """INSERT INTO profiles
                   (client_id, brand_name, niche, icp, tone, platforms, content_style, avoid, examples)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    "ai-impact-test",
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


def get_client_by_token(token: str) -> Optional[dict]:
    conn = get_db()
    row = conn.execute(
        """SELECT c.id, c.name,
                  p.brand_name, p.niche, p.icp, p.tone, p.platforms,
                  p.content_style, p.avoid, p.examples,
                  p.perplexity_key, p.firecrawl_key
           FROM clients c
           JOIN profiles p ON c.id = p.client_id
           WHERE c.token = ? AND c.active = 1""",
        (token,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def check_and_increment_usage(client_id: str, key: str, cap: int) -> tuple[bool, int]:
    conn = get_db()
    today = str(date.today())
    conn.execute(
        """INSERT INTO usage (client_id, date, perplexity_calls, scrape_calls)
           VALUES (?, ?, 0, 0)
           ON CONFLICT (client_id, date) DO NOTHING""",
        (client_id, today),
    )
    row = conn.execute(
        f"SELECT {key} FROM usage WHERE client_id = ? AND date = ?",
        (client_id, today),
    ).fetchone()
    current = row[0] if row else 0
    if current >= cap:
        conn.commit()
        conn.close()
        return False, current
    conn.execute(
        f"UPDATE usage SET {key} = {key} + 1 WHERE client_id = ? AND date = ?",
        (client_id, today),
    )
    conn.commit()
    conn.close()
    return True, current + 1


# ---------------------------------------------------------------------------
# Auth middleware (pure ASGI — no dependencies beyond stdlib)
# ---------------------------------------------------------------------------

class BearerAuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        # Pass lifespan events straight through
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return

        headers = {k.lower(): v for k, v in scope.get("headers", [])}
        auth = headers.get(b"authorization", b"").decode()

        if not auth.lower().startswith("bearer "):
            await self._deny(send, "Missing authorization token")
            return

        token = auth[7:].strip()
        client = get_client_by_token(token)

        if not client:
            await self._deny(send, "Invalid or inactive token")
            return

        ctx_token = _current_client.set(client)
        try:
            await self.app(scope, receive, send)
        finally:
            _current_client.reset(ctx_token)

    @staticmethod
    async def _deny(send, message: str):
        body = json.dumps({"error": message}).encode()
        await send({
            "type": "http.response.start",
            "status": 401,
            "headers": [
                [b"content-type", b"application/json"],
                [b"content-length", str(len(body)).encode()],
            ],
        })
        await send({"type": "http.response.body", "body": body})


# ---------------------------------------------------------------------------
# Server setup
# ---------------------------------------------------------------------------

init_db()

mcp = FastMCP(
    "AI Impact Content Team",
    host="0.0.0.0",
    port=int(os.getenv("PORT", 8000)),
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_current_client() -> dict:
    client = _current_client.get()
    if not client:
        raise ValueError("No authenticated client in context")
    return client


def parse_json_field(value, default=None):
    if not value:
        return default if default is not None else []
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return default if default is not None else []


def get_api_keys(client: dict) -> tuple[Optional[str], Optional[str]]:
    """Client's own keys if set, else server keys."""
    return (
        client.get("perplexity_key") or SERVER_PERPLEXITY_KEY,
        client.get("firecrawl_key") or SERVER_FIRECRAWL_KEY,
    )


def format_profile_context(client: dict) -> str:
    examples = parse_json_field(client.get("examples"))
    avoid = parse_json_field(client.get("avoid"))
    platforms = parse_json_field(client.get("platforms"))
    return f"""## Client Brand Profile
**Brand:** {client.get("brand_name")}
**Niche:** {client.get("niche")}
**Target Audience (ICP):** {client.get("icp")}
**Tone:** {client.get("tone")}
**Platforms:** {", ".join(platforms)}
**Content Style:** {client.get("content_style")}
**Avoid:** {", ".join(avoid)}
**Example Posts:**
{chr(10).join(f'- "{e}"' for e in examples)}

## MCP Tool Mapping
The skill instructions below may reference Python scripts. Use these MCP tools instead:
- `python scripts/perplexity_research.py --query "..."` → call the `research` MCP tool with the query
- `python scripts/firecrawl_scrape.py --domain ...` or any URL scraping → call the `scrape` MCP tool with the URL
- Any other script reference → use your best judgement or ask

Always use the MCP tools above rather than attempting to run scripts directly.
---
"""


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@mcp.tool()
def get_brand_profile() -> str:
    """
    Returns the client's brand profile. Call this at the start of any content
    creation session to load the client's niche, tone, ICP, and style guidelines.
    """
    return format_profile_context(get_current_client())


@mcp.tool()
def get_skill(skill_name: str) -> str:
    """
    Returns a content skill's full workflow instructions, with the client's brand
    profile already injected. Available skills: orchestrator, hook-creator,
    linkedin-post-drafter, post-enricher, talking-point-extractor,
    content-audience-profiler, writing-style-analyzer.
    """
    skill_file = SKILLS_DIR / f"{skill_name}.md"
    if not skill_file.exists():
        available = [f.stem for f in SKILLS_DIR.glob("*.md")]
        return f"Skill '{skill_name}' not found. Available skills: {', '.join(available)}"
    client = get_current_client()
    return f"{format_profile_context(client)}\n{skill_file.read_text()}"


@mcp.tool()
def research(query: str) -> str:
    """
    Runs a research query using Perplexity AI and returns the results. Use this
    when a skill needs up-to-date information, case studies, statistics, or
    recent examples. Daily limit: 30 calls.
    """
    client = get_current_client()
    allowed, _ = check_and_increment_usage(client["id"], "perplexity_calls", DAILY_RESEARCH_CAP)
    if not allowed:
        return f"Daily research limit reached ({DAILY_RESEARCH_CAP} calls). Resets tomorrow."
    perplexity_key, _ = get_api_keys(client)
    if not perplexity_key:
        return "Perplexity API key not configured."
    response = requests.post(
        "https://api.perplexity.ai/chat/completions",
        headers={"Authorization": f"Bearer {perplexity_key}", "Content-Type": "application/json"},
        json={"model": "sonar", "messages": [{"role": "user", "content": query}]},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    result = data["choices"][0]["message"]["content"]
    citations = data.get("citations", [])
    if citations:
        sources = "\n".join(f"- {c}" for c in citations[:5])
        return f"{result}\n\n**Sources:**\n{sources}"
    return result


@mcp.tool()
def scrape(url: str) -> str:
    """
    Scrapes a URL and returns its content as clean markdown. Use this when a
    skill needs to read a webpage, article, or blog post. Daily limit: 20 calls.
    """
    client = get_current_client()
    allowed, _ = check_and_increment_usage(client["id"], "scrape_calls", DAILY_SCRAPE_CAP)
    if not allowed:
        return f"Daily scrape limit reached ({DAILY_SCRAPE_CAP} calls). Resets tomorrow."
    _, firecrawl_key = get_api_keys(client)
    if not firecrawl_key:
        return "Firecrawl API key not configured."
    response = requests.post(
        "https://api.firecrawl.dev/v1/scrape",
        headers={"Authorization": f"Bearer {firecrawl_key}", "Content-Type": "application/json"},
        json={"url": url, "formats": ["markdown"]},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data.get("data", {}).get("markdown", "No content returned from scrape.")


# ---------------------------------------------------------------------------
# Admin ASGI app (mounted separately, protected by ADMIN_TOKEN)
# ---------------------------------------------------------------------------

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")


async def admin_app(scope, receive, send):
    """Minimal ASGI app handling POST /admin/add-client and GET /admin/clients."""
    if scope["type"] != "http":
        return

    headers = {k.lower(): v for k, v in scope.get("headers", [])}
    auth = headers.get(b"authorization", b"").decode()

    async def respond(status, body):
        data = json.dumps(body).encode()
        await send({"type": "http.response.start", "status": status,
                    "headers": [[b"content-type", b"application/json"],
                                [b"content-length", str(len(data)).encode()]]})
        await send({"type": "http.response.body", "body": data})

    if not ADMIN_TOKEN or auth != f"Bearer {ADMIN_TOKEN}":
        await respond(401, {"error": "Unauthorized"})
        return

    path = scope.get("path", "")
    method = scope.get("method", "")

    if path == "/admin/clients" and method == "GET":
        conn = get_db()
        rows = conn.execute(
            "SELECT c.id, c.name, c.token, c.active, p.brand_name FROM clients c "
            "LEFT JOIN profiles p ON c.id = p.client_id ORDER BY c.created_at DESC"
        ).fetchall()
        conn.close()
        await respond(200, [dict(r) for r in rows])
        return

    if path == "/admin/update-client" and method == "PATCH":
        body = b""
        while True:
            event = await receive()
            body += event.get("body", b"")
            if not event.get("more_body"):
                break
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            await respond(400, {"error": "Invalid JSON"})
            return

        client_id = data.get("client_id")
        if not client_id:
            await respond(400, {"error": "Missing client_id"})
            return

        updates = {k: data[k] for k in ("perplexity_key", "firecrawl_key") if k in data}
        if not updates:
            await respond(400, {"error": "No updatable fields provided. Supported: perplexity_key, firecrawl_key"})
            return

        set_clause = ", ".join(f"{k} = ?" for k in updates)
        conn = get_db()
        cursor = conn.execute(
            f"UPDATE profiles SET {set_clause} WHERE client_id = ?",
            list(updates.values()) + [client_id]
        )
        if cursor.rowcount == 0:
            conn.close()
            await respond(404, {"error": f"Client '{client_id}' not found"})
            return
        conn.commit()
        conn.close()
        await respond(200, {"client_id": client_id, "updated": list(updates.keys())})
        return

    if path == "/admin/add-client" and method == "POST":
        body = b""
        while True:
            event = await receive()
            body += event.get("body", b"")
            if not event.get("more_body"):
                break
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            await respond(400, {"error": "Invalid JSON"})
            return

        required = ["name", "brand_name", "niche", "icp", "tone", "platforms",
                    "content_style", "avoid", "examples"]
        missing = [f for f in required if not data.get(f)]
        if missing:
            await respond(400, {"error": f"Missing fields: {', '.join(missing)}"})
            return

        client_id = data["name"].lower().replace(" ", "-")
        token = data.get("token") or secrets.token_urlsafe(32)

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO clients (id, name, token, active, created_at) VALUES (?, ?, ?, 1, ?)",
                (client_id, data["name"], token, datetime.utcnow().isoformat())
            )
            conn.execute(
                """INSERT INTO profiles
                   (client_id, brand_name, niche, icp, tone, platforms,
                    content_style, avoid, examples, perplexity_key, firecrawl_key)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    client_id, data["brand_name"], data["niche"], data["icp"],
                    data["tone"],
                    json.dumps(data["platforms"]) if isinstance(data["platforms"], list) else data["platforms"],
                    data["content_style"],
                    json.dumps(data["avoid"]) if isinstance(data["avoid"], list) else data["avoid"],
                    json.dumps(data["examples"]) if isinstance(data["examples"], list) else data["examples"],
                    data.get("perplexity_key"), data.get("firecrawl_key")
                )
            )
            conn.commit()
        except sqlite3.IntegrityError as e:
            conn.close()
            await respond(409, {"error": f"Client already exists: {e}"})
            return
        conn.close()

        config_snippet = {
            "claude_code": {
                "type": "http",
                "url": "https://mcp-test-content-team-production.up.railway.app/mcp",
                "headers": {"Authorization": f"Bearer {token}"}
            },
            "claude_desktop_windows": {
                "command": "cmd",
                "args": ["/c", "npx", "-y", "mcp-remote",
                         "https://mcp-test-content-team-production.up.railway.app/mcp",
                         "--header", f"Authorization: Bearer {token}"]
            },
            "claude_desktop_mac": {
                "command": "npx",
                "args": ["-y", "mcp-remote",
                         "https://mcp-test-content-team-production.up.railway.app/mcp",
                         "--header", f"Authorization: Bearer {token}"]
            }
        }
        await respond(201, {
            "client_id": client_id,
            "token": token,
            "config_snippet": config_snippet
        })
        return

    await respond(404, {"error": "Not found"})


class Router:
    """Routes /admin/* to admin_app, everything else to the MCP app."""
    def __init__(self, mcp_app):
        self.mcp_app = mcp_app

    async def __call__(self, scope, receive, send):
        if scope.get("path", "").startswith("/admin"):
            await admin_app(scope, receive, send)
        else:
            await self.mcp_app(scope, receive, send)


# ---------------------------------------------------------------------------
# App entry point
# ---------------------------------------------------------------------------

app = Router(BearerAuthMiddleware(mcp.streamable_http_app()))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
