"""
macOS status bar app — custom floating panel via PyObjC + WKWebView.
No Dock icon. Click status bar item to toggle panel.
"""

import sys
import json
import threading
import time

try:
    import objc
    from Foundation import (
        NSObject, NSTimer, NSRunLoop, NSDefaultRunLoopMode,
        NSURL, NSURLRequest,
    )
    from AppKit import (
        NSApplication, NSApp, NSApplicationActivationPolicyAccessory,
        NSStatusBar, NSVariableStatusItemLength,
        NSPanel, NSWindowStyleMaskBorderless, NSBackingStoreBuffered,
        NSFloatingWindowLevel, NSScreen, NSColor, NSPoint,
        NSWindowCollectionBehaviorCanJoinAllSpaces,
        NSWindowCollectionBehaviorStationary,
        NSWindowCollectionBehaviorIgnoresCycle,
    )
    from WebKit import WKWebView, WKWebViewConfiguration
except ImportError as e:
    print(f"Missing dependency: {e}\nRun: pip install pyobjc-framework-WebKit", file=sys.stderr)
    sys.exit(1)

from oc_stats.analyzer import compute_stats
from oc_stats.db import get_db_path
from oc_stats_web.server import OcStatsHandler, _find_free_port
from http.server import HTTPServer


# ── Web server ──────────────────────────────────────────────────────────────

_web_port: int = 0


def _start_web_server():
    global _web_port
    _web_port = _find_free_port()
    server = HTTPServer(("127.0.0.1", _web_port), OcStatsHandler)
    server.serve_forever()


# ── Stats ───────────────────────────────────────────────────────────────────

