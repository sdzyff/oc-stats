"""
Reads OpenCode session data from ~/.local/share/opencode/opencode.db
"""

import sqlite3
import json
import os
from pathlib import Path
from datetime import datetime, timezone


def get_db_path() -> Path:
    return Path.home() / ".local" / "share" / "opencode" / "opencode.db"


def _connect() -> sqlite3.Connection:
    db_path = get_db_path()
    if not db_path.exists():
        raise FileNotFoundError(
            f"OpenCode database not found at {db_path}. "
            "Make sure OpenCode is installed and has been used at least once."
        )
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _parse_time(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)


def _since_ms(since: str | None) -> int | None:
    """Convert since string (e.g. '3d', '2w', '1h', 'today', '2026-03-01') to epoch ms."""
    if not since or since == "custom":
        return None
    from datetime import timedelta
    now = datetime.now(tz=timezone.utc)
    if since == "today":
        # Start of today (UTC)
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        return int(start.timestamp() * 1000)
    if since.endswith("d"):
        delta = timedelta(days=int(since[:-1]))
    elif since.endswith("w"):
        delta = timedelta(weeks=int(since[:-1]))
    elif since.endswith("h"):
        delta = timedelta(hours=int(since[:-1]))
    else:
        # Treat as date string
        try:
            dt = datetime.fromisoformat(since).replace(tzinfo=timezone.utc)
            return int(dt.timestamp() * 1000)
        except ValueError:
            return None
    return int((now - delta).timestamp() * 1000)


def list_projects() -> list[str]:
    """Return all unique project directories."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT DISTINCT directory FROM session ORDER BY directory"
        ).fetchall()
    return [r["directory"] for r in rows]


def fetch_messages(project: str | None, since: str | None, agent_filter: str | None,
                   provider_filter: str | None, model_filter: str | None) -> list[dict]:
    """
    Return all assistant messages matching filters.
    Each row: sessionID, role, modelID, providerID, agent, cost, tokens JSON, time_created, time_completed
    """
    since_ms = _since_ms(since)

    conditions = ["m.data->>'role' = 'assistant'"]
    params: list = []

    if project and project != "all":
        conditions.append("s.directory = ?")
        params.append(project)

    if since_ms:
        conditions.append("m.time_created >= ?")
        params.append(since_ms)

    if provider_filter:
        conditions.append("json_extract(m.data, '$.providerID') = ?")
        params.append(provider_filter)

    if model_filter:
        conditions.append("json_extract(m.data, '$.modelID') = ?")
        params.append(model_filter)

    where = " AND ".join(conditions)

    with _connect() as conn:
        rows = conn.execute(f"""
            SELECT
                m.id,
                m.session_id,
                m.time_created,
                m.time_updated,
                m.data
            FROM message m
            JOIN session s ON m.session_id = s.id
            WHERE {where}
            ORDER BY m.time_created ASC
        """, params).fetchall()

    results = []
    for row in rows:
        data = json.loads(row["data"])
        agent = data.get("agent", "")

        # Apply agent filter
        if agent_filter == "main" and data.get("parentID"):
            # sub-agents have a parentID on the message
            continue
        if agent_filter == "sub" and not data.get("parentID"):
            continue

        tokens = data.get("tokens", {})
        results.append({
            "id": row["id"],
            "session_id": row["session_id"],
            "time_created": row["time_created"],
            "time_completed": data.get("time", {}).get("completed"),
            "model_id": data.get("modelID", "unknown"),
            "provider_id": data.get("providerID", "unknown"),
            "agent": agent,
            "parent_id": data.get("parentID"),
            "cost": data.get("cost", 0) or 0,
            "tokens_input": tokens.get("input", 0) or 0,
            "tokens_output": tokens.get("output", 0) or 0,
            "tokens_cache_read": tokens.get("cache", {}).get("read", 0) or 0,
            "tokens_cache_write": tokens.get("cache", {}).get("write", 0) or 0,
        })
    return results


def fetch_sessions(project: str | None, since: str | None) -> list[dict]:
    """Return session metadata."""
    since_ms = _since_ms(since)
    conditions = []
    params: list = []

    if project and project != "all":
        conditions.append("directory = ?")
        params.append(project)

    if since_ms:
        conditions.append("time_created >= ?")
        params.append(since_ms)

    # Exclude sub-sessions (those with a parent_id)
    conditions.append("parent_id IS NULL")

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    with _connect() as conn:
        rows = conn.execute(f"""
            SELECT id, directory, title, time_created, time_updated,
                   summary_additions, summary_deletions, summary_files
            FROM session
            {where}
            ORDER BY time_created DESC
        """, params).fetchall()

    return [dict(r) for r in rows]


def fetch_tool_counts(project: str | None, since: str | None,
                      provider_filter: str | None, model_filter: str | None) -> dict[str, int]:
    """Return tool name -> call count."""
    since_ms = _since_ms(since)

    msg_conditions = ["json_extract(m.data, '$.role') = 'assistant'"]
    params: list = []

    if project and project != "all":
        msg_conditions.append("s.directory = ?")
        params.append(project)
    if since_ms:
        msg_conditions.append("m.time_created >= ?")
        params.append(since_ms)
    if provider_filter:
        msg_conditions.append("json_extract(m.data, '$.providerID') = ?")
        params.append(provider_filter)
    if model_filter:
        msg_conditions.append("json_extract(m.data, '$.modelID') = ?")
        params.append(model_filter)

    where = " AND ".join(msg_conditions)

    with _connect() as conn:
        rows = conn.execute(f"""
            SELECT json_extract(p.data, '$.tool') as tool_name, COUNT(*) as cnt
            FROM part p
            JOIN message m ON p.message_id = m.id
            JOIN session s ON m.session_id = s.id
            WHERE json_extract(p.data, '$.type') = 'tool'
              AND {where}
            GROUP BY tool_name
            ORDER BY cnt DESC
        """, params).fetchall()

    return {r["tool_name"]: r["cnt"] for r in rows if r["tool_name"]}


def fetch_session_messages_summary(session_ids: list[str]) -> dict[str, dict]:
    """For a list of session IDs, return aggregated cost/tokens/provider per session."""
    if not session_ids:
        return {}

    placeholders = ",".join("?" * len(session_ids))
    with _connect() as conn:
        rows = conn.execute(f"""
            SELECT
                session_id,
                SUM(json_extract(data, '$.cost')) as total_cost,
                SUM(json_extract(data, '$.tokens.input') +
                    json_extract(data, '$.tokens.output')) as total_tokens,
                MIN(time_created) as first_msg,
                MAX(time_updated) as last_msg
            FROM message
            WHERE session_id IN ({placeholders})
              AND json_extract(data, '$.role') = 'assistant'
            GROUP BY session_id
        """, session_ids).fetchall()

    result = {}
    for r in rows:
        result[r["session_id"]] = {
            "cost": r["total_cost"] or 0,
            "tokens": r["total_tokens"] or 0,
            "first_msg": r["first_msg"],
            "last_msg": r["last_msg"],
        }

    # Get primary provider per session
    provider_rows = conn.execute(f"""
        SELECT session_id,
               json_extract(data, '$.providerID') as provider,
               COUNT(*) as cnt
        FROM message
        WHERE session_id IN ({placeholders})
          AND json_extract(data, '$.role') = 'assistant'
        GROUP BY session_id, provider
        ORDER BY cnt DESC
    """, session_ids).fetchall()

    seen = set()
    for r in provider_rows:
        sid = r["session_id"]
        if sid not in seen and sid in result:
            result[sid]["provider"] = r["provider"] or "unknown"
            seen.add(sid)

    return result
