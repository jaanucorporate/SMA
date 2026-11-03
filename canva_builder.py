"""
Stage 3: Canva Asset Generator & Carousel Builder.
Packages the Hook Engine's output into a clean, minimalist 5-slide presentation format
ready for the Canva MCP Server and Canva Connect API.
"""

import sys
import os
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


class CanvaCarouselBuilder:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def prepare_canva_presentation_payload(self, campaign_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Converts the Hook Engine campaign into Canva's create-design schema:
        format: 'Presentation'
        outline: { sections: [...] }
        """
        topic_title = campaign_data.get("topic_title", "Technical Architecture Overview")
        target_client = campaign_data.get("target_client", "Indian Startup Founders & CTOs")
        caps = campaign_data.get("capabilities", {})
        hooks = campaign_data.get("hooks", [])
        blueprint = campaign_data.get("canva_carousel_blueprint", {})

        # Primary hook text
        hook_headline = hooks[0]["hook"] if hooks else topic_title

        brief = (
            f"Create a 5-slide mobile-first, high-contrast engineering carousel presentation. "
            f"Optimized for smartphone screens (LinkedIn & Instagram feeds). "
            f"Visual Style: Ultra-clean Swiss typography, dark high-contrast theme (dark slate #0B0F19 background with crisp white #FFFFFF text). "
            f"Typography: Large, bold, highly legible text (minimum 44pt for titles, 24pt for key takeaways). "
            f"Format: Minimalist layout with maximum 20 words per slide so text remains razor-sharp and easily readable on a 6-inch mobile phone. "
            f"Strictly avoid crowded multi-box flowcharts or tiny diagrams. "
            f"Target Audience: {target_client}. "
            f"Subject: {topic_title}."
        )

        outline_sections = [
            {
                "title": blueprint.get("slide_1_hook_title", topic_title[:45]),
                "description": blueprint.get("slide_1_subtitle", "Why Standard Architectures Fail in India & The Engineering Solution"),
            },
            {
                "title": "The Root Cause",
                "description": blueprint.get("slide_2_problem", "The acute operational bottleneck breakdown."),
            },
            {
                "title": "Pillar 1: Web Engine & Architecture",
                "description": blueprint.get("slide_3_web_engine", "Scalable backend systems and failover routing."),
            },
            {
                "title": "Pillars 2 & 3: UI/UX & Technical SEO",
                "description": blueprint.get("slide_4_seo_and_design", "Mobile-first ergonomic design and Core Web Vitals optimization."),
            },
            {
                "title": "Engineering Architecture Review",
                "description": blueprint.get("slide_5_cta", "Architected by our software development studio. Inquiries welcome for engineering reviews."),
            },
        ]

        payload = {
            "brief": brief,
            "format": "Presentation",
            "outline": {"sections": outline_sections},
            "user_intent": f"Create 5-slide technical carousel presentation in Canva for {topic_title[:60]}",
        }

        return payload

    def save_campaign_bundle(self, campaign_data: Dict[str, Any], canva_payload: Dict[str, Any], design_url: Optional[str] = None) -> str:
        """Saves the complete campaign package locally for publishing and record keeping."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"campaign_{timestamp}.json"
        filepath = os.path.join(self.output_dir, filename)

        bundle = {
            "generated_at": datetime.now().isoformat(),
            "campaign": campaign_data,
            "canva_payload": canva_payload,
            "canva_design_url": design_url or "Pending creation via Canva MCP",
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(bundle, f, indent=2, ensure_ascii=False)

        return filepath


if __name__ == "__main__":
    from trend_listener import IndianDevTrendListener
    from hook_engine import HookEngine

    print("Executing End-to-End Test: Trend Listener -> Hook Engine -> Canva Carousel Payload...")

    # 1. Discover Trend
    listener = IndianDevTrendListener(max_age_days=4)
    trends = listener.discover_trends(top_n=1)
    if not trends:
        print("No trends found.")
        sys.exit(0)

    # 2. Generate Hook & Campaign
    engine = HookEngine()
    campaign = engine.generate_campaign(trends[0].to_dict())

    # 3. Build Canva Payload
    builder = CanvaCarouselBuilder()
    canva_payload = builder.prepare_canva_presentation_payload(campaign.to_dict())

    # 4. Save Bundle
    saved_path = builder.save_campaign_bundle(campaign.to_dict(), canva_payload)

    print("\n" + "=" * 78)
    print(f" CAMPAIGN BUNDLE SUCCESSFULLY GENERATED AND SAVED TO:")
    print(f" {saved_path}")
    print("=" * 78)
    print("\n[Canva Presentation Outline Preview]:")
    for idx, sec in enumerate(canva_payload["outline"]["sections"], 1):
        print(f"  Slide {idx}: {sec['title']}")
        print(f"           {sec['description'][:90]}...")