def _fmt_tokens(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def _get_stats() -> dict:
    try:
        today = compute_stats(None, "today", None, None, None)["summary"]
        week = compute_stats(None, "7d", None, None, None)["summary"]
        return {
            "today_cost": today["total_cost"],
            "today_tokens": _fmt_tokens(today["total_tokens"]),
            "today_sessions": today["sessions"],
            "week_cost": week["total_cost"],
            "week_tokens": _fmt_tokens(week["total_tokens"]),
        }
    except Exception:
        return {
            "today_cost": 0.0,
            "today_tokens": "0",
            "today_sessions": 0,
            "week_cost": 0.0,
            "week_tokens": "0",
        }


# ── HTML panel ──────────────────────────────────────────────────────────────

PANEL_W = 280
PANEL_H = 310


def _system_lang() -> str:
    """Return 'zh' if macOS system language is Chinese, else 'en'."""
    try:
        from Foundation import NSLocale
        langs = NSLocale.preferredLanguages()
        if langs and str(langs[0]).lower().startswith("zh"):
            return "zh"
    except Exception:
        pass
    return "en"


_TRAY_STRINGS = {
    "en": {
        "today": "Today",
        "cost": "Cost",
        "tokens": "Tokens",
        "sessions": "Sessions",
        "week": "This Week",
        "openDash": "Open Dashboard",
        "quit": "Quit",
    },
    "zh": {
        "today": "今日",
        "cost": "费用",
        "tokens": "Token",
        "sessions": "会话数",
        "week": "本周",
        "openDash": "打开 Dashboard",
        "quit": "退出",
    },
}


def _build_html(stats: dict, web_port: int) -> str:
    lang = _system_lang()
    s = _TRAY_STRINGS[lang]
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{
    width: {PANEL_W}px;
    height: {PANEL_H}px;
    background: transparent;
    font-family: -apple-system, "SF Pro Display", "Helvetica Neue", sans-serif;
    -webkit-font-smoothing: antialiased;
    user-select: none;
    overflow: hidden;
  }}
  .card {{
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 12px;
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 16px 10px;
    border-bottom: 1px solid #2a2a2a;
  }}
  .logo {{
    font-size: 15px;
    font-weight: 700;
    color: #00d4a0;
    letter-spacing: 0.3px;
  }}
  .refresh-btn {{
    background: none;
    border: none;
    cursor: pointer;
    color: #555;
    font-size: 13px;
    padding: 2px 4px;
    border-radius: 4px;
    transition: color 0.15s;
  }}
  .refresh-btn:hover {{ color: #00d4a0; }}
  .section {{
    padding: 12px 16px;
    border-bottom: 1px solid #222;
  }}
  .section:last-of-type {{ border-bottom: none; }}
  .section-label {{
    font-size: 10px;
    font-weight: 600;
    color: #444;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 8px;
  }}
  .row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 5px;
  }}
  .row:last-child {{ margin-bottom: 0; }}
  .row-label {{
    font-size: 12px;
    color: #888;
  }}
  .row-value {{
    font-size: 13px;
    font-weight: 600;
    font-family: "SF Mono", "Menlo", monospace;
    color: #e0e0e0;
  }}
  .row-value.accent {{ color: #00d4a0; }}
  .footer {{
    padding: 10px 16px;
    display: flex;
    gap: 8px;
    border-top: 1px solid #222;
  }}
  .btn {{
    flex: 1;
    padding: 7px 0;
    border: none;
    border-radius: 7px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: opacity 0.15s;
  }}
  .btn:hover {{ opacity: 0.85; }}
  .btn-primary {{
    background: #00d4a0;
    color: #0f0f0f;
  }}
  .btn-secondary {{
    background: #2a2a2a;
    color: #888;
  }}
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <span class="logo">oc-stats</span>
    <button class="refresh-btn" onclick="refresh()">↻</button>
  </div>

  <div class="section">
    <div class="section-label">{s['today']}</div>
    <div class="row">
      <span class="row-label">{s['cost']}</span>
      <span class="row-value accent">${stats['today_cost']:.2f}</span>
    </div>
    <div class="row">
      <span class="row-label">{s['tokens']}</span>
      <span class="row-value">{stats['today_tokens']}</span>
    </div>
    <div class="row">
      <span class="row-label">{s['sessions']}</span>
      <span class="row-value">{stats['today_sessions']}</span>
    </div>
  </div>

  <div class="section">
    <div class="section-label">{s['week']}</div>
    <div class="row">
      <span class="row-label">{s['cost']}</span>
      <span class="row-value accent">${stats['week_cost']:.2f}</span>
    </div>
    <div class="row">
      <span class="row-label">{s['tokens']}</span>
      <span class="row-value">{stats['week_tokens']}</span>
    </div>
  </div>

  <div class="footer">
    <button class="btn btn-primary" onclick="openDash()">{s['openDash']}</button>
    <button class="btn btn-secondary" onclick="window.webkit.messageHandlers.quit.postMessage('')">{s['quit']}</button>
  </div>
</div>

<script>
  function openDash() {{
    window.webkit.messageHandlers.openDash.postMessage('');
  }}
  function refresh() {{
    window.webkit.messageHandlers.refresh.postMessage('');
  }}
</script>
</body>
</html>"""


# ── Panel window ─────────────────────────────────────────────────────────────

class MessageHandler(NSObject):
    """Handles JS → Python messages."""

    def initWithApp_(self, app):
        self = objc.super(MessageHandler, self).init()
        self._app = app
        return self

    def userContentController_didReceiveScriptMessage_(self, controller, message):
        name = message.name()
        if name == "openDash":
            import webbrowser
            webbrowser.open(f"http://127.0.0.1:{_web_port}/")
        elif name == "refresh":
            self._app.refreshPanel()
        elif name == "quit":
            NSApp.terminate_(None)


class PanelWindowDelegate(NSObject):
    def windowDidResignKey_(self, notification):
        notification.object().orderOut_(None)


class OcStatsApp(NSObject):

    def init(self):
        self = objc.super(OcStatsApp, self).init()
        if self is None:
            return None
        self._panel = None
        self._webview = None
        self._panel_visible = False
        return self

    def setup(self):
        # Status bar item
        self._status_bar = NSStatusBar.systemStatusBar()
        self._status_item = self._status_bar.statusItemWithLength_(NSVariableStatusItemLength)
        btn = self._status_item.button()
        btn.setTitle_("$-.--")
        btn.setAction_("togglePanel:")
        btn.setTarget_(self)

        # Refresh stats in background
        threading.Thread(target=self._initial_refresh, daemon=True).start()

    def _initial_refresh(self):
        stats = _get_stats()
        cost_label = f"${stats['today_cost']:.2f}"
        # Update on main thread
        self._status_item.button().setTitle_(cost_label)
        self._stats = stats

    def togglePanel_(self, sender):
        if self._panel and self._panel.isVisible():
            self._panel.orderOut_(None)
        else:
            self._showPanel()

    def _showPanel(self):
        stats = _get_stats()
        self._stats = stats
        cost_label = f"${stats['today_cost']:.2f}"
        self._status_item.button().setTitle_(cost_label)

        html = _build_html(stats, _web_port)

        if self._panel is None:
            self._createPanel()

        self._webview.loadHTMLString_baseURL_(html, None)

        # Position: below status bar button
        btn_window = self._status_item.button().window()
        screen = NSScreen.mainScreen().frame()
        sx, sy = screen.origin.x, screen.origin.y
        sw, sh = screen.size.width, screen.size.height
        if btn_window:
            btn_frame = btn_window.frame()
            panel_x = btn_frame.origin.x - PANEL_W / 2 + btn_frame.size.width / 2
            panel_y = sy + sh - btn_frame.size.height - PANEL_H - 6
            panel_x = max(sx + 8, min(panel_x, sx + sw - PANEL_W - 8))
        else:
            panel_x = sx + sw - PANEL_W - 8
            panel_y = sy + sh - PANEL_H - 30
        self._panel.setFrameOrigin_(NSPoint(panel_x, panel_y))

        NSApp.activateIgnoringOtherApps_(True)
        self._panel.makeKeyAndOrderFront_(None)

    def _createPanel(self):
        from Foundation import NSMakeRect
        frame = NSMakeRect(0, 0, PANEL_W, PANEL_H)

        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            frame,
            NSWindowStyleMaskBorderless,
            NSBackingStoreBuffered,
            False,
        )
        panel.setLevel_(NSFloatingWindowLevel)
        panel.setBackgroundColor_(NSColor.clearColor())
        panel.setOpaque_(False)
        panel.setHasShadow_(True)
        panel.setCollectionBehavior_(
            NSWindowCollectionBehaviorCanJoinAllSpaces |
            NSWindowCollectionBehaviorStationary |
            NSWindowCollectionBehaviorIgnoresCycle
        )

        delegate = PanelWindowDelegate.alloc().init()
        panel.setDelegate_(delegate)
        self._panel_delegate = delegate

        config = WKWebViewConfiguration.alloc().init()
        ucc = config.userContentController()

        handler = MessageHandler.alloc().initWithApp_(self)
        ucc.addScriptMessageHandler_name_(handler, "openDash")
        ucc.addScriptMessageHandler_name_(handler, "refresh")
        ucc.addScriptMessageHandler_name_(handler, "quit")
        self._msg_handler = handler

        webview = WKWebView.alloc().initWithFrame_configuration_(frame, config)
        try:
            webview.setValue_forKey_(False, "drawsBackground")
        except Exception:
            pass

        panel.contentView().addSubview_(webview)
        self._panel = panel
        self._webview = webview

    def refreshPanel(self):
        stats = _get_stats()
        html = _build_html(stats, _web_port)
        self._webview.loadHTMLString_baseURL_(html, None)
        self._status_item.button().setTitle_(f"${stats['today_cost']:.2f}")


_app_delegate = None  # global retain


# ── Entry point ─────────────────────────────────────────────────────────────

def main():
    db = get_db_path()
    if not db.exists():
        print(f"Error: OpenCode DB not found at {db}", file=sys.stderr)
        sys.exit(1)

    # Web server in background
    threading.Thread(target=_start_web_server, daemon=True).start()
    time.sleep(0.4)

    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)

    delegate = OcStatsApp.alloc().init()
    delegate.setup()

    # Keep delegate alive via a global reference
    global _app_delegate
    _app_delegate = delegate

    NSApp.run()


if __name__ == "__main__":
    main()
