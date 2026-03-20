"""
Computes all metrics from raw DB data.
"""

from __future__ import annotations
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

from .db import fetch_messages, fetch_sessions, fetch_tool_counts, fetch_session_messages_summary
from .code_changes import compute_code_changes


# Provider color palette (extend as needed)
PROVIDER_COLORS = [
    "#00d4a0", "#f59e0b", "#6366f1", "#ec4899",
    "#14b8a6", "#f97316", "#8b5cf6", "#06b6d4",
]


def _time_ago(ms: int) -> str:
    now = datetime.now(tz=timezone.utc)
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    delta = now - dt
    if delta.total_seconds() < 3600:
        m = int(delta.total_seconds() / 60)
        return f"{m}m ago"
    if delta.total_seconds() < 86400:
        h = int(delta.total_seconds() / 3600)
        return f"{h}h ago"
    d = delta.days
    return f"{d}d ago"


def _format_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.0f}K"
    return str(n)


def _format_duration(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes}m"
    h = minutes // 60
    m = minutes % 60
    return f"{h}h {m}m" if m else f"{h}h"


def compute_stats(project: str | None, since: str | None,
                  agent_filter: str | None, provider_filter: str | None,
                  model_filter: str | None) -> dict:

    messages = fetch_messages(project, since, agent_filter, provider_filter, model_filter)
    sessions = fetch_sessions(project, since)
    tools = fetch_tool_counts(project, since, provider_filter, model_filter)
    code_changes = compute_code_changes(project, since)

    # ── Summary ─────────────────────────────────────────────────────────────
    total_cost = sum(m["cost"] for m in messages)
    total_tokens = sum(
        m["tokens_input"] + m["tokens_output"] +
        m["tokens_cache_read"] + m["tokens_cache_write"]
        for m in messages
    )
    total_input = sum(m["tokens_input"] for m in messages)
    total_output = sum(m["tokens_output"] for m in messages)
    total_cache_read = sum(m["tokens_cache_read"] for m in messages)
    total_cache_write = sum(m["tokens_cache_write"] for m in messages)

    active_days = len(set(
        datetime.fromtimestamp(m["time_created"] / 1000, tz=timezone.utc).date()
        for m in messages
    ))

    # Compute prev period for trend (same duration, previous window)
    prev_cost, prev_tokens = _compute_prev_period(project, since, agent_filter, provider_filter, model_filter)

    # ── Trend (daily cost + tokens) ──────────────────────────────────────────
    trend = _compute_trend(messages, since)

    # ── Provider breakdown ───────────────────────────────────────────────────
    provider_cost: dict[str, float] = defaultdict(float)
    for m in messages:
        provider_cost[m["provider_id"]] += m["cost"]

    providers = []
    for i, (name, cost) in enumerate(sorted(provider_cost.items(), key=lambda x: -x[1])):
        pct = round(cost / total_cost * 100) if total_cost > 0 else 0
        providers.append({
            "name": name,
            "cost": round(cost, 4),
            "percentage": pct,
            "color": PROVIDER_COLORS[i % len(PROVIDER_COLORS)],
        })

    # ── Model token usage (simple, for bar chart) ────────────────────────────
    model_tokens: dict[str, int] = defaultdict(int)
    for m in messages:
        model_tokens[m["model_id"]] += m["tokens_input"] + m["tokens_output"]

    models = [
        {"name": name, "tokens": tokens}
        for name, tokens in sorted(model_tokens.items(), key=lambda x: -x[1])
    ][:5]

    # ── Token usage by model (detailed, for stacked bar) ─────────────────────
    model_detail: dict[str, dict] = defaultdict(lambda: {
        "input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "cost": 0.0
    })
    for m in messages:
        d = model_detail[m["model_id"]]
        d["input"] += m["tokens_input"]
        d["output"] += m["tokens_output"]
        d["cacheRead"] += m["tokens_cache_read"]
        d["cacheWrite"] += m["tokens_cache_write"]
        d["cost"] += m["cost"]

    token_usage_by_model = [
        {
            "name": name,
            "input": d["input"],
            "output": d["output"],
            "cacheRead": d["cacheRead"],
            "cacheWrite": d["cacheWrite"],
            "cost": round(d["cost"], 4),
        }
        for name, d in sorted(
            model_detail.items(),
            key=lambda x: x[1]["input"] + x[1]["output"] + x[1]["cacheRead"] + x[1]["cacheWrite"],
            reverse=True
        )
    ]

    # ── Agent breakdown ──────────────────────────────────────────────────────
    main_cost = sum(m["cost"] for m in messages if not m.get("parent_id"))
    sub_cost = sum(m["cost"] for m in messages if m.get("parent_id"))
    main_tokens = sum(m["tokens_input"] + m["tokens_output"] for m in messages if not m.get("parent_id"))
    sub_tokens = sum(m["tokens_input"] + m["tokens_output"] for m in messages if m.get("parent_id"))

    agents = {
        "main": {"cost": round(main_cost, 4), "tokens": main_tokens},
        "sub": {"cost": round(sub_cost, 4), "tokens": sub_tokens},
    }

    # ── Top tools ────────────────────────────────────────────────────────────
    top_tools = [
        {"name": name, "count": count}
        for name, count in list(tools.items())[:10]
    ]

    # ── Session list ─────────────────────────────────────────────────────────
    session_ids = [s["id"] for s in sessions]
    msg_summary = fetch_session_messages_summary(session_ids)

    session_list = []
    for s in sessions:
        sid = s["id"]
        summary = msg_summary.get(sid, {})
        cost = summary.get("cost", 0)
        tokens = summary.get("tokens", 0)
        provider = summary.get("provider", "unknown")

        first_msg = summary.get("first_msg") or s["time_created"]
        last_msg = summary.get("last_msg") or s["time_updated"]
        duration_ms = max(0, (last_msg or 0) - (first_msg or 0))
        duration_minutes = int(duration_ms / 60000)

        project_name = Path(s["directory"]).name if s["directory"] else "unknown"

        session_list.append({
            "id": sid,
            "title": s["title"] or "(untitled)",
            "project": project_name,
            "project_path": s["directory"],
            "provider": provider,
            "cost": round(cost, 4),
            "tokens": tokens,
            "tokens_fmt": _format_tokens(tokens),
            "duration_minutes": duration_minutes,
            "duration_fmt": _format_duration(duration_minutes),
            "time_created": s["time_created"],
            "time_ago": _time_ago(s["time_created"]),
        })

    return {
        "summary": {
            "total_cost": round(total_cost, 4),
            "total_cost_prev": round(prev_cost, 4),
            "total_tokens": total_tokens,
            "total_tokens_prev": prev_tokens,
            "sessions": len(sessions),
            "active_days": active_days,
            "tokens_input": total_input,
            "tokens_output": total_output,
            "tokens_cache_read": total_cache_read,
            "tokens_cache_write": total_cache_write,
        },
        "trend": trend,
        "providers": providers,
        "models": models,
        "agents": agents,
        "tools": top_tools,
        "token_usage_by_model": token_usage_by_model,
        "code_changes": code_changes,
        "sessions": session_list,
    }


