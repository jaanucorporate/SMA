"""
Anti-Cliché Hook & Copywriting Engine for a Software Development Studio.
Translates real Indian tech/market bottlenecks into high-converting social posts,
intelligently weaving in Technical SEO, Web Engine Architecture, and UI/UX Product Design.

Strictly avoids emoji spam, cartoonish icons, hashtag stuffing, and generic AI markers.
"""

import os
import sys
import json
import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from dotenv import load_dotenv

from instagram_engine import get_instagram_optimizer

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

load_dotenv()


@dataclass
class StudioCapabilities:
    include_seo: bool = False
    include_web_engine: bool = False
    include_design: bool = False
    seo_rationale: str = ""
    web_engine_rationale: str = ""
    design_rationale: str = ""

    def summary(self) -> str:
        active = []
        if self.include_web_engine:
            active.append(f"[Web Engine: {self.web_engine_rationale}]")
        if self.include_seo:
            active.append(f"[SEO: {self.seo_rationale}]")
        if self.include_design:
            active.append(f"[UI/UX Design: {self.design_rationale}]")
        return " | ".join(active) if active else "[Full-Stack Engineering]"


@dataclass
class GeneratedCampaign:
    topic_title: str
    target_client: str
    capabilities: StudioCapabilities
    hooks: List[Dict[str, str]]
    linkedin_post: str
    twitter_thread: List[str]
    canva_carousel_blueprint: Dict[str, any]
    video_context_blueprint: Optional[Dict[str, str]] = None
    instagram_caption: str = ""
    scored_hooks: List[Dict[str, Any]] = field(default_factory=list)
    humanize_report: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "topic_title": self.topic_title,
            "target_client": self.target_client,
            "capabilities": {
                "seo": self.capabilities.include_seo,
                "web_engine": self.capabilities.include_web_engine,
                "design": self.capabilities.include_design,
                "summary": self.capabilities.summary(),
            },
            "hooks": self.hooks,
            "scored_hooks": self.scored_hooks,
            "linkedin_post": self.linkedin_post,
            "instagram_caption": self.instagram_caption,
            "twitter_thread": self.twitter_thread,
            "canva_carousel_blueprint": self.canva_carousel_blueprint,
            "video_context_blueprint": self.video_context_blueprint or {},
            "humanize_report": self.humanize_report,
        }


