"""
Daily News-Driven AI Video Pipeline Service.
Executes strict daily social automation for Jaanucorp Solutions:
1. Scrapes today's live Indian tech news (Inc42, YourStory, Livemint, Medianama)
2. Synthesizes a contextual 3D visual prompt from the news
3. Generates open-source AI video background via LTX-Video
4. Composites 9:16 vertical motion reel with kinetic copy and stereo AAC audio
5. Purges stale bulk posts and schedules strictly 1 video post for today across IG, FB, and LinkedIn
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List

from app.core import config
from app.services.buffer_service import buffer_service
from app.services.ltx_video_service import ltx_video_service
from agency_video_generator import agency_video_generator
from dynamic_kinetic_video_engine import dynamic_kinetic_video_engine
from media_uploader import MediaUploader
from social_publisher import BufferPublisher
from trend_listener import IndianDevTrendListener
from hook_engine import HookEngine
from app.services.storyteller_agent import storyteller_agent
from app.services.film_watcher_agent import film_watcher_agent

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

STATE_FILE = config.OUTPUT_DIR / "daily_run_state.json"


def craft_ltx_prompt_for_news(news_title: str, summary: str) -> str:
    """Synthesizes a cinematic 3D visual prompt for LTX-Video tailored to the news topic."""
    text_lower = (news_title + " " + summary).lower()

    if any(k in text_lower for k in ["security", "audit", "cyber", "rbi", "attack", "cert-in", "breach"]):
        return "Cinematic slow 3D camera glide down an infinite high-security cyber server vault with glowing royal blue illuminated server racks, cascading golden data light streams, deep volumetric reflections, dark luxury obsidian atmosphere, 8k photorealistic"
    elif any(k in text_lower for k in ["data centre", "datacenter", "cloud", "server", "infra", "gpu", "ai"]):
        return "Cinematic 3D camera glide through a futuristic dark high-density cloud compute vault with glowing royal blue chassis and golden fiber optic light channels, deep volumetric lighting, 8k photorealistic"
    elif any(k in text_lower for k in ["upi", "payment", "fintech", "bank", "transaction", "checkout"]):
        return "Cinematic slow 3D camera pan over an abstract dark luxury financial network grid with flowing golden data rivers and glowing blue transaction conduits, volumetric lighting, 8k photorealistic"
    elif any(k in text_lower for k in ["ecommerce", "d2c", "lead", "revenue", "conversion"]):
        return "Cinematic slow 3D camera orbital movement around a glowing abstract geometric growth pillar with golden light pulses and royal blue atmospheric mist, dark luxury background, 8k photorealistic"
    else:
        return "Cinematic slow 3D camera glide down an infinite futuristic high-tech server corridor with glowing royal blue LED server towers, golden data light beams, dark luxury obsidian floor, 8k photorealistic"


class DailyPipelineService:
    def __init__(self):
        self.state_file = STATE_FILE
        self.uploader = MediaUploader()
        self.publisher = BufferPublisher()

    def get_status(self) -> Dict[str, Any]:
        """Returns the current day's execution status."""
        today_str = datetime.now().strftime("%Y-%m-%d")
        if self.state_file.exists():
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if data.get("date") == today_str:
                        return {"has_run_today": True, "details": data}
                    return {"has_run_today": False, "last_run": data}
            except Exception as e:
                print(f"[DailyPipeline] Error reading state: {e}")
        return {"has_run_today": False, "details": None}

    def execute_daily_run(self, force: bool = False) -> Dict[str, Any]:
        """
        Executes today's single AI video generation and schedules 1 post to Buffer.
        """
        today_str = datetime.now().strftime("%Y-%m-%d")
        status = self.get_status()
        if not force and status.get("has_run_today"):
            print(f"[DailyPipeline] Today ({today_str}) has already completed. Use force=True to re-run.")
            return {"status": "skipped_already_run", "data": status.get("details")}

        print(f"\n=======================================================")
        print(f" [DailyPipeline] Starting Autonomous Daily Run for {today_str}")
        print(f"=======================================================")

        # Step 1: Scrape Today's Live Indian Tech News
        print("[DailyPipeline] Step 1: Querying live Indian tech news radar...")
        listener = IndianDevTrendListener(max_age_days=2)
        trends = listener.discover_trends(top_n=3)

        if trends:
            top_trend = trends[0].to_dict()
            news_title = top_trend.get("title", "Indian Tech Ecosystem Scale Briefing")
            news_summary = top_trend.get("summary", "")
            news_source = top_trend.get("source", "Indian Tech Radar")
            news_url = top_trend.get("url", "https://jaanucorp.com")
        else:
            news_title = "High-Concurrency Cloud Architecture & Reliability Mandate"
            news_summary = "Engineering analysis for Indian platforms facing traffic surges."
            news_source = "Jaanucorp Architecture Radar"
            news_url = "https://jaanucorp.com"
            top_trend = {
                "title": news_title,
                "summary": news_summary,
                "source": news_source,
                "url": news_url,
                "published": "Daily Studio Briefing",
                "trend_score": 95.0,
                "client_persona": "Technical Decision Makers & Founders",
                "detected_problems": ["system downtime", "audit compliance", "latency spikes"],
                "detected_solutions": ["zero-downtime architecture", "automated security audit"],
                "detected_india_signals": ["Indian concurrency scale"],
                "hook_angle_hint": "Technical Architecture & Audit Solution",
            }

        print(f"[DailyPipeline] Selected News Story: '{news_title}' ({news_source})")

        # Step 2: Generate High-Conversion Copy & Scored Hooks
        print("[DailyPipeline] Step 2: Scoring hooks and synthesizing copy via HookEngine...")
        engine = HookEngine()
        campaign = engine.generate_campaign(top_trend)

        scored_hooks = campaign.scored_hooks
        top_hook_item = scored_hooks[0] if scored_hooks else {
            "hook": news_title,
            "overall_score": 82.0,
            "verdict": "STRONG",
            "formula": "Nobody Tells You",
            "on_screen_suggestion": news_title[:45]
        }
        hook_headline = top_hook_item.get("hook", news_title)

        # Step 3: Storyteller Director AI Directs Autonomous Contextual Package (Threat -> Resolution)
        print("[DailyPipeline] Step 3: Storyteller Director formulating Autonomous Contextual Package...")
        story_package = storyteller_agent.direct_autonomous_contextual_package(news_title, news_summary)
        prompt_threat = story_package.get("shot1_prompt")
        prompt_res = story_package.get("shot2_prompt")
        print(f"[DailyPipeline] Domain: {story_package.get('domain')}")
        print(f"[DailyPipeline] Shot 1 (Threat): \"{prompt_threat}\"")
        print(f"[DailyPipeline] Shot 2 (Resolution): \"{prompt_res}\"")

        # Step 4: Closed-Loop AI Video Generation with Active Film Watcher AI QA & Refinement
        print("[DailyPipeline] Step 4: Generating Cut 1 (Threat) & Cut 2 (Resolution) with Film Watcher QA Loop...")
        
        # Shot 1: Threat Generation with Closed-Loop QA
        cut1_path = None
        for attempt in range(2):
            try:
                print(f"[DailyPipeline] Generating Shot 1 (Threat, Attempt {attempt + 1})...")
                cut1_path = ltx_video_service.generate_video_clip(
                    prompt=prompt_threat,
                    duration_sec=2.0,
                    height=704,
                    width=512,
                    seed=101 + attempt * 77
                )
                if cut1_path and cut1_path.exists():
                    card1 = film_watcher_agent.critique_video(
                        video_path=cut1_path,
                        news_title=news_title,
                        news_summary=news_summary,
                        director_prompt=prompt_threat
                    )
                    print(f"[DailyPipeline] Shot 1 QA Verdict: {card1.get('verdict')} ({card1.get('overall_score')}/100)")
                    if card1.get("verdict") == "APPROVED":
                        break
                    corrections = card1.get("directorial_corrections") or "Eliminate humanoid locomotion and deepen chiaroscuro lighting."
                    print(f"[DailyPipeline] Shot 1 requires revision: {corrections}")
                    refinement = storyteller_agent.refine_prompt_with_critique(
                        original_prompt=prompt_threat,
                        news_title=news_title,
                        summary=news_summary,
                        directorial_corrections=corrections
                    )
                    prompt_threat = refinement.get("director_prompt", prompt_threat)
            except Exception as e:
                print(f"[DailyPipeline] Shot 1 generation error: {e}")
                break

        # Shot 2: Hardened Resolution Generation with Closed-Loop QA
        cut2_path = None
        for attempt in range(2):
            try:
                print(f"[DailyPipeline] Generating Shot 2 (Resolution, Attempt {attempt + 1})...")
                cut2_path = ltx_video_service.generate_video_clip(
                    prompt=prompt_res,
                    duration_sec=2.0,
                    height=704,
                    width=512,
                    seed=777 + attempt * 77
                )
                if cut2_path and cut2_path.exists():
                    card2 = film_watcher_agent.critique_video(
                        video_path=cut2_path,
                        news_title=news_title,
                        news_summary=news_summary,
                        director_prompt=prompt_res
                    )
                    print(f"[DailyPipeline] Shot 2 QA Verdict: {card2.get('verdict')} ({card2.get('overall_score')}/100)")
                    if card2.get("verdict") == "APPROVED":
                        break
                    corrections = card2.get("directorial_corrections") or "Boost royal blue and amber contrast, smooth tracking motion."
                    print(f"[DailyPipeline] Shot 2 requires revision: {corrections}")
                    refinement = storyteller_agent.refine_prompt_with_critique(
                        original_prompt=prompt_res,
                        news_title=news_title,
                        summary=news_summary,
                        directorial_corrections=corrections
                    )
                    prompt_res = refinement.get("director_prompt", prompt_res)
            except Exception as e:
                print(f"[DailyPipeline] Shot 2 generation error: {e}")
                break

        # Step 5: Composite Final 9:16 Vertical Motion Reel
        print("[DailyPipeline] Step 5: Compositing 2-Shot Narrative Kinetic Reel...")
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        month_dir = config.MEDIA_DIR / datetime.now().strftime("%Y-%m")
        month_dir.mkdir(parents=True, exist_ok=True)
        final_video_path = month_dir / f"daily_ai_reel_{timestamp_str}.mp4"

        # Extract features from campaign
        features_list = [
            f"Audit Mandate: {news_title[:32]}...",
            "Sub-120ms Edge Concurrency",
            "Zero-Downtime Resilience Gate",
            "100% Security & Audit Compliance",
        ]

        # Determine dynamic visual archetype based on news topic
        text_lower = (news_title + " " + news_summary).lower()
        if any(k in text_lower for k in ["audit", "cyber", "attack", "security", "rbi", "breach"]):
            selected_archetype = "incident_investigation"
        elif any(k in text_lower for k in ["cloud", "data centre", "infra", "server", "gpu", "ai"]):
            selected_archetype = "cinematic_editorial"
        else:
            selected_archetype = "kinetic_subtitles"

        if cut1_path and cut2_path and cut1_path.exists() and cut2_path.exists():
            print(f"[DailyPipeline] Assembling Autonomous Contextual Reel ({story_package.get('domain')})...")
            dynamic_kinetic_video_engine.generate_autonomous_contextual_reel(
                output_video_path=final_video_path,
                shot_threat=cut1_path,
                shot_resolution=cut2_path,
                story_package=story_package,
                duration=11.0,
            )
        else:
            fallback_clip = cut1_path or cut2_path
            print(f"[DailyPipeline] Fallback to single continuous reel with: {fallback_clip}")
            dynamic_kinetic_video_engine.generate_kinetic_reel(
                output_video_path=final_video_path,
                ai_clip_path=fallback_clip,
                hook_headline=hook_headline,
                news_title=news_title,
                features_list=features_list,
                archetype=selected_archetype,
                duration=11.0,
            )
        print(f"[DailyPipeline] Final kinetic video reel compiled: {final_video_path} ({final_video_path.stat().st_size} bytes)")

        # Step 5b: Autonomous Contextual Cover & Thumbnail Generation with Film Watcher QA
        print("[DailyPipeline] Step 5b: Generating Contextual Video Covers across 9:16, 1:1, and 16:9...")
        cover_res = dynamic_kinetic_video_engine.generate_catchy_video_covers(
            output_dir=month_dir,
            base_video_path=final_video_path,
            story_package=story_package,
            watcher_agent=film_watcher_agent,
            base_timestamp=1.5
        )
        primary_cover_path = cover_res.get("primary_cover")
        cover_scorecard = cover_res.get("scorecard")

        # Step 6: Upload Final Video and Primary Cover to Streaming CDN
        print("[DailyPipeline] Step 6: Uploading video and contextual cover to streaming CDN...")
        uploaded_video_url = self.uploader.upload_file(str(final_video_path))
        print(f"[DailyPipeline] Streamable CDN URL: {uploaded_video_url}")

        uploaded_cover_url = None
        if primary_cover_path and primary_cover_path.exists():
            uploaded_cover_url = self.uploader.upload_file(str(primary_cover_path))
            print(f"[DailyPipeline] Cover CDN URL: {uploaded_cover_url}")

        # Step 7: Purge Stale Scheduled Posts in Buffer Queue
        print("[DailyPipeline] Step 7: Purging old multi-day posts in Buffer queue...")
        deleted_count = 0
        while True:
            current_queue = buffer_service.get_queue()
            if not current_queue:
                break
            batch_deleted = 0
            for p in current_queue:
                pid = p.get("id")
                if pid:
                    if buffer_service.delete_post(pid):
                        deleted_count += 1
                        batch_deleted += 1
            if batch_deleted == 0:
                break
        print(f"[DailyPipeline] Purged {deleted_count} stale queue posts. Queue is now clean.")

        # Step 8: Schedule Exactly 1 Video Post into Buffer for Today
        print("[DailyPipeline] Step 8: Scheduling single daily video post to Buffer across IG, FB, and LI...")
        dispatch_results = self.publisher.publish_campaign(
            post_text=campaign.linkedin_post,
            instagram_caption=campaign.instagram_caption,
            video_url=uploaded_video_url,
            thumbnail_url=uploaded_cover_url,
            share_mode="addToQueue",
            as_draft=False,
            require_media=True,
        )

        # Step 9: Save Daily State Record
        state_data = {
            "date": today_str,
            "timestamp": datetime.now().isoformat(),
            "news_title": news_title,
            "news_source": news_source,
            "news_url": news_url,
            "ltx_prompt": ltx_prompt,
            "narrative_logline": scene_direction.get("narrative_logline"),
            "film_scorecard": best_scorecard,
            "director_notes": scene_direction.get("director_notes"),
            "top_hook": top_hook_item,
            "ai_clip_path": str(ai_clip_path) if ai_clip_path else None,
            "final_video_file": str(final_video_path),
            "video_url": uploaded_video_url,
            "cover_image_file": str(primary_cover_path) if primary_cover_path else None,
            "cover_image_url": uploaded_cover_url,
            "cover_scorecard": cover_scorecard,
            "channels": ["instagram", "facebook", "linkedin"],
            "dispatched_posts": dispatch_results,
            "status": "scheduled_for_today",
        }

        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state_data, f, indent=2)

        print(f"\n=======================================================")
        print(f" [DailyPipeline] Completed Daily Run for {today_str}!")
        print(f" News Story: {news_title}")
        print(f" CDN Video: {uploaded_video_url}")
        print(f" Channels Dispatched: {len(dispatch_results)}")
        print(f"=======================================================\n")

        return {
            "status": "success",
            "date": today_str,
            "news_title": news_title,
            "video_url": uploaded_video_url,
            "dispatched_posts": dispatch_results,
            "state": state_data,
        }


daily_pipeline_service = DailyPipelineService()
