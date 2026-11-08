"""
Pipeline Router: Live Indian Tech News Radar, Instagram Agent Scoring & Video/Image Generation.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
import json
from pathlib import Path

from app.services.schedule_service import ScheduleService
from app.services.video_service import VideoMemeService
from app.core import config
from trend_listener import IndianDevTrendListener
from hook_engine import HookEngine
from media_generator import ContentMediaGenerator
from instagram_engine import get_instagram_optimizer
from social_creative_agent import creative_agent
from app.services.daily_pipeline_service import daily_pipeline_service

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])
schedule_service = ScheduleService()
video_meme_service = VideoMemeService()


class CadenceUpdateRequest(BaseModel):
    cadence_mode: str  # "video_heavy", "alternating", "video_only", "image_only"


class GenerateRequest(BaseModel):
    format: Optional[str] = "auto"  # "auto", "video", "image"
    topic_hint: Optional[str] = None
    news_source: Optional[str] = None
    news_url: Optional[str] = None
    headline_hook: Optional[str] = None


@router.get("/news")
def get_live_news(days: int = Query(default=4, ge=1, le=14)):
    """
    Scrapes live Indian tech, startup, and commerce news
    (Medianama, Inc42, YourStory, ET Tech, Livemint) using IndianDevTrendListener.
    """
    try:
        listener = IndianDevTrendListener(max_age_days=days)
        trends = listener.discover_trends(top_n=6)
        news_items = [t.to_dict() for t in trends]
        return {
            "status": "success",
            "count": len(news_items),
            "news": news_items
        }
    except Exception as e:
        print(f"[Pipeline API] Error fetching news: {e}")
        return {
            "status": "error",
            "message": str(e),
            "news": []
        }


@router.get("/schedule")
def get_schedule():
    """Returns today's mode and next 7-day projection."""
    today_status = schedule_service.get_today_mode()
    projection = schedule_service.get_weekly_projection()
    cfg = schedule_service.load_config()

    return {
        "status": "success",
        "today": today_status,
        "config": cfg,
        "projection": projection
    }


