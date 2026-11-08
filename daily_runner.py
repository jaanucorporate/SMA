"""
Standalone Daily Autonomous Cloud Runner.
Invoked daily by GitHub Actions Cloud Schedule (cron: '30 3 * * *') or Linux cron daemon.
Executes the strict 1-post-per-day news-driven AI video pipeline:
1. Scrapes live Indian tech news (Inc42, YourStory, Medianama)
2. Synthesizes a 3D visual prompt
3. Generates 3D AI video clip via open-source LTX-Video
4. Composites 9:16 vertical video reel with kinetic typography & audio
5. Uploads to CDN
6. Purges stale queue items and schedules strictly 1 post for today across IG, FB, and LinkedIn
7. Saves execution state in output/daily_run_state.json
"""

import sys
import json
from datetime import datetime

# Force UTF-8 encoding
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from app.services.daily_pipeline_service import daily_pipeline_service


def main():
    today_str = datetime.now().strftime("%Y-%m-%d")
    print("\n" + "=" * 70)
    print(f" [GitHub Cloud / Scheduled Runner] Starting Daily Run for {today_str}")
    print("=" * 70)

    try:
        result = daily_pipeline_service.execute_daily_run(force=True)
        print("\n[+] Daily Autonomous Pipeline Execution Result:")
        print(json.dumps(result, indent=2))

        if result.get("status") == "success":
            print(f"\n[✓] Successfully generated and scheduled today's AI video post ({result.get('news_title')}).")
            sys.exit(0)
        else:
            print(f"\n[!] Daily run finished with status: {result.get('status')}")
            sys.exit(0)

    except Exception as e:
        print(f"\n[ERROR] Unhandled exception during autonomous daily run: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
