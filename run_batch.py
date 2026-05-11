"""
SEO Video Engine — batch runner.
Usage:
  python run_batch.py        # 1 video (default)
  python run_batch.py 3      # 3 videos
  python run_batch.py --no-upload
"""

import os, sys, time, logging

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_ROOT)
sys.path.insert(0, PROJECT_ROOT)
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/batch.log", mode="a"),
    ],
)
logger = logging.getLogger("batch")

from pipeline.orchestrator import run_pipeline
from storage.database import init_db


def run_batch(n=1, upload=True):
    print(f"\n{'='*60}")
    print(f"SEO VIDEO ENGINE — {n} videos | upload={upload}")
    print(f"{'='*60}\n")
    init_db()
    results, failed = [], 0

    for i in range(1, n+1):
        print(f"\n{'─'*60}\nVIDEO {i}/{n}\n{'─'*60}")
        try:
            result = run_pipeline(upload=upload)
            if "error" in result:
                failed += 1
                print(f"✗ Soft-failed: {result['error']}")
                time.sleep(30)
                continue
            results.append(result)
            url = result.get("shorts_url", "no upload")
            print(f"✓ Done: [{result.get('score',0):.1f}] {result.get('keyword','')} → {url}")
        except Exception as e:
            failed += 1
            logger.error(f"Video {i} failed: {e}")
            time.sleep(30)
        if i < n:
            time.sleep(15)

    print(f"\n{'='*60}")
    print(f"BATCH COMPLETE: {len(results)} succeeded, {failed} failed")
    for r in results:
        print(f"  [{r.get('score',0):.1f}] {r.get('keyword','')} → {r.get('shorts_url','')}")
    print(f"{'='*60}\n")
    return results


if __name__ == "__main__":
    args   = sys.argv[1:]
    n      = 1
    upload = "--no-upload" not in args
    for a in args:
        if a.isdigit():
            n = int(a)
    run_batch(n=n, upload=upload)