@router.post("/cadence")
def update_cadence(req: CadenceUpdateRequest):
    """Updates posting cadence (e.g. video_heavy, alternating, video_only)."""
    try:
        updated_cfg = schedule_service.set_cadence_mode(req.cadence_mode)
        return {
            "status": "success",
            "message": f"Posting cadence updated to '{req.cadence_mode}'",
            "today": schedule_service.get_today_mode(),
            "config": updated_cfg
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/generate")
def generate_campaign(req: GenerateRequest):
    """
    Executes Full Autonomous Pipeline:
    1. Scrapes Live Indian Tech News Radar (or uses specified topic)
    2. Instagram Agents: Classifies into 26 formulas, scores (0-100), humanizes text, and lints captions
    3. Composites Media: Funny Dev Video Meme Reel (H.264+AAC) or Swiss Card Pack
    4. Saves 30-Day Retained Bundle to output/ and media/
    """
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    month_str = datetime.now().strftime("%Y-%m")
    target_month_dir = config.MEDIA_DIR / month_str
    target_month_dir.mkdir(parents=True, exist_ok=True)

    # 1. Resolve Trend Dossier (Live News Search vs Custom Input)
    trend_dossier = None
    if req.topic_hint and req.topic_hint.strip():
        # Custom topic provided by user
        trend_dossier = {
            "title": req.topic_hint.strip(),
            "summary": f"Targeted studio briefing on {req.topic_hint.strip()}",
            "source": req.news_source or "Jaanucorp Engineering Radar",
            "url": req.news_url or "https://jaanucorp.com",
            "published": "On-Demand Radar",
            "trend_score": 85.0,
            "client_persona": "Startup Founders & Technical Decision Makers",
            "detected_problems": ["scalability", "production reliability"],
            "detected_solutions": ["high-concurrency web engine", "UI/UX optimization"],
            "detected_india_signals": ["Indian mobile concurrency"],
            "hook_angle_hint": "Problem & Engineering Architecture Solution",
        }
    else:
        # Search live Indian Tech Radar
        try:
            listener = IndianDevTrendListener(max_age_days=4)
            trends = listener.discover_trends(top_n=3)
            if trends:
                trend_dossier = trends[0].to_dict()
        except Exception as e:
            print(f"[Pipeline API] News listener exception: {e}")

    # Fallback to Guaranteed Daily Problem Vault if no live news
    if not trend_dossier:
        trend_dossier = {
            "title": "Technical UPI Payment Declines and Checkout Latency Spikes in India",
            "summary": "Analysis of high-scale Indian payment routing: why standard checkouts timeout during bank latency spikes, and how multi-PSP dynamic routing recovers 64% of dropped buyers.",
            "source": "Jaanucorp Problem Vault",
            "url": "https://jaanucorp.com/insights/upi-failover",
            "published": "Daily Studio Briefing",
            "trend_score": 98.0,
            "client_persona": "FinTech & E-Commerce Product Leaders",
            "detected_problems": ["UPI timeout", "payment drop-off", "latency spikes"],
            "detected_solutions": ["multi-gateway dynamic routing", "circuit breaker"],
            "detected_india_signals": ["Tier-2 4G latency", "UPI intent sheet"],
            "hook_angle_hint": "Multi-Gateway Dynamic Routing & Failover",
        }

    # 2. Instagram Agent Scoring & Copywriting Engine
    engine = HookEngine()
    campaign = engine.generate_campaign(trend_dossier)

    # Extract Instagram Agent Scored Hooks & Top Hook
    scored_hooks = campaign.scored_hooks
    top_hook_item = scored_hooks[0] if scored_hooks else {
        "hook": campaign.topic_title,
        "overall_score": 80.0,
        "verdict": "STRONG",
        "formula": "Nobody Tells You",
        "on_screen_suggestion": "YOUR FIRST 30 WILL FLOP"
    }

    # 3. Determine Format (Auto Cadence vs Override)
    today_info = schedule_service.get_today_mode()
    selected_format = req.format if req.format in ["video", "image"] else today_info["format"]

    generated_media_files = []
    mode_used = ""

    if selected_format == "video":
        headline = req.headline_hook or top_hook_item["hook"]
        try:
            video_rel_path = video_meme_service.generate_meme_reel(
                headline_hook=headline,
                subtitle=f"{trend_dossier['source']} ({trend_dossier['published']})",
            )
            generated_media_files.append(video_rel_path)
            mode_used = "Funny Dev Video Meme Reel 🎬"
        except Exception as e:
            print(f"[-] Video meme generation error: {e}, falling back to image pack")
            selected_format = "image"

    if selected_format == "image":
        media_gen = ContentMediaGenerator(media_root="media")
        pack = media_gen.generate_platform_pack(campaign.to_dict())
        generated_media_files.extend(list(pack.values()))
        mode_used = "Swiss Architecture Platform Card Pack 🖼️"

    # Also render Swiss cards for multi-network cross-posting if video was selected
    if selected_format == "video":
        try:
            media_gen = ContentMediaGenerator(media_root="media")
            pack = media_gen.generate_platform_pack(campaign.to_dict())
            generated_media_files.extend(list(pack.values()))
        except Exception as e:
            print(f"[-] Supplementary card generation note: {e}")

    # 4. Save Complete Campaign Bundle in output/ for 30-Day Tracking
    campaign_file = config.OUTPUT_DIR / f"campaign_{timestamp_str}.json"
    campaign_dict = {
        "id": f"campaign_{timestamp_str}",
        "title": campaign.topic_title,
        "format": selected_format,
        "mode_used": mode_used,
        "news_source": {
            "title": trend_dossier.get("title"),
            "source": trend_dossier.get("source"),
            "published": trend_dossier.get("published"),
            "url": trend_dossier.get("url"),
            "trend_score": trend_dossier.get("trend_score"),
        },
        "target_client": campaign.target_client,
        "capabilities": campaign.capabilities.summary(),
        "top_hook": top_hook_item,
        "scored_hooks": scored_hooks,
        "humanize_report": campaign.humanize_report,
        "instagram_caption": campaign.instagram_caption,
        "linkedin_post": campaign.linkedin_post,
        "twitter_thread": campaign.twitter_thread,
        "channels": ["instagram", "facebook", "linkedin"],
        "media_files": generated_media_files,
        "created_at": datetime.now().isoformat(),
        "timestamp": datetime.now().timestamp(),
    }

    with open(campaign_file, "w", encoding="utf-8") as f:
        json.dump(campaign_dict, f, indent=2)

    return {
        "status": "success",
        "format": selected_format,
        "mode_used": mode_used,
        "campaign_file": campaign_file.name,
        "news_source": campaign_dict["news_source"],
        "top_hook": top_hook_item,
        "scored_hooks": scored_hooks,
        "instagram_caption": campaign.instagram_caption,
        "linkedin_post": campaign.linkedin_post,
        "media_files": generated_media_files,
    }


class HookScoreTestRequest(BaseModel):
    hook: str


@router.post("/score-hook")
def score_single_hook(req: HookScoreTestRequest):
    """Instagram Agent: Scores a hook against 26 formulas and 5 ranking factors."""
    opt = get_instagram_optimizer()
    results = opt.score_and_rank_hooks([req.hook])
    return {
        "status": "success",
        "result": results[0] if results else {}
    }


class HumanizeTestRequest(BaseModel):
    text: str


@router.post("/humanize")
def test_humanize(req: HumanizeTestRequest):
    """Instagram Agent: Runs the 3-pass Anti-AI filter to purge machine buzzwords."""
    opt = get_instagram_optimizer()
    clean_text, audit = opt.humanize(req.text)
    return {
        "status": "success",
        "clean_text": clean_text,
        "audit": audit
    }


@router.get("/creative-concepts")
def get_creative_concepts():
    """Returns curated viral developer humor & social architecture concepts."""
    return {
        "status": "success",
        "concepts": creative_agent.get_fresh_creative_ideas()
    }


class ReplaceQueueRequest(BaseModel):
    num_posts: Optional[int] = 3


@router.post("/creative-replace-queue")
def creative_replace_queue(req: Optional[ReplaceQueueRequest] = None):
    """
    Autonomous Social Media Content Agent:
    1. Purges repetitive/stale posts currently in Buffer queue
    2. References viral developer internet culture & tech realities
    3. Generates fresh, varied Video Meme Reels (different clips & styles)
    4. Generates high-aesthetic cards (Tweet Mockup, macOS Terminal, Split Card, Bento)
    5. Schedules fresh campaigns to Buffer across Instagram, Facebook, and LinkedIn
    """
    n = req.num_posts if req and req.num_posts else 3
    result = creative_agent.replace_buffer_queue(num_posts=n)
    return result


class DailyRunRequest(BaseModel):
    force: Optional[bool] = False


@router.get("/daily-status")
def get_daily_status():
    """Returns today's execution status: whether today's post ran, news story used, and video URL."""
    return daily_pipeline_service.get_status()


@router.post("/daily-run")
def trigger_daily_run(req: Optional[DailyRunRequest] = None):
    """
    Executes the strict Daily News-Driven AI Video Pipeline:
    1. Scrapes today's live Indian tech news
    2. Crafts an appropriate visual prompt for open-source LTX-Video
    3. Generates 3D AI video clip via LTX-Video
    4. Composites 9:16 vertical motion reel with kinetic typography & audio
    5. Schedules strictly 1 post for today across Instagram, Facebook, and LinkedIn
    """
    force = req.force if req else False
    return daily_pipeline_service.execute_daily_run(force=force)


