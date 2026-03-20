# oc-stats

> 📊 OpenCode 会话统计分析工具 — 多 AI Provider 费用与 Token 消耗一目了然

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)

oc-stats 是面向 OpenCode 用户的**本地 AI 编程费用分析工具**，帮助你清晰掌握多 provider、多 model 场景下的费用与 Token 消耗情况。完全本地运行，不上传任何数据。

![oc-stats Dashboard](./screenshot-20260320-105253.png)

## ✨ 功能特性

- 💰 **多 Provider 费用统计** — GPT-5 / Claude / Qwen 各花了多少钱一目了然
- 📊 **完整可视化 Dashboard** — 趋势图、饼图、条形图交互式分析
- 🖥️ **命令行快速查询** — 终端一键查看统计摘要
- 🍎 **macOS 菜单栏托盘** — 常驻显示今日费用，点击快速查看
- 📈 **细粒度拆解** — 按 Provider / Model / Agent (主/子) 多维度分析
- 🔧 **工具调用统计** — 显示最常用的工具，帮助发现低效操作
- 🧑‍💻 **代码变更统计** — 按语言统计新增/删除行数（Git + 工具调用双数据源）
- 🔒 **完全隐私保护** — 所有数据本地读取，零网络请求
- 🚀 **极速启动** — 核心仅依赖 Python 标准库，CLI < 1s 出结果

## 📦 安装

```bash
pip install oc-stats
```

## 🚀 快速开始

### CLI 命令行

```bash
# 查看当前项目汇总统计
oc-stats

# 查看所有项目汇总
oc-stats --all

# 查看详情（含各维度分解）
oc-stats --all --detail

# 按时间过滤（最近 3 天）
oc-stats --since 3d

# 按 Provider 过滤
oc-stats --provider openai

# 按 Model 过滤
oc-stats --model gpt-5.2

# 只统计主 Agent
oc-stats --agent main

# 列出所有项目
oc-stats --list
```

**CLI 输出示例：**

```
┌─ oc-stats ──────────────────────────────────────┐
  Sessions: 32    Duration: 4h 23m    Active: 18d
  Cost:  $24.56   Tokens: 2.4M  ↑12%
  Top Model:  gpt-5.2 ($8.20 / 65%)
  Top Tool:   write (143x)
└─────────────────────────────────────────────────┘
```

### Web Dashboard 可视化

```bash
# 启动 Web 仪表盘，自动打开浏览器
oc-stats-web
```

Dashboard 包含：
- 核心指标卡（总费用、总 Token、会话数、活跃天数）
- 费用 & Token 双轴趋势图
- Provider 费用占比饼图
- Model Token 消耗排行条形图
- Agent 消耗分解（主 Agent vs 子 Agent）
- 工具使用 Top 10 横向条形图
- Token 用量按 Model 堆积条形图（输入/输出/缓存读/缓存写）
- 代码变更按语言统计（新增/删除行数）
- 可搜索会话列表

### macOS 菜单栏托盘

```bash
# 启动状态栏托盘应用
oc-stats-tray
```

- 菜单栏常驻显示**今日费用**
- 点击弹出浮动面板，显示今日/本周汇总
- 一键打开完整 Web Dashboard
- 深色风格，与系统原生体验一致

## 📊 统计维度

| 维度 | 说明 |
|------|------|
| **总览** | 总费用、总 Token、会话数、活跃天数、环比变化 |
| **按 Provider** | 费用占比饼图 |
| **按 Model** | Token 消耗排行 + 堆积条形图（输入/输出/缓存读/缓存写） |
| **按 Agent** | 主 Agent vs 子 Agent 费用/token 分解 |
| **工具调用** | Top 10 最常用工具调用次数 |
| **代码变更** | 按语言统计新增/删除行数 |
| **趋势** | 按日显示费用和 token 变化（默认 14 天） |
| **会话列表** | 每个会话显示标题、项目、Provider、费用、Token、时长 |

## 🗄️ 数据来源

数据完全来自 OpenCode 本地的 SQLite 数据库：

- `~/.local/share/opencode/opencode.db`
  - `session` 表 → 会话元数据
  - `message` 表 → 费用、Token、Model、Provider 信息
  - `part` 表 → 工具调用记录

> 所有计算都在本地完成，**不会向任何外部服务器发送数据**。

## 🎨 代码变更统计

oc-stats 使用**双数据源**策略获取最准确的结果：

1. **优先 Git**（准确）：对每个项目目录执行 `git log --numstat` 统计
2. **降级工具调用**（全覆盖）：从 OpenCode 数据库解析 write/edit 工具调用

支持按语言识别并着色：Kotlin, Python, TypeScript, JavaScript, Java, Swift, Go, Rust, C++, C# 等主流语言。

## 📋 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--all` | 汇总所有项目 | `oc-stats --all` |
| `--provider <name>` | 按 Provider 过滤 | `oc-stats --provider openai` |
| `--model <name>` | 按 Model 过滤 | `oc-stats --model gpt-5.2` |
| `--since <time>` | 时间起点过滤 | `oc-stats --since 3d` / `--since 2026-03-01` |
| `--agent main` | 只统计主 Agent | `oc-stats --agent main` |
| `--agent sub` | 只统计子 Agent | `oc-stats --agent sub` |
| `--detail` | 展开详情输出 | `oc-stats --detail` |
| `--list` | 列出所有项目 | `oc-stats --list` |

## ⚙️ 技术架构

```
oc-stats/
├── oc_stats/           # 核心分析引擎（Python 标准库）
│   ├── db.py          # 数据库连接和查询
│   ├── analyzer.py    # 统计计算
│   ├── formatter.py   # 终端输出格式化
│   ├── code_changes.py # 代码变更统计（Git + 工具调用）
│   └── cli.py         # CLI 入口
├── oc_stats_web/       # Web Dashboard
│   ├── server.py      # 内置 HTTP 服务器 + REST API
│   └── static/        # 预编译 Next.js 静态文件
└── oc_stats_tray/     # 系统托盘应用
    └── tray.py        # macOS 原生实现（PyObjC + WKWebView）
```

**依赖：**
- 核心：仅 Python 标准库
- 托盘：`pyobjc-framework-WebKit` (macOS) / `pystray` + `Pillow` (Windows)

## ✅ 兼容性

- Python: 3.9+
- 平台: macOS / Windows / Linux
- 隐私: 100% 本地，无网络请求

## 🗺️ 路线图

- [x] v1.0 — CLI + Web Dashboard + 托盘 App
- [x] v1.1 — Token 按 Model 统计 + 代码变更按语言统计
- [ ] v2.0 — 费用预算告警、导出报告、多机器数据合并

## 📄 许可证

MIT License — 详见 [LICENSE](./LICENSE)
