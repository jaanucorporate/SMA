"""
Master Pipeline Runner: Autonomous Digital Marketing Engine for Software Studio.
Chains:
  Stage 1: Indian Dev Trend Listener (Inc42, Medianama, YourStory, ET Tech)
           + Guaranteed Daily Architecture Vault Fallback (Zero Skipped Days)
  Stage 2: Anti-Cliché Multi-Pillar Hook & Copywriting Engine (SEO + Web Engine + UI/UX)
           + Instagram-Agent-Skill Hook Scoring, Anti-AI Humanization & Caption Linting
  Stage 3: Canva Asset & Carousel Payload Generator + Local 30-Day Media Retention
  Stage 4: Social Media Publishing Bridge via Buffer (All Connected Channels)
           with Platform-Tailored Media Sizing (Mandatory Media Policy)
"""

import sys
import argparse
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from trend_listener import IndianDevTrendListener
from hook_engine import HookEngine
from canva_builder import CanvaCarouselBuilder
from media_generator import ContentMediaGenerator
from media_uploader import MediaUploader
from social_publisher import BufferPublisher
from instagram_engine import get_instagram_optimizer
from app.services.schedule_service import ScheduleService
from app.services.video_service import VideoMemeService


def run_pipeline(
    top_n_trends: int = 1,
    max_days: int = 4,
    auto_post: bool = False,
    as_draft: bool = True,
    media_mode: str = "pack",
    share_mode: str = "addToQueue",
    require_media: bool = True,
):
    print("\n" + "=" * 78)
    print(" AUTONOMOUS MARKETING ENGINE - INDIAN DEV STUDIO")
    print(" (Powered by Instagram-Agent-Skill & Buffer Multi-Channel Dispatcher)")
    print("=" * 78)

    # -------------------------------------------------------------
    # STAGE 1: TREND LISTENING & GUARANTEED DAILY TOPIC RESOLUTION
    # -------------------------------------------------------------
    print(f"\n[Stage 1] Scanning Indian Tech Radar for problems (past {max_days} days)...")
    listener = IndianDevTrendListener(max_age_days=max_days)
    trends = listener.discover_trends(top_n=top_n_trends)

    if not trends:
        print("[!] Notice: No acute news trends in recent window.")
        print("[+] Activating Guaranteed Daily Problem Vault: UPI Multi-Gateway Failover & Mobile Latency")
        trend_dossier = {
            "title": "Technical UPI Payment Declines and Checkout Latency Spikes in India",
            "summary": "Analysis of high-scale Indian payment routing: why standard checkouts timeout during bank latency spikes, and how multi-PSP dynamic routing recovers 64% of dropped buyers.",
            "source": "Jaanucorp Engineering Radar",
            "published": "Daily Studio Briefing",
            "trend_score": 98.0,
            "client_persona": "FinTech & E-Commerce Product Leaders",
            "detected_problems": ["UPI timeout", "payment drop-off", "latency spikes"],
            "detected_india_signals": ["Tier-2 4G latency", "UPI intent sheet"],
            "hook_angle_hint": "Multi-Gateway Dynamic Routing & Failover",
        }
    else:
        top_trend = trends[0]
        trend_dossier = top_trend.to_dict()

    print(f"[+] Active Daily Problem: {trend_dossier['title']}")
    print(f"    Source: {trend_dossier['source']} ({trend_dossier['published']})")
    print(f"    Score:  {trend_dossier['trend_score']}/100 | Target: {trend_dossier['client_persona']}")

    # -------------------------------------------------------------
    # STAGE 2: HOOK GENERATION (ANTI-AI / EXECUTIVE STANDARD)
    # -------------------------------------------------------------
    print("\n[Stage 2] Generating Multi-Pillar Campaign (SEO + Web Engine + UI/UX Design)...")
    engine = HookEngine()
    campaign = engine.generate_campaign(trend_dossier)

    print(f"[+] Active Capabilities: {campaign.capabilities.summary()}")

    print("\n[Instagram-Agent-Skill Scored Hooks & Formula Classification]:")
    for idx, sh in enumerate(campaign.scored_hooks, 1):
        print(f"  {idx}. [{sh['verdict']} - {sh['overall_score']}/100] Formula: {sh['formula']}")
        print(f"     Hook: \"{sh['hook']}\"")
        if sh.get("on_screen_suggestion"):
            print(f"     On-Screen Text: \"{sh['on_screen_suggestion']}\"")

    print("\n[Anti-AI Humanizer Audit]:")
    h_rep = campaign.humanize_report
    li_rep = h_rep.get("linkedin", {})
    ig_rep = h_rep.get("instagram", {})
    cleaned_count = (
        len(li_rep.get("lexical", [])) + len(li_rep.get("invisible", [])) + len(li_rep.get("typographic", [])) +
        len(ig_rep.get("lexical", [])) + len(ig_rep.get("invisible", [])) + len(ig_rep.get("typographic", []))
    )
    print(f"  [+] Purged {cleaned_count} machine artifacts (LLM buzzwords, em-dashes, invisible Unicode characters).")

    # Lint Instagram Caption Fold
    opt = get_instagram_optimizer()
    ig_lint = opt.lint_caption(campaign.instagram_caption)
    print(f"\n[Instagram Caption Feed-Fold Check ({ig_lint['verdict']})]:")
    print(f"  [+] Visible before '... more': {repr(ig_lint['visible'][:90])}...")
    print(f"  [+] Hashtag Count: {len(ig_lint['hashtags'])} (Cap: 5) | Single CTA Check: {ig_lint['asks']}")

    # -------------------------------------------------------------
    # STAGE 3: CANVA BLUEPRINT & MULTI-PLATFORM MEDIA GENERATION
    # -------------------------------------------------------------
    print("\n[Stage 3] Preparing Canva Blueprint & Platform-Specific Media Assets...")
    builder = CanvaCarouselBuilder()
    canva_payload = builder.prepare_canva_presentation_payload(campaign.to_dict())
    bundle_path = builder.save_campaign_bundle(campaign.to_dict(), canva_payload)
    print(f"[+] Campaign bundle saved to: {bundle_path}")

    # Enforce 30-day media retention: prune older assets locally & in cloud repo
    media_gen = ContentMediaGenerator(media_root="media")
    pruned_count = media_gen.prune_old_media(max_age_days=30)
    if pruned_count > 0:
        print(f"[+] 30-Day Retention Policy: Pruned {pruned_count} media file(s) older than 30 days.")

    uploader = MediaUploader()
    uploaded_pack: Optional[Dict[str, str]] = None
    uploaded_image_urls: Optional[List[str]] = None
    uploaded_video_url: Optional[str] = None

    # Determine effective media format (Auto Cadence Controller vs explicit flag)
    effective_media_mode = media_mode
    if media_mode == "auto":
        schedule_svc = ScheduleService()
        today_mode = schedule_svc.get_today_mode()
        effective_media_mode = today_mode["format"]
        print(f"\n[Posting Cadence] Mode: '{today_mode['cadence_mode']}' -> Today is {today_mode['day']} ({today_mode['format_label']})")
        if effective_media_mode == "image":
            effective_media_mode = "pack"

    if effective_media_mode == "video":
        print(f"\n[Media Generation] Compositing Funny Dev Meme Video Reel (H.264 + AAC Audio)...")
        top_hook_text = (campaign.scored_hooks[0]["hook"] if campaign.scored_hooks else trend_dossier["title"])
        meme_svc = VideoMemeService()
        try:
            rendered_video_path = meme_svc.generate_meme_reel(
                headline_hook=top_hook_text,
                subtitle=trend_dossier.get("summary", "")[:90] or "Engineering breakdown by Jaanucorp",
            )
            print(f"[+] Rendered Meme Reel: {rendered_video_path}")
            if auto_post:
                uploaded_video_url = uploader.upload_file(rendered_video_path)
                print(f"[+] Uploaded video to stream host: {uploaded_video_url}")
        except Exception as e:
            print(f"[-] Video meme generation error: {e}. Falling back to Swiss card pack.")
            effective_media_mode = "pack"

    if effective_media_mode == "pack":
        print(f"\n[Media Generation] Rendering multi-aspect ratio platform pack (Portrait 4:5, Square 1:1, Landscape 16:9)...")
        platform_pack = media_gen.generate_platform_pack(campaign.to_dict())
        uploaded_pack = {}
        for fmt, local_path in platform_pack.items():
            print(f"[+] Generated {fmt} card: {local_path}")
            if auto_post:
                url = uploader.upload_file(local_path)
                if url:
                    uploaded_pack[fmt] = url
                else:
                    print(f"[-] Warning: Failed to upload {fmt} card to public stream host.")

    elif effective_media_mode == "carousel":
        print(f"\n[Media Generation] Rendering 5-slide visual carousel deck (1080x1080)...")
        slide_paths = media_gen.generate_carousel_deck(campaign.to_dict())
        uploaded_image_urls = []
        for s in slide_paths:
            print(f"[+] Generated slide: {s}")
            if auto_post:
                url = uploader.upload_file(s)
                if url:
                    uploaded_image_urls.append(url)

    # -------------------------------------------------------------
    # STAGE 4: BUFFER PUBLISHING BRIDGE (DISPATCH TO EVERY CHANNEL)
    # -------------------------------------------------------------
    print("\n[Stage 4] Buffer Publishing Bridge (Dispatching to Every Connected Channel)...")
    publisher = BufferPublisher()

    if auto_post:
        mode_desc = f"{'Draft Queue' if as_draft else 'Active Scheduled Queue'} (Mode: {share_mode})"
        print(f"[+] Dispatching campaign to Buffer in {mode_desc} across all networks...")
        dispatch_results = publisher.publish_campaign(
            post_text=campaign.linkedin_post,
            instagram_caption=campaign.instagram_caption,
            twitter_text=campaign.twitter_thread[0] if campaign.twitter_thread else None,
            media_pack=uploaded_pack,
            image_urls=uploaded_image_urls,
            video_url=uploaded_video_url,
            as_draft=as_draft,
            share_mode=share_mode,
            require_media=require_media,
        )
        print(f"[+] Dispatch Results:\n{json.dumps(dispatch_results, indent=2)}")
    else:
        print("[i] Auto-publishing paused. Run with '--publish' to dispatch to Buffer.")

    print("\n" + "-" * 78)
    print(" INSTAGRAM CAPTION (MOBILE-OPTIMIZED WITH 125-CHAR HOOK FOLD)")
    print("-" * 78)
    print(campaign.instagram_caption)
    print("-" * 78)

    print("\n" + "-" * 78)
    print(" LINKEDIN POST (HUMANIZED / ANTI-AI EXECUTIVE STANDARD)")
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
    parser.add_argument(
        "--share-mode",
        type=str,
        default="addToQueue",
        choices=["addToQueue", "shareNow", "shareNext"],
        help="Buffer share mode: 'addToQueue' (default) or 'shareNow' (immediate live post)",
    )
    parser.add_argument(
        "--share-now",
        action="store_true",
        help="Shortcut to immediately publish live to all channels right now",
    )
    parser.add_argument(
        "--media",
        type=str,
        default="auto",
        choices=["auto", "pack", "carousel", "video"],
        help="Media type: 'auto' (intelligent video-heavy cadence), 'pack' (platform-tailored sizes), 'carousel' (5 slides), 'video' (funny dev meme reel)",
    )
    args = parser.parse_args()

    effective_share_mode = "shareNow" if args.share_now else args.share_mode

    run_pipeline(
        top_n_trends=1,
        max_days=args.days,
        auto_post=args.publish,
        as_draft=not args.live,
        media_mode=args.media,
        share_mode=effective_share_mode,
        require_media=True,
    )