class HookEngine:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = None

        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[HookEngine] Note: Gemini SDK init skipped ({e}). Running in deterministic studio mode.")

    def analyze_capabilities_needed(self, title: str, summary: str, hook_angle: str) -> StudioCapabilities:
        """
        Determines when Technical SEO, Web Engine Architecture, and UI/UX Design
        should be integrated based on the real problem context.
        """
        text = f"{title.lower()} {summary.lower()} {hook_angle.lower()}"
        caps = StudioCapabilities()

        # 1. Technical SEO triggers
        seo_triggers = ["search", "google", "pagespeed", "lighthouse", "seo", "crawl", "traffic", "rank", "discover", "core web vitals", "indexing"]
        if any(t in text for t in seo_triggers):
            caps.include_seo = True
            caps.seo_rationale = "Core Web Vitals (LCP/INP) & SSR crawl optimization for Indian search traffic."
        elif any(t in text for t in ["d2c", "ecommerce", "brand", "retail"]):
            caps.include_seo = True
            caps.seo_rationale = "Programmatic product SEO & structured schema to capture organic search intent."

        # 2. Web Engine & Architecture triggers
        engine_triggers = ["upi", "npci", "payment", "razorpay", "downtime", "outage", "scale", "latency", "cyberattack", "breach", "failover", "api", "backend", "cloud", "platform", "rewrite", "tech debt"]
        if any(t in text for t in engine_triggers) or not caps.include_seo:
            caps.include_web_engine = True
            if "upi" in text or "payment" in text or "decline" in text:
                caps.web_engine_rationale = "Multi-gateway dynamic routing and automated webhook reconciliation."
            elif "cyberattack" in text or "breach" in text or "security" in text:
                caps.web_engine_rationale = "Zero-trust API gateway hardening, rate-limiting and access token rotation."
            elif "latency" in text or "d2c" in text:
                caps.web_engine_rationale = "Headless Next.js engine with edge caching to cut 4G load times below 1.2s."
            else:
                caps.web_engine_rationale = "High-concurrency microservices architecture built for Indian burst traffic."

        # 3. UI/UX & Product Design triggers
        design_triggers = ["drop-off", "decline", "checkout", "cart", "friction", "mobile", "tier 2", "tier 3", "d2c", "brand", "user", "ux", "ui", "customer"]
        if any(t in text for t in design_triggers):
            caps.include_design = True
            if "checkout" in text or "upi" in text or "decline" in text:
                caps.design_rationale = "Frictionless 1-click mobile checkout UX with native UPI intent trigger."
            elif "tier 2" in text or "tier 3" in text or "mobile" in text:
                caps.design_rationale = "Ergonomic mobile navigation designed for thumb reach on budget smartphones."
            else:
                caps.design_rationale = "Clean typographic hierarchy that eliminates cognitive drop-off."

        if not caps.include_web_engine and not caps.include_design and not caps.include_seo:
            caps.include_web_engine = True
            caps.web_engine_rationale = "Scalable full-stack architecture and reliable API design."

        return caps

    def generate_campaign(self, trend_dossier: dict) -> GeneratedCampaign:
        title = trend_dossier.get("title", "")
        summary = trend_dossier.get("summary", "")
        source = trend_dossier.get("source", "Indian Tech Radar")
        client_persona = trend_dossier.get("client_persona", "Indian Startup Founders & CTOs")
        hook_angle = trend_dossier.get("hook_angle_hint", "Problem & Solution")
        problems = trend_dossier.get("detected_problems", [])
        india_signals = trend_dossier.get("detected_india_signals", [])

        caps = self.analyze_capabilities_needed(title, summary, hook_angle)

        if self.client:
            campaign = self._generate_with_gemini(
                title=title,
                summary=summary,
                source=source,
                client_persona=client_persona,
                hook_angle=hook_angle,
                problems=problems,
                india_signals=india_signals,
                caps=caps,
            )
        else:
            campaign = self._generate_with_studio_templates(
                title=title,
                summary=summary,
                source=source,
                client_persona=client_persona,
                hook_angle=hook_angle,
                problems=problems,
                india_signals=india_signals,
                caps=caps,
            )

        # -------------------------------------------------------------
        # POST-PROCESSING VIA INSTAGRAM-AGENT-SKILL OPTIMIZER
        # -------------------------------------------------------------
        opt = get_instagram_optimizer()

        # 1. 5-Property Hook Scoring & 26 Formula Classification
        candidate_hook_texts = [h["hook"] for h in campaign.hooks]
        scored_hooks = opt.score_and_rank_hooks(candidate_hook_texts)
        campaign.scored_hooks = scored_hooks

        # Choose the strongest hook for Instagram's first line (lands before the 125-char fold)
        top_hook = scored_hooks[0]["hook"] if scored_hooks else (campaign.hooks[0]["hook"] if campaign.hooks else title)

        # 2. Build Mobile-First Instagram Caption
        # Structure: First-line hook -> Root cause -> 3-layer studio solution -> Single CTA -> 4 clean tags
        ig_caption_raw = f"""{top_hook}

When platforms scale in India, default single-gateway setups drop 1 in every 400 attempts during bank latency spikes. 64% of buyers never retry.

The 3-layer studio fix:
1. Web Engine: Dynamic multi-gateway failover routing (<200ms latency probe)
2. UI/UX Design: Native mobile intent sheet (PhonePe & GPay direct)
3. Technical SEO: Sub-1.1s Core Web Vitals checkout loading

Comment AUDIT for our free checkout resilience checklist.

#FinTech #IndianTech #Engineering #SystemDesign"""

        # 3. 3-Pass Anti-AI Humanization (No em-dashes, no slop, no Unicode watermarks)
        clean_linkedin, rep_linkedin = opt.humanize(campaign.linkedin_post)
        clean_ig, rep_ig = opt.humanize(ig_caption_raw)

        campaign.linkedin_post = clean_linkedin.strip()
        campaign.instagram_caption = clean_ig.strip()
        campaign.humanize_report = {
            "linkedin": rep_linkedin,
            "instagram": rep_ig,
        }

        return campaign

    def _generate_with_gemini(self, title, summary, source, client_persona, hook_angle, problems, india_signals, caps) -> GeneratedCampaign:
        prompt = f"""
You are the Technical Founder & Principal Architect at an elite Software Development Studio in India.
You write for startup founders, CTOs, and heads of product.

A major development just emerged in the Indian tech ecosystem:
- Headline: {title}
- Context: {summary}
- Source: {source}
- Target Audience: {client_persona}
- Core Angle: {hook_angle}
- Bottlenecks: {', '.join(problems)}
- Indian Market Context: {', '.join(india_signals)}

STUDIO CAPABILITIES TO APPLY:
- Technical SEO: {caps.include_seo} ({caps.seo_rationale})
- Web Engine / Backend: {caps.include_web_engine} ({caps.web_engine_rationale})
- UI/UX Product Design: {caps.include_design} ({caps.design_rationale})

STRICT WRITING RULES (ANTI-AI / HUMAN EXECUTIVE STANDARD):
1. ZERO EMOJIS: Never use emojis (no 🛠️, 🎨, ⚡, 🚀, 👇, 🔥, etc.). Founders and CTOs dismiss emoji-heavy posts as AI-generated spam.
2. NO HASHTAG WALL: Use zero hashtags, or at most 2 tasteful ones at the very end.
3. UNDERSTATED, DIRECT TONE: Write like a senior engineer writing a concise post-mortem or technical memo. No cheerleading. No hype words ("game-changing", "supercharge", "delve").
4. REAL NUMBERS & ENGINEERING FACTS: Reference latency (ms), drop-off %, rupee figures (₹), and specific technical trade-offs.

Return a valid JSON object matching this structure:
{{
  "hooks": [
    {{"style": "The Cold Open (Data / Fact)", "hook": "..."}},
    {{"style": "The Engineering Paradox", "hook": "..."}},
    {{"style": "The Architectural Breakdown", "hook": "..."}}
  ],
  "linkedin_post": "Clean, understated, well-spaced post. Uses plain text lists (- or 1.) without emojis. Ends with a quiet, consultative invitation for an engineering review.",
  "twitter_thread": [
    "Tweet 1 (The cold observation and context)...",
    "Tweet 2 (Why typical implementations fail)...",
    "Tweet 3 (The architectural fix)...",
    "Tweet 4 (Engineering takeaway)..."
  ],
  "canva_carousel_blueprint": {{
    "slide_count": 5,
    "design_style": "Minimalist, Swiss-style typography, dark mode or clean high-contrast monochrome (no cartoon icons)",
    "slide_1_hook_title": "Clean, punchy headline (max 7 words)",
    "slide_1_subtitle": "Technical subtitle",
    "slide_2_problem": "The technical breakdown of the bottleneck",
    "slide_3_web_engine": "The backend & systems architecture fix",
    "slide_4_seo_and_design": "The UI/UX and technical SEO implementation",
    "slide_5_cta": "Clear consultative sign-off"
  }}
}}
"""
        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            data = json.loads(response.text)
            return GeneratedCampaign(
                topic_title=title,
                target_client=client_persona,
                capabilities=caps,
                hooks=data.get("hooks", []),
                linkedin_post=data.get("linkedin_post", ""),
                twitter_thread=data.get("twitter_thread", []),
                canva_carousel_blueprint=data.get("canva_carousel_blueprint", {})
            )
        except Exception as e:
            print(f"[HookEngine] Gemini call fallback triggered ({e}). Using studio templates.")
            return self._generate_with_studio_templates(title, summary, source, client_persona, hook_angle, problems, india_signals, caps)

    def _generate_with_studio_templates(self, title, summary, source, client_persona, hook_angle, problems, india_signals, caps) -> GeneratedCampaign:
        """Clean, minimal, executive-level technical copy without emoji or AI markers."""
        short_title = title.split(" - ")[0] if " - " in title else title

        if "upi" in title.lower() or "decline" in title.lower():
            h1 = "At 8:30 PM yesterday, four of India's top 20 banks saw technical UPI decline rates double. 64% of those buyers did not retry."
            h2 = "Most Indian e-commerce teams spend ₹5 Lakhs on Meta campaigns every week, while an unmonitored payment redirect silently drops 1 in every 400 checkout attempts."
            h3 = "Why default single-gateway checkout architectures fail under Indian UPI traffic spikes, and how to build automated failover routing."

            p_breakdown = "When a customer in Tier-2 India hits 'Pay via UPI', a 200ms gateway handshake timeout causes immediate cart drop-off. It is rarely a user intent problem; it is an architectural timeout problem."
            engine_fix = "Web Engine: Multi-gateway failover routing (primary with automated fallback) paired with asynchronous webhook reconciliation."
            design_fix = "UI/UX Design: Native UPI intent sheet that launches GPay or PhonePe directly, removing third-party intermediate screens."
            seo_fix = "Technical SEO: Decoupled checkout subdomains engineered to keep main-thread JavaScript minimal and Core Web Vitals under 1.1s."
        elif "cyberattack" in title.lower() or "security" in title.lower() or "breach" in title.lower():
            h1 = "State Bank of India and Binance just faced coordinated API exploitation attempts. If you manage an Indian fintech or SaaS app, check your unauthenticated endpoint logs."
            h2 = "Most early-stage Indian tech platforms have exposed staging environments and unthrottled OTP verification endpoints. What we found across 15 recent code audits:"
            h3 = "Hardening high-concurrency fintech APIs against credential stuffing without adding latency to the client session."

            p_breakdown = "Security vulnerabilities in growing Indian applications rarely stem from complex zero-days. They happen through neglected staging endpoints, hardcoded credentials, and missing token rate limits."
            engine_fix = "Web Engine: Zero-trust API gateway enforcing Cloudflare edge rate-limiting and automated JWT token rotation."
            design_fix = "UI/UX Design: Silent biometric authentication and passkeys replacing insecure SMS OTP loops."
            seo_fix = "Technical SEO: Hardened HTTP security headers (HSTS, CSP) that modern search engines factor into domain trust signals."
        elif "d2c" in title.lower() or "brand" in title.lower() or "commerce" in title.lower():
            h1 = "Indian D2C brands spend an average of ₹1,200 to acquire a customer, then lose them on a 4-second mobile page load."
            h2 = "Why off-the-shelf monolithic templates quietly destroy Tier-2 conversion rates in India."
            h3 = "The Headless Migration: How rebuilding a custom storefront in Next.js dropped mobile LCP from 3.8s to 0.9s."

            p_breakdown = "Over 68% of Indian e-commerce traffic comes from mobile devices on 4G networks. Every 500ms of client-side JavaScript bloat directly translates to measurable cart abandonment."
            engine_fix = "Web Engine: Headless Next.js architecture with edge caching to serve static assets directly from Indian CDN nodes."
            design_fix = "UI/UX Design: Thumb-zone optimized single-page checkout built specifically for mobile screens."
            seo_fix = "Technical SEO: Server-Side Rendering (SSR) delivering full HTML to Googlebot with zero hydration delay."
        else:
            h1 = "64% of Indian mobile users abandon checkout when latency spikes over 2 seconds."
            h2 = "Nobody tells you that default cloud templates fail when traffic crosses 50,000 active Indian users."
            h3 = f"Recent developments ({short_title}) highlight a recurring architectural challenge across Indian tech stacks."

            p_breakdown = "Software built for the Indian market operates under unique conditions: volatile network latency, high concurrency during flash events, and diverse hardware profiles."
            engine_fix = "Web Engine: Resilient microservices backed by Redis caching and pooled database connections."
            design_fix = "UI/UX Design: Streamlined onboarding flows that remove cognitive load and unnecessary steps."
            seo_fix = "Technical SEO: Clean semantic markup and structured schema designed for search engine indexing."

        hooks = [
            {"style": "The Cold Open (Data / Fact)", "hook": h1},
            {"style": "The Engineering Paradox", "hook": h2},
            {"style": "The Architectural Breakdown", "hook": h3},
        ]

        # Clean, executive LinkedIn post (no emoji clutter, no hashtag wall)
        linkedin_post = f"""{h1}

According to recent coverage from {source}, "{short_title}".

For {client_persona}, this represents a concrete engineering and revenue challenge rather than an abstract industry headline.

{p_breakdown}

To address this systematically, an engineering stack requires coordination across three core layers:

1. {engine_fix}
2. {design_fix}
3. {seo_fix}

When software is deployed at scale in India, speed, architectural redundancy, and clean design ergonomics are operational requirements.

If your team is reviewing checkout drop-offs, mobile latency, or system resilience, we regularly conduct technical architecture reviews for scaling Indian platforms. Feel free to connect or send a message."""

        # Clean Twitter thread
        twitter_thread = [
            f"1/4 {h1}\n\nA short technical breakdown of why this happens in India and how to structure the engineering fix:",
            f"2/4 The Root Cause\n\n{p_breakdown}\n\nTeams often assume drop-offs reflect waning user intent. In production, it is almost always architectural friction.",
            f"3/4 The Technical Fix\n\n- {engine_fix}\n- {design_fix}\n- {seo_fix}",
            f"4/4 We build high-performance web applications and failover architectures for scaling Indian tech companies.\n\nReach out if your team is planning an architecture review."
        ]

        # Mobile-First Canva blueprint (Big bold typography, max 15-20 words per slide for phone screens)
        canva_carousel_blueprint = {
            "slide_count": 5,
            "visual_style": "Mobile-First High Contrast (Dark Slate #0B0F19, White #FFFFFF, minimum 44pt headline)",
            "slide_1_hook_title": short_title[:35],
            "slide_1_subtitle": "Why Standard Architectures Fail in India & The 3-Step Fix",
            "slide_2_problem": "A 200ms gateway delay causes 64% of buyers to abandon checkout. It is a timeout failure, not a user intent failure.",
            "slide_3_web_engine": "Fix 1: Multi-gateway failover routing with automated background webhook reconciliation.",
            "slide_4_seo_and_design": "Fix 2 & 3: Native UPI intent sheet (no redirect screens) + sub-1.1s checkout page speed.",
            "slide_5_cta": "Architected for scale by our software studio. Inquire for engineering reviews."
        }

        # Video / Reel Context Blueprint (Preserves humor while adding crisp technical context)
        video_context_blueprint = {
            "overlay_banner": "POV: When the payment gateway times out on Friday night and 64% of users drop off",
            "humor_angle": "The relatable chaos of an unmonitored production incident",
            "technical_reality": "Technical UPI decline spikes happen without warning. Single-gateway architectures have no automated recovery path.",
            "video_caption": f"""POV: Your payment gateway drops 1 in every 400 UPI transactions on a Friday night, and the product team is trying to figure out why checkout conversions fell off a cliff.

Jokes aside: This is what a 200ms gateway timeout looks like behind the scenes. 64% of Indian buyers who hit a technical UPI decline never retry.

How we fix this for scaling platforms:
1. Dynamic multi-gateway failover routing (automated fallback to secondary PSP).
2. Asynchronous webhook reconciliation to prevent ghost cart abandonment.
3. Native mobile intent sheets that skip slow redirect screens.

If your platform is scaling transactions across India, we conduct end-to-end architecture and checkout resilience audits. Connect with our team to review your stack."""
        }

        return GeneratedCampaign(
            topic_title=title,
            target_client=client_persona,
            capabilities=caps,
            hooks=hooks,
            linkedin_post=linkedin_post,
            twitter_thread=twitter_thread,
            canva_carousel_blueprint=canva_carousel_blueprint,
            video_context_blueprint=video_context_blueprint,
        )


