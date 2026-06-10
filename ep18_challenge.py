"""
╔══════════════════════════════════════════════════════════════════╗
║  CodeToAGI — Episode 18: Async & Await                          ║
║  CHALLENGE: Async Rate Limiter using asyncio.Semaphore           ║
║                                                                  ║
║  YouTube: CodeToAGI | Mahaz Abbasi                               ║
║  GitHub : github.com/MahazAbbasi/CodeToAGI                       ║
╚══════════════════════════════════════════════════════════════════╝

CHALLENGE INSTRUCTIONS (from the video):
─────────────────────────────────────────
Step 1 — Create a semaphore: asyncio.Semaphore(n)
Step 2 — Use async with semaphore inside your fetch coroutine
Step 3 — Semaphore limits concurrent requests to n at a time
Step 4 — Test: fetch 20 URLs but allow only 5 at once
Step 5 — Print time taken: limited vs unlimited — compare!

HOW TO RUN:
───────────
  pip install aiohttp
  python ep18_challenge.py

EXPECTED OUTPUT (approximately):
──────────────────────────────────
  ── UNLIMITED (20 concurrent) ──
  ✓  https://httpbin.org/delay/1  [200]
  ... (all 20 finish)
  Time: ~1.2s

  ── RATE LIMITED (5 at a time) ──
  ✓  https://httpbin.org/delay/1  [200]
  ... (batches of 5)
  Time: ~4.5s

  Speedup without limit : 3.7×
  Semaphore keeps server load manageable ✓
"""

import asyncio
import time
import aiohttp


# ══════════════════════════════════════════════════════════════
#  PART 1 — CORE RATE LIMITER
# ══════════════════════════════════════════════════════════════

async def fetch_with_semaphore(session: aiohttp.ClientSession,
                                url: str,
                                semaphore: asyncio.Semaphore,
                                attempt_label: str = "") -> dict:
    """
    Fetch a URL, but only when the semaphore allows.
    The semaphore ensures at most N requests run concurrently.
    """
    async with semaphore:                          # ← blocks until a slot is free
        try:
            timeout = aiohttp.ClientTimeout(total=10)
            async with session.get(url, timeout=timeout) as response:
                await response.text()              # consume the body
                label = attempt_label or url
                print(f"  ✓  {label}  [{response.status}]")
                return {"url": url, "status": response.status, "ok": True}
        except asyncio.TimeoutError:
            print(f"  ✗  {url}  [TIMEOUT]")
            return {"url": url, "status": None, "ok": False}
        except Exception as e:
            print(f"  ✗  {url}  [ERROR: {e}]")
            return {"url": url, "status": None, "ok": False}


async def rate_limited_fetch_all(urls: list[str],
                                  max_concurrent: int) -> tuple[list[dict], float]:
    """
    Fetch all URLs with a concurrency limit of max_concurrent.
    Returns (results, elapsed_seconds).
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    start = time.perf_counter()

    async with aiohttp.ClientSession() as session:
        tasks = [
            fetch_with_semaphore(session, url, semaphore, f"URL-{i+1:02d}")
            for i, url in enumerate(urls)
        ]
        results = await asyncio.gather(*tasks)

    elapsed = time.perf_counter() - start
    return list(results), elapsed


# ══════════════════════════════════════════════════════════════
#  PART 2 — UNLIMITED FETCH (for comparison)
# ══════════════════════════════════════════════════════════════

async def fetch_unlimited(session: aiohttp.ClientSession,
                           url: str,
                           label: str = "") -> dict:
    """Fetch with no concurrency limit — all at once."""
    try:
        timeout = aiohttp.ClientTimeout(total=10)
        async with session.get(url, timeout=timeout) as response:
            await response.text()
            print(f"  ✓  {label or url}  [{response.status}]")
            return {"url": url, "status": response.status, "ok": True}
    except Exception as e:
        print(f"  ✗  {url}  [ERROR: {e}]")
        return {"url": url, "status": None, "ok": False}


async def unlimited_fetch_all(urls: list[str]) -> tuple[list[dict], float]:
    """Fetch all URLs with zero concurrency limit (all fire at once)."""
    start = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        tasks = [
            fetch_unlimited(session, url, f"URL-{i+1:02d}")
            for i, url in enumerate(urls)
        ]
        results = await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - start
    return list(results), elapsed


# ══════════════════════════════════════════════════════════════
#  PART 3 — MAIN DEMO
# ══════════════════════════════════════════════════════════════

async def main():
    # httpbin.org/delay/1 takes ~1 second per request — perfect for timing tests
    URLS = [f"https://httpbin.org/delay/1?req={i}" for i in range(1, 21)]
    MAX_CONCURRENT = 5   # ← change this to experiment

    # ── Unlimited ──────────────────────────────────────────
    print("\n" + "─" * 50)
    print(f"  UNLIMITED  ({len(URLS)} concurrent requests)")
    print("─" * 50)
    _, t_unlimited = await unlimited_fetch_all(URLS)
    print(f"\n  ⏱  Time (unlimited) : {t_unlimited:.2f}s\n")

    # ── Rate Limited ───────────────────────────────────────
    print("─" * 50)
    print(f"  RATE LIMITED  (max {MAX_CONCURRENT} concurrent at a time)")
    print("─" * 50)
    results, t_limited = await rate_limited_fetch_all(URLS, MAX_CONCURRENT)
    print(f"\n  ⏱  Time (limited)   : {t_limited:.2f}s\n")

    # ── Summary ────────────────────────────────────────────
    ok = sum(1 for r in results if r["ok"])
    fail = len(results) - ok
    ratio = t_limited / t_unlimited if t_unlimited > 0 else 0

    print("═" * 50)
    print(f"  ✅  Success : {ok}/{len(URLS)}")
    print(f"  ❌  Failed  : {fail}/{len(URLS)}")
    print(f"  ⚡  Unlimited was {t_unlimited:.2f}s  ({len(URLS)} at once)")
    print(f"  🔒  Limited was   {t_limited:.2f}s  ({MAX_CONCURRENT} at once)")
    print(f"  📊  Slowdown      : {ratio:.1f}×  (expected ~{len(URLS)//MAX_CONCURRENT}×)")
    print("═" * 50)
    print()
    print("  👉  Try changing MAX_CONCURRENT to 1, 10, or 20 and compare!")
    print()


# ══════════════════════════════════════════════════════════════
#  BONUS — SEMAPHORE EXPLAINED IN CODE
# ══════════════════════════════════════════════════════════════

async def semaphore_explained():
    """
    Tiny standalone demo showing exactly how Semaphore works.
    Run this first if you want to understand the mechanism.
    """
    sem = asyncio.Semaphore(2)   # only 2 tasks allowed at once

    async def worker(name: str):
        print(f"  {name}: waiting for slot...")
        async with sem:
            print(f"  {name}: GOT slot — working...")
            await asyncio.sleep(1)
            print(f"  {name}: DONE — releasing slot")

    print("\n── Semaphore demo (max 2 concurrent) ──")
    await asyncio.gather(
        worker("Task-A"),
        worker("Task-B"),
        worker("Task-C"),
        worker("Task-D"),
    )
    # Task-A and Task-B start immediately.
    # Task-C and Task-D wait until a slot opens.


# ══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("╔══════════════════════════════════════════╗")
    print("║  CodeToAGI EP18 — Async Rate Limiter     ║")
    print("╚══════════════════════════════════════════╝")

    # Uncomment to run the small explainer first:
    # asyncio.run(semaphore_explained())

    asyncio.run(main())
