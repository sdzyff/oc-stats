"""
Terminal output formatter for CLI.
"""

from __future__ import annotations


def _bar(ratio: float, width: int = 16) -> str:
    filled = round(ratio * width)
    return "█" * filled + "░" * (width - filled)


def _fmt_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.0f}K"
    return str(n)


def _fmt_duration(minutes: int) -> str:
    if minutes < 60:
        return f"{minutes}m"
    h = minutes // 60
    m = minutes % 60
    return f"{h}h {m}m" if m else f"{h}h"


def _trend_arrow(current: float, prev: float) -> str:
    if prev == 0:
        return ""
    pct = (current - prev) / prev * 100
    arrow = "↑" if pct > 0 else "↓"
    return f" {arrow}{abs(pct):.0f}%"


def print_summary(stats: dict) -> None:
    s = stats["summary"]
    top_model = stats.get("top_model")
    top_tool = stats["tools"][0] if stats["tools"] else None
    duration = _fmt_duration(stats.get("total_duration_minutes", 0))
    cost_trend = _trend_arrow(s["total_cost"], s["total_cost_prev"])
    token_trend = _trend_arrow(s["total_tokens"], s["total_tokens_prev"])

    width = 52
    border = "─" * width

    print(f"┌─ oc-stats {border[11:]}┐")
    print(f"  Sessions: {s['sessions']:<6}  Duration: {duration:<10}  Active: {s['active_days']}d")
    print(f"  Cost:  ${s['total_cost']:.2f}{cost_trend:<8}  Tokens: {_fmt_tokens(s['total_tokens'])}{token_trend}")
    if top_model:
        print(f"  Top Model:  {top_model['name']} (${top_model['cost']:.2f} / {top_model['pct']}%)")
    if top_tool:
        print(f"  Top Tool:   {top_tool['name']} ({top_tool['count']}x)")
    print(f"└{'─' * (width + 1)}┘")


def print_detail(stats: dict) -> None:
    s = stats["summary"]
    providers = stats["providers"]
    models = stats["models"]
    agents = stats["agents"]
    tools = stats["tools"]

    print()

    # Cost by provider
    print("── Cost by Provider " + "─" * 34)
    max_cost = max((p["cost"] for p in providers), default=1) or 1
    for p in providers:
        bar = _bar(p["cost"] / max_cost)
        print(f"  {p['name']:<22} ${p['cost']:.2f}   {bar}  {p['percentage']}%")

    # Token usage
    print()
    print("── Token Usage " + "─" * 39)
    print(f"  Input     {_fmt_tokens(s['tokens_input']):<10}  Cache Read  {_fmt_tokens(s['tokens_cache_read'])}")
    print(f"  Output    {_fmt_tokens(s['tokens_output']):<10}  Cache Write {_fmt_tokens(s['tokens_cache_write'])}")

    # Top models
    if models:
        print()
        print("── Top Models by Token " + "─" * 31)
        max_tok = max(m["tokens"] for m in models) or 1
        for m in models:
            bar = _bar(m["tokens"] / max_tok)
            print(f"  {m['name']:<22} {_fmt_tokens(m['tokens']):<8}  {bar}")

    # Agent breakdown
    print()
    print("── Agent Breakdown " + "─" * 35)
    main = agents["main"]
    sub = agents["sub"]
    total_agent_cost = main["cost"] + sub["cost"] or 1
    print(f"  Main Agent    ${main['cost']:.2f}   {_fmt_tokens(main['tokens'])} tokens  "
          f"({round(main['cost']/total_agent_cost*100)}%)")
    print(f"  Sub Agents    ${sub['cost']:.2f}   {_fmt_tokens(sub['tokens'])} tokens  "
          f"({round(sub['cost']/total_agent_cost*100)}%)")

    # Top tools
    if tools:
        print()
        print("── Top Tools " + "─" * 41)
        row = ""
        for i, t in enumerate(tools):
            entry = f"  {t['name']}  {t['count']}"
            if i % 3 == 2:
                print(row + entry)
                row = ""
            else:
                row += entry
        if row:
            print(row)

    print()