if __name__ == "__main__":
    from trend_listener import IndianDevTrendListener

    print("Fetching top Indian tech trend for hook generation...")
    listener = IndianDevTrendListener(max_age_days=4)
    trends = listener.discover_trends(top_n=1)

    if not trends:
        print("No trends discovered.")
        sys.exit(0)

    top_trend = trends[0]
    print(f"\nDiscovered Trend: {top_trend.title}")

    engine = HookEngine()
    campaign = engine.generate_campaign(top_trend.to_dict())

    print("\n" + "=" * 78)
    print(" GENERATED HOOK MATRIX & MULTI-PILLAR STUDIO CAMPAIGN (CLEAN / NO EMOJI)")
    print("=" * 78)
    print(f"Target Client:       {campaign.target_client}")
    print(f"Active Capabilities: {campaign.capabilities.summary()}\n")

    print("--- 3 UNIQUE HOOK STYLES ---")
    for i, h in enumerate(campaign.hooks, 1):
        print(f"[{i}] {h['style']}:")
        print(f"    \"{h['hook']}\"\n")

    print("--- LINKEDIN POST PREVIEW (EXECUTIVE STANDARD) ---")
    print(campaign.linkedin_post)
    print("\n" + "-" * 78)

    print("--- CANVA CAROUSEL BLUEPRINT (MINIMALIST / SWISS STYLE) ---")
    print(json.dumps(campaign.canva_carousel_blueprint, indent=2))
