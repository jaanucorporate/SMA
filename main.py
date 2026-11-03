"""
Master Pipeline Runner: Autonomous Digital Marketing Engine for Software Studio.
Chains:
  Stage 1: Indian Dev Trend Listener (Inc42, Medianama, YourStory, ET Tech)
  Stage 2: Anti-Cliché Multi-Pillar Hook & Copywriting Engine (SEO + Web Engine + UI/UX)
  Stage 3: Canva Asset & Carousel Payload Generator
  Stage 4: Social Media Publishing Bridge via Buffer (LinkedIn & X)
"""

import sys
import argparse
import json
from datetime import datetime

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from trend_listener import IndianDevTrendListener
from hook_engine import HookEngine
from canva_builder import CanvaCarouselBuilder
from social_publisher import BufferPublisher


def run_pipeline(top_n_trends: int = 1, max_days: int = 4, auto_post: bool = False, as_draft: bool = True):
    print("\n" + "=" * 78)
    print(" AUTONOMOUS MARKETING ENGINE - INDIAN DEV STUDIO")
    print("=" * 78)

    # -------------------------------------------------------------
    # STAGE 1: TREND LISTENING
    # -------------------------------------------------------------
    print(f"\n[Stage 1] Scanning Indian Tech Radar for problems (past {max_days} days)...")
    listener = IndianDevTrendListener(max_age_days=max_days)
    trends = listener.discover_trends(top_n=top_n_trends)

    if not trends:
        print("[-] No high-priority problems detected in current scan window.")
        return

    top_trend = trends[0]
    print(f"[+] Discovered Problem: {top_trend.title}")
    print(f"    Source: {top_trend.source} ({top_trend.published})")
    print(f"    Score:  {top_trend.trend_score}/100 | Target: {top_trend.client_persona}")

    # -------------------------------------------------------------
    # STAGE 2: HOOK GENERATION (ANTI-AI / EXECUTIVE STANDARD)
    # -------------------------------------------------------------
    print("\n[Stage 2] Generating Multi-Pillar Campaign (SEO + Web Engine + UI/UX Design)...")
    engine = HookEngine()
    campaign = engine.generate_campaign(top_trend.to_dict())

    print(f"[+] Active Capabilities: {campaign.capabilities.summary()}")
    print("\n[Generated Hook Angles]:")
    for idx, h in enumerate(campaign.hooks, 1):
        print(f"  {idx}. [{h['style']}]:\n     \"{h['hook']}\"")

    # -------------------------------------------------------------
    # STAGE 3: CANVA CAROUSEL GENERATION
    # -------------------------------------------------------------
    print("\n[Stage 3] Preparing Canva 5-Slide Carousel Blueprint...")
    builder = CanvaCarouselBuilder()
    canva_payload = builder.prepare_canva_presentation_payload(campaign.to_dict())
    bundle_path = builder.save_campaign_bundle(campaign.to_dict(), canva_payload)

    print(f"[+] Campaign bundle saved to: {bundle_path}")

    # -------------------------------------------------------------
    # STAGE 4: BUFFER PUBLISHING BRIDGE (LINKEDIN & X)
    # -------------------------------------------------------------
    print("\n[Stage 4] Buffer Publishing Bridge...")
    publisher = BufferPublisher()

    if auto_post:
        mode_desc = "Draft Queue (for 1-click review)" if as_draft else "Active Scheduled Queue"
        print(f"[+] Dispatching campaign to Buffer in {mode_desc}...")
        dispatch_results = publisher.publish_campaign(
            post_text=campaign.linkedin_post,
            image_url=None,  # Or pass hosted Canva export URL
            as_draft=as_draft,
        )
        print(f"[+] Dispatch Results:\n{json.dumps(dispatch_results, indent=2)}")
    else:
        print("[i] Auto-publishing paused. Run with '--publish' to dispatch to Buffer.")

    print("\n" + "-" * 78)
    print(" LINKEDIN POST READY TO PUBLISH")
    print("-" * 78)
    print(campaign.linkedin_post)
    print("-" * 78)

    print("\n[+] Full Pipeline execution complete.")
    return bundle_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Full Digital Marketing Pipeline")
    parser.add_argument("--days", type=int, default=4, help="Max recency in days")
    parser.add_argument("--publish", action="store_true", help="Dispatch to Buffer publishing queue")
    parser.add_argument("--live", action="store_true", help="Publish directly to live queue instead of draft")
    args = parser.parse_args()

    run_pipeline(
        top_n_trends=1,
        max_days=args.days,
        auto_post=args.publish,
        as_draft=not args.live,
    )
