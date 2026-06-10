# CodeToAGI — Episode 18: Async & Await

> **"Do ten things at once — without threads."**
> This episode teaches Python's async/await model from scratch: coroutines, the event loop, `asyncio.gather`, `asyncio.create_task`, `async with`, `async for`, and real async HTTP with `aiohttp`.

---

## 📺 Watch the Episode

[![CodeToAGI EP18 — Async & Await](https://img.shields.io/badge/YouTube-CodeToAGI%20EP18-red?logo=youtube)](https://www.youtube.com/@CodeToAGI)

**Full title:** *Python Async Await Explained in 10 Minutes | asyncio Event Loop Tasks | Ep 18*

---

## ⏱ Chapters

| Time  | Topic |
|-------|-------|
| 0:00  | Intro — why sync code is slow |
| 0:30  | Sync vs Async — the big picture |
| 2:00  | `async def` and `await` — your first coroutine |
| 3:30  | The event loop — how Python juggles tasks |
| 5:00  | `asyncio.gather` — run tasks in parallel |
| 6:30  | `asyncio.create_task` — fire and forget |
| 7:30  | `async with` and `async for` |
| 8:30  | Real example — async HTTP with `aiohttp` |
| 9:30  | Mini project — async URL checker |
| 11:00 | Challenge — async rate limiter + summary |

---

## 🗂 Files in This Episode

```
ep18/
├── ep18_challenge.py     ← Challenge solution (rate limiter with Semaphore)
├── generate_ep18.py      ← Full episode build script (voice + manim + merge)
├── manim_ep18.py         ← All Manim animation scenes
└── README.md             ← This file
```

---

## 🔥 The Challenge — Async Rate Limiter

Build a rate limiter using `asyncio.Semaphore` that fetches 20 URLs but only allows **5 concurrent requests** at a time.

### Steps
1. Create a semaphore: `asyncio.Semaphore(n)`
2. Use `async with semaphore` inside your fetch coroutine
3. Semaphore limits concurrent requests to `n` at a time
4. Test: fetch 20 URLs — allow only 5 at once
5. Print time taken: limited vs unlimited and compare

### Run the solution
```bash
pip install aiohttp
python ep18_challenge.py
```

### Expected output
```
── UNLIMITED  (20 concurrent requests) ──
  ✓  URL-01  [200]
  ✓  URL-02  [200]
  ...
  ⏱  Time (unlimited) : 1.20s

── RATE LIMITED  (max 5 concurrent at a time) ──
  ✓  URL-01  [200]
  ...
  ⏱  Time (limited)   : 4.50s

══════════════════════════════════════════════════
  ✅  Success : 20/20
  ❌  Failed  : 0/20
  ⚡  Unlimited was 1.20s  (20 at once)
  🔒  Limited was   4.50s  (5 at once)
  📊  Slowdown      : 3.8×  (expected ~4×)
══════════════════════════════════════════════════
```

---

## 🧠 Key Concepts Covered

| Concept | What it does |
|---|---|
| `async def` | Defines a coroutine — doesn't run until awaited |
| `await` | Pauses this coroutine, lets event loop run others |
| `asyncio.run()` | Starts the event loop and runs your main coroutine |
| `asyncio.gather()` | Runs many coroutines concurrently, returns all results |
| `asyncio.create_task()` | Fires a background task, collect result later |
| `async with` | Awaitable context manager (`__aenter__` / `__aexit__`) |
| `async for` | Awaitable iterator (`__aiter__` / `__anext__`) |
| `asyncio.Semaphore` | Limits how many coroutines run at the same time |
| `aiohttp` | Async HTTP client — replaces `requests` in async code |

---

## 💡 Quick Reference

```python
import asyncio
import aiohttp

# ── Basic coroutine ──────────────────────────────────────
async def fetch(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.text()

# ── Run one coroutine ────────────────────────────────────
asyncio.run(fetch("https://example.com"))

# ── Run many in parallel ─────────────────────────────────
async def main():
    results = await asyncio.gather(
        fetch("https://url1.com"),
        fetch("https://url2.com"),
        fetch("https://url3.com"),
    )
    return results   # preserves order

# ── Rate limit with Semaphore ────────────────────────────
sem = asyncio.Semaphore(5)   # max 5 at once

async def safe_fetch(session, url):
    async with sem:
        async with session.get(url) as r:
            return await r.text()
```

---

## 📦 Requirements

```
aiohttp>=3.9
Python>=3.11
```

Install:
```bash
pip install aiohttp
```

---

## 📚 Series Roadmap

| Episode | Topic | Status |
|---------|-------|--------|
| EP14 | OOP Basics | ✅ Done |
| EP15 | OOP Part 2 | ✅ Done |
| EP16 | Iterators & Generators | ✅ Done |
| EP17 | Decorators | ✅ Done |
| **EP18** | **Async & Await** | **▶ You are here** |
| EP19 | Context Managers | 🔜 Next |
| EP20 | Testing with pytest | 🔜 Coming |
| ... | → Agentic AI | 🚀 |

---

## 💬 Drop Your Code

Paste your **async rate limiter** in the YouTube comments — Mahaz replies to every one!

---

## 🔔 Subscribe

New Python episode every day → **[youtube.com/@CodeToAGI](https://www.youtube.com/@CodeToAGI)**

---

*CodeToAGI · Mahaz Abbasi · Python to Agentic AI — Free*
