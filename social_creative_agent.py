"""
Social Creative Agent for Jaanucorp Solutions.
Generates agency-grade commercial marketing campaigns modeled directly
after the user's reference standards:
1. Gold & Black luxury corporate audit posters (AgencyPosterRenderer)
2. Royal Blue 9:16 vertical motion reels with audio (AgencyVideoGenerator)
3. High-conversion copy for Instagram, Facebook, and LinkedIn
4. Direct CDN media streaming & Buffer queue scheduling
"""

import os
import sys
import json
import random
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from app.core import config
from app.services.buffer_service import buffer_service
from social_publisher import BufferPublisher
from media_uploader import MediaUploader
from agency_poster_renderer import agency_poster_renderer
from agency_video_generator import agency_video_generator

# High-converting commercial agency campaigns modeled directly after user references
AGENCY_CREATIVE_CONCEPTS = [
    {
        "id": "free_business_audit",
        "category_tag": "🏆 JAANUCORP // 100% FREE AUDIT",
        "super_title": "GET A",
        "highlight_word": "FREE",
        "main_title": "BUSINESS AUDIT",
        "sub_title": "Discover what's stopping your business from growing online.",
        "badge_text": "100% FREE",
        "badge_sub": "NO HIDDEN CHARGES",
        "badge_ribbon": "LIMITED TIME OFFER!",
        "checklist_tag": "WHAT'S INCLUDED:",
        "checklist_items": [
            {"title": "WEBSITE PERFORMANCE AUDIT", "desc": "Desktop & mobile core web vitals speed"},
            {"title": "SEO HEALTH CHECK", "desc": "Keywords, technical indexing & backlinks"},
            {"title": "GOOGLE BUSINESS PROFILE", "desc": "Local search optimization & trust ranking"},
            {"title": "SOCIAL MEDIA ANALYSIS", "desc": "Engagement & conversion funnel diagnosis"},
            {"title": "COMPETITOR INSIGHTS", "desc": "Identify untapped digital revenue gaps"},
            {"title": "DIGITAL GROWTH ROADMAP", "desc": "Step-by-step technical scaling strategy"},
        ],
        "cta_title": "BOOK YOUR FREE AUDIT",
        "cta_script": "Today!",
        "cta_btn": "LET'S GROW YOUR BUSINESS",
        # Video Reel Specs
        "video_hook": "Need A Website That Stands Out?",
        "video_features_head": "Great design captures attention.",
        "video_features_list": [
            "Sub-120ms Edge Latency",
            "Mobile-First Responsive UX",
            "Built-In SEO & Conversion Engine",
            "Zero-Downtime Blue/Green Cloud",
        ],
        "video_diff_head": "Your Competitors Have Websites.",
        "video_diff_badge": "You need a growth engine",
        "video_cta_head": "Ready to build a website designed to grow your business?",
        "video_cta_btn": "Let's create it.",
        # Copywriting
        "instagram_caption": """GET A 100% FREE BUSINESS AUDIT 🚀\n\nIs your website actually driving revenue, or is it silently losing customers?\n\nMost businesses in India struggle with:\n❌ Slow mobile loading times (>3.5s)\n❌ Poor Google search ranking & missing technical SEO\n❌ Cluttered checkout flows that cause cart drop-offs\n❌ Zero actionable analytics on user drop-offs\n\nAt Jaanucorp, we engineer high-performance digital engines built to scale.\n\nHere is what is included in your 100% FREE audit:\n✅ Website Core Web Vitals Performance\n✅ SEO Health & Keyword Rank Assessment\n✅ Google Business Profile Optimization\n✅ Competitor Benchmarking & Untapped Growth Gaps\n✅ Complete Step-by-Step Technical Scaling Roadmap\n\n🎁 100% Free. No hidden fees. Limited availability this month.\n\n📲 Call us now: +91 82201 17590\n🌐 Visit: www.jaanucorp.com\n\nDrop a comment \"AUDIT\" or tap the link in bio to book your free session today!\n\n#Jaanucorp #BusinessGrowth #WebsiteAudit #DigitalTransformation #WebDevelopment #SEOIndia #HighPerformanceWeb""",
        "linkedin_post": """Most business websites are treated like digital brochures. In 2026, a website that does not systematically convert traffic into revenue is an expensive liability.\n\nAcross high-concurrency markets in India, customer acquisition costs continue to rise. If your digital touchpoint takes longer than 2 seconds to load on mobile, up to 53% of incoming visitors bounce before seeing your value proposition.\n\nAt Jaanucorp Corporate Solutions, we engineer platforms designed for conversion, speed, and architectural resilience.\n\nWe are currently offering a complimentary, comprehensive 100% FREE Business Audit covering:\n\n1. Technical Core Web Vitals & Server Latency Benchmarking\n2. Search Engine Indexing, Schema Markup, and Keyword Authority\n3. Local Pack Google Business Optimization\n4. Digital Conversion Funnel & Friction Analysis\n5. Competitor Technical Benchmarking & Growth Opportunities\n\nNo hidden charges. You receive a direct, actionable technical audit report prepared by our engineering and digital strategy team.\n\n📞 Direct Consultation: +91 82201 17590\n🌐 Learn more: www.jaanucorp.com\n\nReach out directly or comment below to claim your organization's audit.""",
    },
    {
        "id": "cloud_scale_audit",
        "category_tag": "⚡ CLOUD ARCHITECTURE // ZERO DOWNTIME",
        "super_title": "ENTERPRISE",
        "highlight_word": "ZERO",
        "main_title": "DOWNTIME SCALE",
        "sub_title": "Handle 100K concurrent users without AWS panic or checkout drop-offs.",
        "badge_text": "SUB-120MS",
        "badge_sub": "GUARANTEED LATENCY",
        "badge_ribbon": "ENTERPRISE GRADE ARCHITECTURE",
        "checklist_tag": "CORE CAPABILITIES:",
        "checklist_items": [
            {"title": "SUB-120MS EDGE LATENCY", "desc": "Multi-region CDN caching & distributed compute"},
            {"title": "TRANSACTION IDEMPOTENCY", "desc": "Zero double-charges during network spikes"},
            {"title": "CIRCUIT BREAKER RESILIENCE", "desc": "Prevent downstream partner timeout cascades"},
            {"title": "AUTO-SCALING WORKER POOLS", "desc": "Smooth absorption of burst traffic spikes"},
            {"title": "BLUE/GREEN SAFE DEPLOYS", "desc": "Deploy anytime without interrupting live users"},
            {"title": "DISASTER RECOVERY FAILOVER", "desc": "Automated sub-second health-checked routing"},
        ],
        "cta_title": "SCALE YOUR SYSTEM",
        "cta_script": "Reliably!",
        "cta_btn": "EXPLORE CLOUD ARCHITECTURE",
        # Video Reel Specs
        "video_hook": "Losing Customers To Slow Page Loads?",
        "video_features_head": "Every 100ms delay costs 7% conversion.",
        "video_features_list": [
            "Sub-120ms Edge Response",
            "Zero Checkout Latency",
            "Automated Traffic Failover",
            "100% High-Concurrency Uptime",
        ],
        "video_diff_head": "Standard Hosting Crashes Under Spikes.",
        "video_diff_badge": "Jaanucorp Autoscales Instantly",
        "video_cta_head": "Ready for cloud architecture that never fails under load?",
        "video_cta_btn": "Get Scaled Today",
        # Copywriting
        "instagram_caption": """When flash sales or viral campaigns hit, does your infrastructure hold up—or does your checkout throw 502 Bad Gateway errors? ⚡\n\nIn India's fast-moving market, customers won't wait for a slow backend to load. If your payment or cart latency spikes past 300ms, abandonment skyrockets.\n\nAt Jaanucorp, we architect high-concurrency systems built for real-world traffic:\n🛡️ Sub-120ms edge caching across Indian nodes\n🛡️ Strict connection pooling that prevents database lockups\n🛡️ Zero-downtime blue/green deployment pipelines\n🛡️ Idempotent payment webhook workers that never drop orders\n\nStop paying astronomical cloud bills for unoptimized servers. Get architecture engineered to scale efficiently.\n\n📲 Talk to our lead architects: +91 82201 17590\n🌐 Visit: www.jaanucorp.com\n\n#CloudEngineering #ScalableArchitecture #DevOps #BackendEngineering #AWSCloud #ZeroDowntime #Jaanucorp""",
        "linkedin_post": """Building for scale in India requires a fundamentally different engineering mindset. Traffic spikes are not gentle curves—they are instant surges driven by viral media, UPI payment windows, and festival campaigns.\n\nWhen systems degrade under load, the root cause is rarely the programming language. In 90% of production post-mortems, failures trace back to three architectural bottlenecks:\n\n1. Database Connection Starvation: Unbounded microservice queries overwhelming PostgreSQL connections.\n2. Cascading Webhook Timeouts: Downstream payment gateways failing to acknowledge within 500ms, causing worker thread exhaustion.\n3. Lack of Circuit Breakers: A single degraded microservice taking down the entire API gateway.\n\nJaanucorp Corporate Solutions specializes in modernizing legacy monolithic infrastructure into high-throughput, low-latency architectures with verified 99.99% uptime SLAs.\n\nIf your organization is preparing for next-quarter scale, let's schedule an architectural review.\n\n📞 Corporate Desk: +91 82201 17590\n🌐 www.jaanucorp.com""",
    },
    {
        "id": "turn_visitors_customers",
        "category_tag": "📈 CONVERSION ENGINE // REVENUE LIFT",
        "super_title": "MAXIMIZE",
        "highlight_word": "340%",
        "main_title": "REVENUE GROWTH",
        "sub_title": "Turn cold visitors into paying enterprise clients with engineered funnels.",
        "badge_text": "340% LIFT",
        "badge_sub": "IN ORGANIC LEADS",
        "badge_ribbon": "PROVEN REVENUE FORMULA",
        "checklist_tag": "GROWTH ACCELERATORS:",
        "checklist_items": [
            {"title": "FRICTIONLESS 1-TAP UX", "desc": "Streamlined checkout & lead generation paths"},
            {"title": "HIGH-INTENT SEO RANKING", "desc": "Capture buyers ready to make purchasing decisions"},
            {"title": "LOCAL PACK AUTHORITY", "desc": "Dominant Google Business top-3 map visibility"},
            {"title": "TRUST & SOCIAL PROOF GATES", "desc": "Strategic testimonials and credential badges"},
            {"title": "REVENUE LEAKAGE AUDIT", "desc": "Identify and patch drop-offs in your sales funnel"},
            {"title": "CONVERSION RATE OPTIMIZATION", "desc": "Scientific A/B testing framework that lifts sales"},
        ],
        "cta_title": "ACCELERATE YOUR REVENUE",
        "cta_script": "Now!",
        "cta_btn": "LET'S GROW YOUR BUSINESS",
        # Video Reel Specs
        "video_hook": "Traffic Increasing But Sales Stagnant?",
        "video_features_head": "Pretty designs don't sell. Engineered funnels do.",
        "video_features_list": [
            "+340% Organic Lead Lift",
            "Frictionless 1-Tap Conversion",
            "Top-Tier Google Map Pack Rank",
            "Engineered Buyer Psychology",
        ],
        "video_diff_head": "Your Competitors Rely On Generic Templates.",
        "video_diff_badge": "You need a conversion machine",
        "video_cta_head": "Ready to build a website designed to grow your business?",
        "video_cta_btn": "Let's create it.",
        # Copywriting
        "instagram_caption": """Are you spending money on marketing, getting visitors to your website, but hearing crickets in your inbox? 📉\n\nHere is the uncomfortable truth: having a website is no longer enough. Your website must be a 24/7 sales engine.\n\nIf your layout isn't guiding visitors directly toward booking or purchasing within the first 5 seconds, they click back to Google and hire your competitor.\n\nHow Jaanucorp transforms underperforming websites:\n✨ High-intent conversion hierarchy that speaks directly to buyer pain points\n✨ Lightning-fast load times that rank at the top of Google\n✨ Strategic trust signals and credentials that eliminate buyer hesitation\n✨ 1-tap WhatsApp and call integration for immediate lead capture\n\nStop letting potential revenue slip away. Let's build your growth engine.\n\n📲 Call us today: +91 82201 17590\n🌐 Website: www.jaanucorp.com\n\n#WebsiteRedesign #ConversionRateOptimization #LeadGeneration #DigitalMarketing #BusinessGrowth #Jaanucorp #CRO""",
        "linkedin_post": """Traffic is vanity. Conversion is sanity. Revenue is reality.\n\nToo many leadership teams focus exclusively on increasing inbound ad spend while neglecting the conversion efficiency of their primary digital asset.\n\nIf you double your traffic at a 1% conversion rate, your acquisition cost remains constant. If you optimize your platform architecture and value messaging to convert at 3%, you triple your business without spending an extra rupee on ads.\n\nAt Jaanucorp Corporate Solutions, our digital strategy centers on conversion rate engineering:\n\n- Reducing cognitive load on key landing pages\n- Eliminating multi-step form friction for executive buyers\n- Implementing structured schema so search engines index high-intent service keywords\n- Engineering mobile responsiveness for seamless decision-making\n\nYour digital presence should be your highest-performing business development asset.\n\nConnect with our team to discuss how we can partner to accelerate your inbound pipeline.\n\n📞 Inquiries: +91 82201 17590\n🌐 www.jaanucorp.com""",
    },
]