def _compute_trend(messages: list[dict], since: str | None) -> list[dict]:
    """Group messages by day, return list of {date, cost, tokens}."""
    daily_cost: dict[str, float] = defaultdict(float)
    daily_tokens: dict[str, int] = defaultdict(int)

    for m in messages:
        day = datetime.fromtimestamp(m["time_created"] / 1000, tz=timezone.utc).strftime("%b %-d")
        daily_cost[day] += m["cost"]
        daily_tokens[day] += m["tokens_input"] + m["tokens_output"]

    # Build continuous date range
    days = 14
    if since:
        if since.endswith("d"):
            days = int(since[:-1])
        elif since.endswith("w"):
            days = int(since[:-1]) * 7
        elif since.endswith("h"):
            days = 1

    today = datetime.now(tz=timezone.utc).date()
    trend = []
    for i in range(days - 1, -1, -1):
        d = today - timedelta(days=i)
        label = d.strftime("%b %-d")
        trend.append({
            "date": label,
            "cost": round(daily_cost.get(label, 0), 4),
            "tokens": daily_tokens.get(label, 0),
        })
    return trend


def _compute_prev_period(project, since, agent_filter, provider_filter, model_filter):
    """Compute totals for the previous equivalent time window."""
    from .db import _since_ms
    import re

    # Determine window size in days
    days = 7
    if since:
        if since.endswith("d"):
            days = int(since[:-1])
        elif since.endswith("w"):
            days = int(since[:-1]) * 7
        elif since.endswith("h"):
            days = 1

    prev_since = f"{days * 2}d"
    prev_messages = fetch_messages(project, prev_since, agent_filter, provider_filter, model_filter)

    # Filter to only the PREVIOUS window (not current)
    current_since_ms = _since_ms(since or "7d") or 0
    prev_messages = [m for m in prev_messages if m["time_created"] < current_since_ms]

    prev_cost = sum(m["cost"] for m in prev_messages)
    prev_tokens = sum(m["tokens_input"] + m["tokens_output"] for m in prev_messages)
    return prev_cost, prev_tokens


def compute_cli_stats(project: str | None, since: str | None,
                      agent_filter: str | None, provider_filter: str | None,
                      model_filter: str | None) -> dict:
    """Same as compute_stats but also returns top_model for CLI summary."""
    stats = compute_stats(project, since, agent_filter, provider_filter, model_filter)

    # Top model by cost
    messages = fetch_messages(project, since, agent_filter, provider_filter, model_filter)
    model_cost: dict[str, float] = defaultdict(float)
    for m in messages:
        model_cost[m["model_id"]] += m["cost"]

    top_model = None
    if model_cost:
        best = max(model_cost.items(), key=lambda x: x[1])
        total = stats["summary"]["total_cost"]
        pct = round(best[1] / total * 100) if total > 0 else 0
        top_model = {"name": best[0], "cost": round(best[1], 4), "pct": pct}

    # Duration: total session minutes
    total_minutes = sum(s["duration_minutes"] for s in stats["sessions"])

    stats["top_model"] = top_model
    stats["total_duration_minutes"] = total_minutes
    return stats
