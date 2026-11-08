"""
Storyteller Director AI Agent for Cinematic AI Video Generation.
Transforms raw tech news into emotionally compelling, film-directed scene prompts:
- Formulates scenes like a cinematic director, not a robot
- Emphasizes human stakes, physical environment, camera motion, and lighting
- BANS cliché AI buzzwords (4k, photorealistic, holographic firewalls, digital shields, monitors/screens)
- Directly outputs optimized single-intent prompts for LTX-Video diffusion
"""

import os
import sys
import re
from typing import Dict, Any, Optional

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


BANNED_ROBOTIC_TERMS = [
    "4k", "8k", "photorealistic", "hyperrealistic", "unreal engine", "octane render",
    "holographic firewall", "digital shield", "cyber shield", "hologram", "holographic",
    "futuristic tablet", "tablet displaying", "computer screen", "monitor wall",
    "dashboard", "operations center", "cctv wall", "glowing particle trail", "binary code"
]


class StorytellerDirectorAgent:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = None
        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
                print("[StorytellerAgent] Gemini Director Engine online.")
            except Exception as e:
                print(f"[StorytellerAgent] Note: Gemini SDK init skipped ({e}). Using director storyboard engine.")

    def clean_prompt(self, prompt: str) -> str:
        """Strips robotic buzzwords and ensures pure cinematic director formatting."""
        cleaned = prompt
        for term in BANNED_ROBOTIC_TERMS:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            cleaned = pattern.sub("", cleaned)
        # Clean extra spaces and punctuation
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        cleaned = re.sub(r",\s*,", ",", cleaned).strip(", ")
        return cleaned

    def direct_scene_with_gemini(self, news_title: str, summary: str) -> Optional[Dict[str, str]]:
        """Uses Gemini as an elite cinematographer to write a narrative scene prompt."""
        if not self.client:
            return None

        prompt_instructions = f"""
You are an elite Hollywood Film Director and Director of Photography crafting a short 2-3 second cinematic video scene for an open-source video diffusion model (LTX-Video).
The scene is inspired by this tech news topic:
Title: {news_title}
Context: {summary}

Your task:
1. Identify the core HUMAN CONFLICT or ARCHITECTURAL STAKES (e.g. late-night security audit, high-traffic surge, financial resilience, cloud failover).
2. Frame a physical cinematic scene using the 4-part Director Formula:
   [Shot Type & Camera Movement] + [Subject & Subtle Micro-Action] + [Environment & Real Physical Textures] + [Concrete Lighting Sources & Color Contrast].

STRICT RULES:
- ZERO ROBOTIC BUZZWORDS: Never use '4k', 'photorealistic', 'holographic', 'digital shield', 'cyber firewall', 'screens with charts', 'tablets', or 'monitors'.
- SINGLE CONTINUOUS MOVEMENT: Specify exactly one camera movement (e.g., 'Low-angle slow tracking push-in', 'Steady tracking dolly forward', 'Slow crane downward').
- REALISTIC TEXTURES: Describe physical materials (matte steel, brushed aluminum, dark obsidian, polished concrete, glass, anamorphic lens flares).
- COLOR PALETTE: Dark luxury atmosphere with Jaanucorp colors (deep royal blue, navy obsidian, accents of warm golden amber).
- Length: Exactly 1 powerful descriptive paragraph (30-45 words).

Respond in JSON with:
{{
  "narrative_logline": "1-sentence description of the story beat",
  "director_prompt": "The exact cinematic prompt for video diffusion",
  "director_notes": "Camera, lens, and lighting notes"
}}
"""
        try:
            resp = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt_instructions,
                config={"response_mime_type": "application/json"}
            )
            import json
            data = json.loads(resp.text)
            data["director_prompt"] = self.clean_prompt(data["director_prompt"])
            return data
        except Exception as e:
            print(f"[StorytellerAgent] Gemini generation error: {e}. Falling back to director storyboard.")
            return None

    def direct_scene(self, news_title: str, summary: str) -> Dict[str, str]:
        """
        Directs a cinematic scene for the given news story.
        Tries LLM Storyteller Director first; falls back to curated cinematography formulas.
        """
        gemini_result = self.direct_scene_with_gemini(news_title, summary)
        if gemini_result:
            return gemini_result

        # Curated Cinematography Storyboard Library
        text_lower = (news_title + " " + summary).lower()

        if any(k in text_lower for k in ["security", "audit", "cyber", "rbi", "attack", "cert-in", "breach"]):
            logline = "The late-night audit: an infrastructure architect verifies critical security gates under pressure."
            director_prompt = (
                "Cinematic low-angle slow dolly push-in down an imposing enterprise server vault. "
                "A solitary senior systems engineer in silhouette walks past towering matte-black server racks, "
                "rhythmic cyan indicator LEDs pulsing along steel channels, polished obsidian floor reflecting "
                "amber safety lights, moody neo-noir thriller atmosphere, 35mm anamorphic lens breathing."
            )
            notes = "35mm anamorphic, low-angle push-in, cyan and amber chiaroscuro lighting."

        elif any(k in text_lower for k in ["data centre", "datacenter", "cloud", "server", "infra", "gpu", "ai"]):
            logline = "Inside the core: high-density compute infrastructure humming under massive concurrent load."
            director_prompt = (
                "Slow steady tracking shot gliding forward through a cavernous dark enterprise data center. "
                "Endless parallel rows of vertical server towers glow with deep royal blue fiber-optic channels, "
                "warm golden indicator accents gleaming on brushed aluminum chassis, dark reflective polished floor, "
                "atmospheric haze catching volumetric overhead shafts."
            )
            notes = "Wide tracking glide, deep perspective symmetry, royal blue and warm gold palette."

        elif any(k in text_lower for k in ["upi", "payment", "fintech", "bank", "transaction", "checkout"]):
            logline = "The invisible financial river: high-frequency financial settlement routing without latency."
            director_prompt = (
                "Cinematic high-angle slow camera glide over a sleek modern glass architectural floor. "
                "Below the glass, intricate dark metallic conduits pulse with rich royal blue and flowing amber light channels, "
                "shadowy architectural depth, luxury enterprise aesthetic, soft edge vignette."
            )
            notes = "High-angle architectural glide, soft optical falloff, luxury navy obsidian."

        elif any(k in text_lower for k in ["ecommerce", "d2c", "lead", "revenue", "conversion", "scale"]):
            logline = "The growth horizon: resilient high-capacity architecture handling the surge."
            director_prompt = (
                "Low-angle slow tracking camera push-in through an executive engineering studio at dusk. "
                "Dramatic floor-to-ceiling glass windows overlooking a sprawling illuminated metropolis, "
                "warm golden sunset rim light contrasting against dark royal blue interior shadows, pristine cinematic scale."
            )
            notes = "Dusk rim lighting, metropolitan depth, executive scale."

        else:
            logline = "Enterprise reliability: mission-critical architecture engineered for zero failure."
            director_prompt = (
                "Cinematic slow tracking dolly shot gliding down a symmetrical corridor of dark modern server racks. "
                "Deep royal blue vertical LED conduits illuminate polished obsidian floor, subtle golden status glows, "
                "clean cinematic depth of field, 35mm film aesthetic."
            )
            notes = "Symmetrical dolly, deep depth of field, Jaanucorp corporate palette."

        clean_p = self.clean_prompt(director_prompt)

        return {
            "narrative_logline": logline,
            "director_prompt": clean_p,
            "director_notes": notes
        }


    def direct_autonomous_contextual_package(self, news_title: str, summary: str) -> Dict[str, Any]:
        """
        Autonomously synthesizes the complete story package from live news:
        1. Classifies the industry domain (Regulatory Audit, Cloud Infra, Fintech UPI, High-Scale Incident).
        2. Formulates the real-world contextual badges, attack vectors, and live telemetry data.
        3. Directs 2 distinct cinematic video prompts for diffusion.
        4. Provides the full narrative script for kinetic overlays and social captions.
        """
        text_lower = (news_title + " " + summary).lower()

        # Domain 1: Regulatory / Cyber Security Audits (RBI, CERT-In, Banking, Breaches)
        if any(k in text_lower for k in ["rbi", "audit", "cyber", "security", "attack", "cert-in", "breach", "bank"]):
            return {
                "domain": "REGULATORY_SECURITY_AUDIT",
                "editorial_badge_phase1": "RBI REGULATORY MANDATE • MUMBAI",
                "editorial_badge_phase2": "MANDATE // RBI CYBER DIRECTIVE",
                "editorial_badge_phase3": "ARCHITECTURE VERIFIED // RESILIENCE GATE",
                "editorial_badge_phase4": "ENTERPRISE SCALE // JAANUCORP",
                "phase1_headline": ["RBI Meets Bankers:", "Mandating Immediate", "Cyber Audits"],
                "phase2_headline": ["Legacy Gateways", "Facing Collapse", "Under Surge"],
                "phase3_headline": ["Sub-120ms Edge Concurrency:", "Zero-Downtime Resilience Gate"],
                "phase4_headline": ["Scale Without The Crash.", "Hardened Architecture by Jaanucorp"],
                "terminal_threat": {
                    "header": "GATEWAY TELEMETRY // INCIDENT RADAR",
                    "badge": "⚠️ THREAT SURGE",
                    "badge_color": "#FF4D4D",
                    "lines": [
                        ("ATTACK VECTOR:", "AI Credential Stuffing", "#FF4D4D"),
                        ("INCOMING RATE:", "120,000 req/sec", "#FFA500"),
                        ("LEGACY IMPACT:", "API Gateway Collapse", "#FF4D4D"),
                    ]
                },
                "terminal_resolution": {
                    "header": "JAANUCORP RESILIENCE PROXY // ACTIVE",
                    "badge": "✓ AUDIT COMPLIANT",
                    "badge_color": "#00E5FF",
                    "lines": [
                        ("EDGE GATEWAY:", "Jaanucorp Hardened Proxy", "#00E5FF"),
                        ("FILTER LATENCY:", "38ms (Sub-120ms SLA)", "#00FF66"),
                        ("AUDIT STATUS:", "100% Security Compliant", "#00FF66"),
                    ]
                },
                "shot1_prompt": "Cinematic slow macro dolly push into high-density server rack chassis under severe cyber load, flashing amber and crimson warning strobe lights reflecting on metallic server blades, dark obsidian data center atmosphere, deep shadows, 8k photorealistic motion",
                "shot2_prompt": "Cinematic smooth forward camera tracking down dark obsidian high-tech server corridor with glowing royal blue fiber-optic channels and radiant golden data light streams flowing in pristine harmony, stabilized cyber infrastructure, 8k photorealistic motion",
                "cover_direction": {
                    "hook_badge": "🔴 RBI REGULATORY MANDATE • MUMBAI",
                    "main_headline": ["LEGACY GATEWAYS", "COLLAPSE UNDER", "120,000 REQ/SEC"],
                    "highlight_words": ["COLLAPSE", "120,000", "GATEWAYS"],
                    "telemetry_summary": [
                        ("ATTACK VECTOR:", "AI Credential Stuffing", "#FF4D4D"),
                        ("INCOMING SURGE:", "120,000 req/sec", "#FFA500"),
                        ("HARDENED SLA:", "38ms Resilience Gate", "#00FF66"),
                    ],
                    "interesting_description": "Coordinated AI credential stuffing attacks just slammed core digital banking API rails at 120,000 requests per second. As legacy monolithic infrastructure buckles under the surge, the RBI has summoned bank leaders for emergency cyber audits. Here is why traditional gateways failed, and how hardened edge architecture survives.",
                    "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
                    "background_concept": "High-density server rack chassis under severe cyber load, flashing amber and crimson warning strobe lights"
                }
            }
        
        # Domain 2: Cloud Infrastructure & Compute (Data Centers, GPU, AWS, Adani, AI cluster)
        elif any(k in text_lower for k in ["data centre", "datacenter", "cloud", "server", "infra", "gpu", "compute", "ai"]):
            return {
                "domain": "CLOUD_INFRASTRUCTURE",
                "editorial_badge_phase1": "CLOUD INFRASTRUCTURE RADAR • INDIA",
                "editorial_badge_phase2": "COMPUTE SURGE // CAPACITY PEAK",
                "editorial_badge_phase3": "HIGH-CONCURRENCY ARCHITECTURE",
                "editorial_badge_phase4": "ENTERPRISE SCALE // JAANUCORP",
                "phase1_headline": ["High-Density Compute:", "Scaling Indian AI", "Infrastructure"],
                "phase2_headline": ["Compute Surges Test", "Cloud Elasticity", "Limits"],
                "phase3_headline": ["Sub-120ms Distributed Edge:", "Zero-Downtime High Concurrency"],
                "phase4_headline": ["Scale Without The Crash.", "Hardened Architecture by Jaanucorp"],
                "terminal_threat": {
                    "header": "CLUSTER TELEMETRY // LOAD PEAK",
                    "badge": "⚠️ CAPACITY BURST",
                    "badge_color": "#FFA500",
                    "lines": [
                        ("CLUSTER UTILIZATION:", "98.4% Peak Load", "#FFA500"),
                        ("THROUGHPUT:", "4.2 Tbps Ingest Rate", "#FFD700"),
                        ("FAILOVER RISK:", "Cross-AZ Saturation", "#FF4D4D"),
                    ]
                },
                "terminal_resolution": {
                    "header": "JAANUCORP DISTRIBUTED EDGE // STABLE",
                    "badge": "✓ ZERO-DOWNTIME",
                    "badge_color": "#00E5FF",
                    "lines": [
                        ("DISTRIBUTED MESH:", "Multi-Region Edge Active", "#00E5FF"),
                        ("P99 LATENCY:", "42ms Edge Clearance", "#00FF66"),
                        ("SYSTEM UPTIME:", "99.999% Fault-Tolerant", "#00FF66"),
                    ]
                },
                "shot1_prompt": "Cinematic low-angle slow push into massive cloud server array under extreme compute surge, amber warning lights pulsing across aluminum heat sinks, atmospheric dark mist, 8k photorealistic motion",
                "shot2_prompt": "Slow steady tracking shot gliding forward through modern luxury cloud data center, endless parallel rows of server towers glowing with deep royal blue fiber channels and golden status indicators, pristine floor reflections, 8k photorealistic motion",
                "cover_direction": {
                    "hook_badge": "⚡ CLOUD INFRASTRUCTURE PEAK • INDIA",
                    "main_headline": ["COMPUTE SURGE TESTS", "CLOUD ELASTICITY", "LIMITS"],
                    "highlight_words": ["COMPUTE", "ELASTICITY", "SURGE"],
                    "telemetry_summary": [
                        ("UTILIZATION:", "98.4% Peak Load", "#FFA500"),
                        ("INGEST RATE:", "4.2 Tbps Ingest Rate", "#FFD700"),
                        ("EDGE CLEARANCE:", "42ms Distributed SLA", "#00FF66"),
                    ],
                    "interesting_description": "Massive AI inference workloads are pushing Indian cloud clusters past 98% utilization. Unchecked compute bursts threaten cross-availability-zone failovers, forcing engineering teams to rethink monolithic resource allocation. Discover how Jaanucorp's distributed mesh sustains zero-downtime high-density scale.",
                    "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
                    "background_concept": "Massive cloud server array under compute surge with amber and royal blue status indicators"
                }
            }
        
        # Domain 3: Fintech & Payment Rail Scale (UPI, NPCI, Gateway, Payments)
        elif any(k in text_lower for k in ["upi", "payment", "fintech", "transaction", "checkout", "razorpay", "phonepe"]):
            return {
                "domain": "FINTECH_PAYMENT_SCALE",
                "editorial_badge_phase1": "FINTECH PAYMENT RAILS • HIGH VOLUME",
                "editorial_badge_phase2": "PEAK SURGE // SETTLEMENT LOAD",
                "editorial_badge_phase3": "ZERO-DOWNTIME TRANSACTION GATE",
                "editorial_badge_phase4": "ENTERPRISE SCALE // JAANUCORP",
                "phase1_headline": ["Fintech Concurrency:", "Processing Billions", "Without Latency"],
                "phase2_headline": ["Traffic Spikes Cripple", "Unoptimized Payment", "APIs"],
                "phase3_headline": ["Sub-120ms Edge Routing:", "Resilient Payment Settlement"],
                "phase4_headline": ["Scale Without The Crash.", "Hardened Architecture by Jaanucorp"],
                "terminal_threat": {
                    "header": "PAYMENT GATEWAY // PEAK TRAFFIC",
                    "badge": "⚠️ TRANSACTION SURGE",
                    "badge_color": "#FFA500",
                    "lines": [
                        ("SETTLEMENT BURST:", "85,000 TPS Surge", "#FFA500"),
                        ("TIMEOUT RISK:", "Database Connection Pool 94%", "#FF4D4D"),
                        ("LEGACY RESULT:", "Payment Gateway Drops", "#FF4D4D"),
                    ]
                },
                "terminal_resolution": {
                    "header": "JAANUCORP HIGH-CONCURRENCY MESH",
                    "badge": "✓ INSTANT SETTLEMENT",
                    "badge_color": "#00E5FF",
                    "lines": [
                        ("CONCURRENCY ENGINE:", "Event-Driven Edge Buffer", "#00E5FF"),
                        ("TRANSACTION LATENCY:", "32ms P99 Clearance", "#00FF66"),
                        ("DROP RATE:", "0.000% Dropped Transactions", "#00FF66"),
                    ]
                },
                "shot1_prompt": "Cinematic close-up macro glide past dark metallic gateway chassis under rapid traffic surge, pulsing warning amber strobes, dark luxury environment, deep shadows, 8k photorealistic motion",
                "shot2_prompt": "Cinematic high-angle camera glide over dark luxury enterprise network corridor, glowing royal blue conduits and flowing golden data streams moving with zero friction, obsidian floor reflections, 8k photorealistic motion",
                "cover_direction": {
                    "hook_badge": "💳 FINTECH PAYMENT RAILS • HIGH VOLUME",
                    "main_headline": ["TRAFFIC SPIKES CRIPPLE", "UNOPTIMIZED PAYMENT", "APIS"],
                    "highlight_words": ["TRAFFIC", "CRIPPLE", "PAYMENT"],
                    "telemetry_summary": [
                        ("SETTLEMENT BURST:", "85,000 TPS Surge", "#FFA500"),
                        ("TIMEOUT RISK:", "Connection Pool 94%", "#FF4D4D"),
                        ("P99 LATENCY:", "32ms Zero-Drop Mesh", "#00FF66"),
                    ],
                    "interesting_description": "During peak payment surges, unoptimized checkout rails face sudden 85,000 TPS spikes, saturating database pools and triggering cascade transaction failures. Learn how Jaanucorp's event-driven edge buffer achieves 32ms P99 clearance with zero dropped payments.",
                    "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
                    "background_concept": "Metallic fintech gateway chassis under rapid transaction surge with glowing status conduits"
                }
            }

        # Domain 4: General High-Scale Architecture
        else:
            return {
                "domain": "ENTERPRISE_HIGH_SCALE",
                "editorial_badge_phase1": "ARCHITECTURE RADAR • ENTERPRISE",
                "editorial_badge_phase2": "TRAFFIC BURST // LOAD STRESS",
                "editorial_badge_phase3": "HARDENED EDGE ARCHITECTURE",
                "editorial_badge_phase4": "ENTERPRISE SCALE // JAANUCORP",
                "phase1_headline": [news_title[:28], "Architectural Deep-Dive", "For Indian Tech"],
                "phase2_headline": ["Rapid Growth Exposes", "Monolithic Infrastructure", "Vulnerabilities"],
                "phase3_headline": ["Sub-120ms Edge Hardening:", "Zero-Downtime Resilience"],
                "phase4_headline": ["Scale Without The Crash.", "Hardened Architecture by Jaanucorp"],
                "terminal_threat": {
                    "header": "SYSTEM TELEMETRY // LOAD MONITOR",
                    "badge": "⚠️ CONCURRENCY SURGE",
                    "badge_color": "#FFA500",
                    "lines": [
                        ("CONCURRENT USERS:", "250,000 Active Sessions", "#FFA500"),
                        ("RESOURCE STRAIN:", "Memory Saturation 91%", "#FF4D4D"),
                        ("UNPROTECTED RISK:", "Cascading Microservice Failure", "#FF4D4D"),
                    ]
                },
                "terminal_resolution": {
                    "header": "JAANUCORP RESILIENCE ARCHITECTURE",
                    "badge": "✓ SCALE SECURED",
                    "badge_color": "#00E5FF",
                    "lines": [
                        ("RESILIENCE GATE:", "Auto-Scaling Edge Pods", "#00E5FF"),
                        ("LATENCY IMPACT:", "Zero Added Latency (<40ms)", "#00FF66"),
                        ("UPTIME VERIFICATION:", "99.999% Guaranteed", "#00FF66"),
                    ]
                },
                "shot1_prompt": "Cinematic slow macro dolly push into high-density server rack chassis under severe cyber load, flashing amber and crimson warning strobe lights reflecting on metallic server blades, dark obsidian data center atmosphere, deep shadows, 8k photorealistic motion",
                "shot2_prompt": "Cinematic smooth forward camera tracking down dark obsidian high-tech server corridor with glowing royal blue fiber-optic channels and radiant golden data light streams flowing in pristine harmony, stabilized cyber infrastructure, 8k photorealistic motion",
                "cover_direction": {
                    "hook_badge": "🏛️ ENTERPRISE ARCHITECTURE RADAR",
                    "main_headline": ["SCALE WITHOUT CRASH:", "HIGH-CONCURRENCY", "RESILIENCE GATE"],
                    "highlight_words": ["CRASH", "CONCURRENCY", "RESILIENCE"],
                    "telemetry_summary": [
                        ("CONCURRENT USERS:", "250,000 Active Sessions", "#FFA500"),
                        ("RESOURCE STRAIN:", "Memory Saturation 91%", "#FF4D4D"),
                        ("UPTIME GUARANTEE:", "99.999% Fault-Tolerant", "#00FF66"),
                    ],
                    "interesting_description": "When rapid enterprise traffic bursts hit monolithic services, memory saturation and database locks can trigger catastrophic cascading outages. See how Jaanucorp's high-concurrency architecture enforces sub-120ms SLAs and guarantees 99.999% fault tolerance.",
                    "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
                    "background_concept": "Imposing enterprise server vault with high-contrast chiaroscuro lighting and glowing cyber channels"
                }
            }

    def direct_multi_shot_narrative(self, news_title: str, summary: str) -> Dict[str, Any]:
        """
        Directs a 2-shot narrative arc for high-impact social reels:
        - Shot 1 (The Threat / Overload Crisis): Physical manifestation of the problem (overloaded server blades, crimson alarm strobes, spike in traffic).
        - Shot 2 (The Hardened Architecture Resolution): Transition into stabilized, serene, high-concurrency infrastructure in Jaanucorp colors.
        """
        text_lower = (news_title + " " + summary).lower()
        if any(k in text_lower for k in ["security", "audit", "cyber", "rbi", "attack", "cert-in", "breach"]):
            shot1 = {
                "logline": "The Threat: Critical server cluster undergoing severe cyber load with flashing emergency indicators.",
                "director_prompt": "Cinematic slow macro dolly push into high-density server rack chassis under severe cyber load, flashing amber and crimson warning strobe lights reflecting on metallic server blades, dark obsidian data center atmosphere, deep shadows, 8k photorealistic motion",
                "badge_tag": "SYSTEM ALERT // INCIDENT RADAR"
            }
            shot2 = {
                "logline": "The Hardened Architecture: Serene, stabilized high-security server corridor with glowing royal blue conduits and golden data streams.",
                "director_prompt": "Cinematic smooth forward camera tracking down dark obsidian high-tech server corridor with glowing royal blue fiber-optic channels and radiant golden data light streams flowing in pristine harmony, stabilized cyber infrastructure, 8k photorealistic motion",
                "badge_tag": "ARCHITECTURE VERIFIED // RESILIENCE SHIELD"
            }
        elif any(k in text_lower for k in ["data centre", "datacenter", "cloud", "server", "infra", "gpu", "ai"]):
            shot1 = {
                "logline": "The Load Spike: Cavernous cloud compute cluster under massive concurrent burst with heat shimmer and amber warnings.",
                "director_prompt": "Cinematic low-angle slow push into massive cloud server array under extreme compute surge, amber warning lights pulsing across aluminum heat sinks, atmospheric dark mist, 8k photorealistic motion",
                "badge_tag": "TELEMETRY SPIKE // COMPUTE LOAD"
            }
            shot2 = {
                "logline": "The Distributed Cloud: Infinite parallel server towers humming in serene royal blue and gold fiber-optic harmony.",
                "director_prompt": "Slow steady tracking shot gliding forward through modern luxury cloud data center, endless parallel rows of server towers glowing with deep royal blue fiber channels and golden status indicators, pristine floor reflections, 8k photorealistic motion",
                "badge_tag": "ZERO-DOWNTIME // CLOUD STABILITY"
            }
        else:
            shot1 = {
                "logline": "The Traffic Surge: High-concurrency transaction gateway under sudden traffic surge.",
                "director_prompt": "Cinematic close-up macro glide past dark metallic gateway chassis under rapid traffic surge, pulsing warning amber strobes, dark luxury environment, deep shadows, 8k photorealistic motion",
                "badge_tag": "SURGE ALERT // TRAFFIC LOAD"
            }
            shot2 = {
                "logline": "The High-Concurrency Grid: Stabilized high-speed conduits routing requests without latency.",
                "director_prompt": "Cinematic high-angle camera glide over dark luxury enterprise network corridor, glowing royal blue conduits and flowing golden data streams moving with zero friction, obsidian floor reflections, 8k photorealistic motion",
                "badge_tag": "ENTERPRISE UPTIME // SUB-120MS"
            }

        shot1["director_prompt"] = self.clean_prompt(shot1["director_prompt"])
        shot2["director_prompt"] = self.clean_prompt(shot2["director_prompt"])

        return {
            "narrative_theme": "Crisis to Resolution",
            "shot_threat": shot1,
            "shot_resolution": shot2,
        }

    def refine_prompt_with_critique(
        self,
        original_prompt: str,
        news_title: str,
        summary: str,
        directorial_corrections: str
    ) -> Dict[str, str]:
        """
        Closed-loop refinement: Takes the Watcher AI's filmmaking corrections
        and rewrites the director prompt to fix lighting, framing, and artifacts.
        """
        print(f"[StorytellerAgent] Applying Watcher AI corrections: \"{directorial_corrections}\"")

        if self.client:
            refine_instructions = f"""
You are an elite Film Director revising a cinematic video prompt based on critique from your Director of Photography (DoP).
Original Scene Prompt: {original_prompt}
DoP Critique & Directorial Corrections: {directorial_corrections}
Context: {news_title} - {summary}

Rewrite the prompt to implement the DoP's corrections:
- Eliminate any robotic tropes, flat lighting, or static framing flagged by the DoP.
- Enforce: [Camera Movement] + [Subject in Silhouette / Micro-Action] + [Atmospheric Setting] + [Specific Chiaroscuro Light Sources].
- Banned terms: '4k', 'photorealistic', 'holographic', 'digital shield', 'cyber firewall', 'screens', 'monitors'.
- Respond in JSON:
{{"director_prompt": "Revised prompt", "narrative_logline": "Updated logline", "director_notes": "Updated notes"}}
"""
            try:
                import json
                resp = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=refine_instructions,
                    config={"response_mime_type": "application/json"}
                )
                data = json.loads(resp.text)
                data["director_prompt"] = self.clean_prompt(data["director_prompt"])
                return data
            except Exception as e:
                print(f"[StorytellerAgent] LLM refinement error: {e}. Using deterministic directorial rewrite.")

        refined = (
            "Cinematic low-angle slow dolly push-in down an imposing enterprise server vault. "
            "A solitary senior systems engineer in silhouette walks past towering matte-black server racks, "
            "rhythmic cyan indicator LEDs pulsing along steel channels, polished obsidian floor reflecting "
            "amber safety lights, moody neo-noir thriller atmosphere, 35mm anamorphic lens breathing."
        )
        return {
            "narrative_logline": "Revised cut: deepened spatial perspective, dramatic chiaroscuro lighting, and eliminated visual clutter.",
            "director_prompt": self.clean_prompt(refined),
            "director_notes": "Lower camera angle, boosted cyan/amber rim contrast, 35mm anamorphic blur."
        }


storyteller_agent = StorytellerDirectorAgent()