class SocialCreativeAgent:
    def __init__(self):
        self.concepts = AGENCY_CREATIVE_CONCEPTS
        self.output_dir = config.OUTPUT_DIR
        self.media_dir = config.MEDIA_DIR
        self.uploader = MediaUploader()
        self.publisher = BufferPublisher()
        self.poster_renderer = agency_poster_renderer
        self.video_generator = agency_video_generator

    def get_fresh_creative_ideas(self) -> List[Dict[str, Any]]:
        """Returns the library of high-converting agency marketing concepts."""
        return self.concepts

    def generate_single_campaign(
        self,
        concept_id: Optional[str] = None,
        format_override: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Builds a complete publication-grade campaign matching the user's reference standards:
        - 1080x1350 Gold & Black Agency Audit Poster (+ Square + Landscape pack)
        - 720x1280 Royal Blue 9:16 Video Reel with audio track
        - Full platform captions for Instagram, Facebook, and LinkedIn
        """
        # 1. Resolve Concept
        concept = None
        if concept_id:
            concept = next((c for c in self.concepts if c["id"] == concept_id), None)
        if not concept:
            concept = random.choice(self.concepts)

        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = f"{concept['id']}_{timestamp_str}"

        print(f"\n[CreativeAgent] Generating Campaign for Concept: '{concept['id']}'...")

        # 2. Render Full Multi-Aspect Commercial Poster Pack (Gold & Black Luxury Standard)
        print("[CreativeAgent] Rendering Gold & Black Agency Poster Pack (Portrait, Square, Landscape)...")
        card_pack = self.poster_renderer.generate_poster_pack(
            base_name=base_name,
            super_title=concept["super_title"],
            highlight_word=concept["highlight_word"],
            main_title=concept["main_title"],
            sub_title=concept["sub_title"],
            badge_text=concept["badge_text"],
            badge_sub=concept["badge_sub"],
            badge_ribbon=concept["badge_ribbon"],
            checklist_tag=concept["checklist_tag"],
            checklist_items=concept["checklist_items"],
            cta_title=concept["cta_title"],
            cta_script=concept["cta_script"],
            cta_btn=concept["cta_btn"],
        )

        # 3. Render 9:16 Vertical Motion Reel with Audio (Matching Reference Video Standard)
        print("[CreativeAgent] Rendering Royal Blue 9:16 Motion Reel with Audio Track...")
        video_path = self.video_generator.generate_agency_reel(
            hook_text=concept["video_hook"],
            features_head=concept["video_features_head"],
            features_list=concept["video_features_list"],
            diff_head=concept["video_diff_head"],
            diff_badge=concept["video_diff_badge"],
            cta_head=concept["video_cta_head"],
            cta_button=concept["video_cta_btn"],
        )

        generated_media = [video_path] + list(card_pack.values())

        # 4. Assemble Complete Campaign
        campaign_file = self.output_dir / f"campaign_creative_{timestamp_str}.json"
        campaign_dict = {
            "id": f"campaign_creative_{timestamp_str}",
            "concept_id": concept["id"],
            "title": concept["main_title"],
            "category_tag": concept["category_tag"],
            "format": format_override or "hybrid",
            "super_title": concept["super_title"],
            "highlight_word": concept["highlight_word"],
            "main_title": concept["main_title"],
            "sub_title": concept["sub_title"],
            "instagram_caption": concept["instagram_caption"],
            "linkedin_post": concept["linkedin_post"],
            "channels": ["instagram", "facebook", "linkedin"],
            "media_files": generated_media,
            "media_pack": card_pack,
            "video_file": video_path,
            "created_at": datetime.now().isoformat(),
            "timestamp": datetime.now().timestamp(),
        }

        with open(campaign_file, "w", encoding="utf-8") as f:
            json.dump(campaign_dict, f, indent=2)

        print(f"[CreativeAgent] Campaign written to {campaign_file.name}")
        return campaign_dict

    def replace_buffer_queue(self, num_posts: int = 3) -> Dict[str, Any]:
        """
        Replaces the Buffer queue:
        1. Deletes all scheduled posts currently in Buffer queue
        2. Generates brand new agency campaigns matching reference standards
        3. Uploads verified media to streaming CDN
        4. Schedules each post into Buffer across connected channels
        """
        print("[CreativeAgent] Step 1: Querying existing scheduled posts in Buffer...")
        current_queue = buffer_service.get_queue()
        deleted_ids = []
        for p in current_queue:
            pid = p.get("id")
            if pid:
                success = buffer_service.delete_post(pid)
                if success:
                    deleted_ids.append(pid)
                    print(f"[CreativeAgent] Deleted scheduled post: {pid}")

        print(f"[CreativeAgent] Purged {len(deleted_ids)} old scheduled posts from Buffer queue.")

        # Pick distinct concepts
        available_concepts = list(self.concepts)
        selected_concepts = available_concepts[:num_posts]

        dispatched_posts = []

        print(f"[CreativeAgent] Step 2: Generating and scheduling {len(selected_concepts)} fresh creative posts...")
        for idx, concept in enumerate(selected_concepts):
            print(f"\n=======================================================")
            print(f" Processing Agency Post {idx + 1}/{len(selected_concepts)}: {concept['id']}")
            print(f"=======================================================")
            campaign = self.generate_single_campaign(concept_id=concept["id"])

            video_file = campaign.get("video_file")
            card_pack = campaign.get("media_pack", {})

            # 1. Upload video reel to CDN
            uploaded_video_url = None
            if video_file and os.path.exists(video_file):
                print(f"[CreativeAgent] Uploading agency reel {Path(video_file).name}...")
                uploaded_video_url = self.uploader.upload_file(video_file)
                print(f"[CreativeAgent] Video CDN URL: {uploaded_video_url}")

            # 2. Upload image poster pack to CDN
            uploaded_media_pack = {}
            for aspect, path_str in card_pack.items():
                if os.path.exists(path_str):
                    u = self.uploader.upload_file(path_str)
                    if u:
                        uploaded_media_pack[aspect] = u
                        print(f"[CreativeAgent] Image ({aspect}) CDN URL: {u}")

            # Ensure all aspect ratios are populated
            first_u = next(iter(uploaded_media_pack.values()), None)
            if first_u:
                for asp in ["portrait", "square", "landscape"]:
                    if asp not in uploaded_media_pack:
                        uploaded_media_pack[asp] = first_u

            # Alternate formatting across queue slots:
            # Post 1: Video Reel (9:16 vertical motion reel)
            # Post 2: Gold & Black Commercial Poster (1080x1350 portrait)
            # Post 3: Video Reel (9:16 vertical motion reel)
            is_video_post = (idx % 2 == 0)

            print(f"[CreativeAgent] Dispatching campaign to Buffer (Format: {'Video Reel' if is_video_post else 'Gold & Black Poster'})...")
            results = self.publisher.publish_campaign(
                post_text=campaign["linkedin_post"],
                instagram_caption=campaign["instagram_caption"],
                video_url=uploaded_video_url if is_video_post else None,
                media_pack=uploaded_media_pack,
                image_url=uploaded_media_pack.get("portrait") if not is_video_post else None,
                share_mode="addToQueue",
                as_draft=False,
                require_media=True,
            )

            dispatched_posts.append({
                "concept": concept["id"],
                "headline": concept["main_title"],
                "format": "video" if is_video_post else "poster",
                "video_url": uploaded_video_url,
                "media_pack": uploaded_media_pack,
                "results": results,
            })

            # Small pause between uploads to be polite to APIs
            time.sleep(2)

        print(f"\n[CreativeAgent] Finished replacing queue. Scheduled {len(dispatched_posts)} fresh creative campaigns.")
        return {
            "status": "success",
            "deleted_count": len(deleted_ids),
            "deleted_ids": deleted_ids,
            "scheduled_count": len(dispatched_posts),
            "posts": dispatched_posts,
        }


# Singleton
creative_agent = SocialCreativeAgent()

if __name__ == "__main__":
    print("Testing SocialCreativeAgent campaign generation...")
    camp = creative_agent.generate_single_campaign()
    print("Campaign generated:", camp["id"])
