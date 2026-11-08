"""
Storyteller Director AI Agent for Cinematic AI Video Generation.
Transforms raw tech news into emotionally compelling, film-directed scene prompts:
- Formulates scenes like a cinematic director, not a robot
- Emphasizes architectural tension, physical environment, camera motion, and lighting
- BANS cliché AI buzzwords (4k, photorealistic, holographic firewalls, digital shields, monitors/screens)
- STRICT BANS on humanoid walking/running character prompts (eliminating AI locomotion/gait glitches)
- 6-Archetype Visual Motion Engine:
  1. CYBER_LOCKDOWN (Vault pressure doors, pneumatic steam, crimson warning beacons)
  2. SILICON_HARDWARE (Macro semiconductor die, copper interconnects, cryogenic liquid flow)
  3. FINANCIAL_CONDUIT (High-frequency settlement conduits, royal blue & gold transaction streams)
  4. ORBITAL_MESH (Distributed cloud topology, multi-region failover arcs, satellite downlinks)
  5. FIBER_PHOTONIC (Glass fiber bundle cascades, optical cross-connect laser switching)
  6. HIGH_SPEED_RACK_DOLLY (Aggressive low-angle Dutch-angle tracking across matte server arrays)
"""

import os
import sys
import re
import json
from typing import Dict, Any, Optional, List, Tuple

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

# Strict ban on human walking/running locomotion to protect against AI gait/biomechanical glitches
BANNED_LOCOMOTION_TERMS = [
    "man walks", "engineer walks", "person walks", "silhouette walks", "walking down",
    "running down", "strolls down", "man running", "engineer running", "character walks"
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
        """Strips robotic buzzwords and bans awkward human locomotion terms."""
        cleaned = prompt
        for term in BANNED_ROBOTIC_TERMS:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            cleaned = pattern.sub("", cleaned)
        for term in BANNED_LOCOMOTION_TERMS:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            cleaned = pattern.sub("camera tracks past", cleaned)
        # Clean extra spaces and punctuation
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        cleaned = re.sub(r",\s*,", ",", cleaned).strip(", ")
        return cleaned

    def detect_archetype(self, title: str, summary: str) -> str:
        """Categorizes tech news into one of 6 distinct visual archetypes."""
        text = (title + " " + summary).lower()
        if any(k in text for k in ["upi", "payment", "fintech", "settlement", "transaction", "checkout", "wallet", "banking rail"]):
            return "FINANCIAL_CONDUIT"
        elif any(k in text for k in ["audit", "cyber", "security", "rbi", "attack", "breach", "ransomware", "hack", "cert-in", "zero-day"]):
            return "CYBER_LOCKDOWN"
        elif any(k in text for k in ["chip", "semiconductor", "gpu", "wafer", "nvidia", "tsmc", "transistor", "processor", "hardware", "quantum"]):
            return "SILICON_HARDWARE"
        elif any(k in text for k in ["database", "postgres", "sql", "redis", "concurrency", "backend", "monolith", "memory load"]):
            return "HIGH_SPEED_RACK_DOLLY"
        elif any(k in text for k in ["cloud", "aws", "azure", "gcp", "multi-region", "kubernetes", "failover", "disaster recovery", "mesh", "cluster"]):
            return "ORBITAL_MESH"
        elif any(k in text for k in ["telecom", "5g", "fiber", "bandwidth", "throughput", "cable", "submarine", "optical"]):
            return "FIBER_PHOTONIC"
        else:
            return "HIGH_SPEED_RACK_DOLLY"

    def extract_incident_entities(self, title: str, summary: str) -> Dict[str, str]:
        """Extracts concrete entities, organizations, and numbers from news copy."""
        full_text = f"{title} {summary}"
        
        # 1. High-priority enterprise entity dictionary
        known_entities = [
            "RBI", "SEBI", "NPCI", "CERT-In", "HDFC", "SBI", "ICICI", "Axis Bank",
            "Airtel", "Jio", "Reliance", "Tata Electronics", "Tata", "Nvidia", "TSMC", "Intel", "AMD",
            "Zerodha", "Groww", "Razorpay", "PhonePe", "Paytm", "CRED",
            "Zomato", "Blinkit", "Swiggy", "Flipkart", "Amazon", "AWS", "Google Cloud", "Microsoft Azure",
            "Nokia", "Cisco", "Cloudflare", "Datadog", "Snowflake", "Jaanucorp"
        ]
        
        entity = None
        for candidate in known_entities:
            if re.search(r"\b" + re.escape(candidate) + r"\b", full_text, re.IGNORECASE):
                entity = candidate
                break

        # 2. Dynamic heuristic: Extract first capitalized organization at start of headline
        if not entity:
            m = re.match(r"^([A-Z][A-Za-z0-9]+(?:\s+[A-Z][A-Za-z0-9]+)?)\b", title.strip())
            if m and m.group(1).lower() not in ["how", "why", "what", "when", "india", "breaking", "urgent", "report"]:
                entity = m.group(1)
                entity = re.sub(r"\s+(?:launches|deploys|migrates|expands|unveils|acquires|reports|enforces|partners|unrolls|releases|hits|breaks|meets)$", "", entity, flags=re.I)

        entity = entity or "ENTERPRISE ARCHITECTURE"

        # Detect scale metric or supply realistic enterprise telemetry
        metrics = re.findall(r"\b(\d+[\d,.]*\s*(?:req/sec|tps|billion|million|tbps|gbps|mbps|ms|%|cr|orders/min))\b", full_text, re.IGNORECASE)
        metric_str = metrics[0] if metrics else "120,000 req/sec"

        return {
            "entity": entity,
            "metric": metric_str
        }

    def direct_autonomous_contextual_package_with_gemini(self, news_title: str, summary: str) -> Optional[Dict[str, Any]]:
        """Uses Gemini to synthesize a 100% bespoke, non-repeating story package."""
        if not self.client:
            return None

        prompt_instructions = f"""
You are an elite Hollywood Film Director and Senior Enterprise Cloud Architect for Jaanucorp.
Synthesize a completely unique, bespoke visual story package for this news story:
Title: {news_title}
Context: {summary}

Choose ONE of these 6 visual archetypes:
['CYBER_LOCKDOWN', 'SILICON_HARDWARE', 'FINANCIAL_CONDUIT', 'ORBITAL_MESH', 'FIBER_PHOTONIC', 'HIGH_SPEED_RACK_DOLLY']

STRICT RULES:
1. ZERO HUMANOID WALKING/RUNNING: Never prompt characters walking or running (avoids AI gait glitches). Enforce physical architectural, optical, or microscopic camera tracking.
2. MOTIVATED LIGHTING: Use Jaanucorp palette (obsidian dark, royal blue #00E5FF, warm amber #FFD700, crimson warning #FF4D4D).
3. 2-SHOT NARRATIVE ARC:
   - Shot 1 (The Threat/Strain): High-tension physical manifestation of the incident (overload, heat, flashing warnings, pressure).
   - Shot 2 (The Resolution): Serene, stabilized high-concurrency architecture operating with zero latency.
4. PICTURE-FIRST HERO COVER: Frame 1 visual concept must depict the crisis visually with high drama and MINIMAL text.

Respond STRICTLY in valid JSON matching this schema:
{{
  "domain": "string (e.g. REGULATORY_SECURITY_AUDIT, CLOUD_INFRASTRUCTURE, FINTECH_HIGH_CONCURRENCY)",
  "archetype": "string (one of the 6 archetypes)",
  "editorial_badge_phase1": "string (e.g. '🔴 RBI REGULATORY MANDATE • MUMBAI')",
  "editorial_badge_phase2": "string",
  "editorial_badge_phase3": "string",
  "editorial_badge_phase4": "string",
  "phase1_headline": ["Headline line 1", "Headline line 2", "Headline line 3"],
  "phase2_headline": ["Phase 2 line 1", "Phase 2 line 2", "Phase 2 line 3"],
  "phase3_headline": ["Phase 3 line 1", "Phase 3 line 2"],
  "phase4_headline": ["Scale Without The Crash.", "Hardened Architecture by Jaanucorp"],
  "terminal_threat": {{
    "header": "string",
    "badge": "string",
    "badge_color": "#FF4D4D",
    "lines": [
      ["METRIC 1:", "Value 1", "#FF4D4D"],
      ["METRIC 2:", "Value 2", "#FFA500"],
      ["METRIC 3:", "Value 3", "#FF4D4D"]
    ]
  }},
  "terminal_resolution": {{
    "header": "string",
    "badge": "string",
    "badge_color": "#00E5FF",
    "lines": [
      ["PROXY GATEWAY:", "Jaanucorp Hardened Edge", "#00E5FF"],
      ["FILTER LATENCY:", "Sub-120ms SLA", "#00FF66"],
      ["STATUS:", "100% Compliant", "#00FF66"]
    ]
  }},
  "shot1_prompt": "Cinematic 2s prompt for Shot 1 (NO walking humans, pure camera tracking)",
  "shot2_prompt": "Cinematic 2s prompt for Shot 2 (NO walking humans, pure camera tracking)",
  "cover_direction": {{
    "hook_badge": "string",
    "main_headline": ["HEADLINE 1", "HEADLINE 2", "HEADLINE 3"],
    "highlight_words": ["WORD1", "WORD2"],
    "telemetry_summary": [
      ["LABEL 1:", "VALUE 1", "#FF4D4D"],
      ["LABEL 2:", "VALUE 2", "#FFA500"],
      ["LABEL 3:", "VALUE 3", "#00FF66"]
    ],
    "interesting_description": "2-sentence punchy summary of the crisis and hardened edge survival.",
    "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
    "background_concept": "Visual description of the dramatic physical environment"
  }}
}}
"""
        try:
            resp = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt_instructions,
                config={"response_mime_type": "application/json"}
            )
            data = json.loads(resp.text)
            data["shot1_prompt"] = self.clean_prompt(data.get("shot1_prompt", ""))
            data["shot2_prompt"] = self.clean_prompt(data.get("shot2_prompt", ""))
            # Ensure tuples for telemetry
            if "terminal_threat" in data and "lines" in data["terminal_threat"]:
                data["terminal_threat"]["lines"] = [tuple(line) for line in data["terminal_threat"]["lines"]]
            if "terminal_resolution" in data and "lines" in data["terminal_resolution"]:
                data["terminal_resolution"]["lines"] = [tuple(line) for line in data["terminal_resolution"]["lines"]]
            if "cover_direction" in data and "telemetry_summary" in data["cover_direction"]:
                data["cover_direction"]["telemetry_summary"] = [tuple(line) for line in data["cover_direction"]["telemetry_summary"]]
            return data
        except Exception as e:
            print(f"[StorytellerAgent] Gemini synthesis error: {e}. Falling back to dynamic multi-archetype engine.")
            return None

    def direct_autonomous_contextual_package(self, news_title: str, summary: str) -> Dict[str, Any]:
        """
        Synthesizes the complete story package from live news:
        1. Tries dynamic Gemini LLM synthesis first.
        2. Falls back to our diverse 6-Archetype Visual Motion Engine.
        3. Guarantees zero humanoid walking character glitches across all prompts.
        """
        gemini_pkg = self.direct_autonomous_contextual_package_with_gemini(news_title, summary)
        if gemini_pkg:
            return gemini_pkg

        # Diverse 6-Archetype Visual Motion Engine (Intelligent NLP Fallback)
        archetype = self.detect_archetype(news_title, summary)
        entities = self.extract_incident_entities(news_title, summary)
        entity_name = entities["entity"]
        metric_val = entities["metric"]

        if archetype == "CYBER_LOCKDOWN":
            domain = "REGULATORY_SECURITY_AUDIT"
            badge1 = f"🔴 {entity_name} REGULATORY MANDATE • INCIDENT RADAR"
            shot1 = (
                "Cinematic slow low-angle tracking push into high-security cyber vault pressure doors sealing shut, "
                "pulsing crimson emergency beacon lights cutting through dense atmospheric steam vents, "
                "dark obsidian steel threshold reflecting warning flashes, 35mm anamorphic chiaroscuro lighting."
            )
            shot2 = (
                "Cinematic smooth forward camera tracking through a stabilized enterprise security vault corridor, "
                "dual-frequency biometric gate illumination glowing with serene royal blue light channels and amber indicators, "
                "polished dark floor reflections, pristine cyber infrastructure."
            )
            cover_desc = (
                f"Severe credential stuffing attacks and zero-day threat vectors just triggered emergency {entity_name} cyber audits. "
                f"As vulnerable monolithic gateways buckle under {metric_val}, discover how Jaanucorp's hardened proxy delivers zero-downtime resilience."
            )
            h1 = [f"{entity_name} Enforces Mandate:", "Critical Infrastructure", "Under Heightened Audit"]
            h2 = ["Legacy Gateways", "Facing Collapse", "Under Surge"]

        elif archetype == "SILICON_HARDWARE":
            domain = "SEMICONDUCTOR_AI_HARDWARE"
            badge1 = f"⚡ {entity_name} SILICON ARCHITECTURE • COMPUTE ACCELERATION"
            shot1 = (
                "Ultra-macro 35mm optical tracking glide across illuminated micro-die semiconductor circuitry, "
                "copper interconnects glowing with intense thermal load, heat dissipation shimmer rising from brushed aluminum heat spreaders, "
                "deep obsidian depth of field."
            )
            shot2 = (
                "Cinematic macro push over cryogenic liquid-cooled multi-die processor array, serene royal blue coolant conduits "
                "pulsing with synchronized quantum clock pulses, gleaming golden solder ball matrix, pristine physical precision."
            )
            cover_desc = (
                f"Next-generation AI compute clusters are pushing silicon thermal and interconnect limits to the edge. "
                f"Explore how Jaanucorp's hardware-optimized micro-concurrency architecture eliminates processing bottlenecks."
            )
            h1 = [f"{entity_name} Compute Surge:", "Scaling Next-Gen", "Silicon Architecture"]
            h2 = ["Thermal Thresholds", "Tested Under", f"{metric_val}"]

        elif archetype == "FINANCIAL_CONDUIT":
            domain = "FINTECH_TRANSACTION_RAILS"
            badge1 = f"💳 {entity_name} TRANSACTION RAILS • SETTLEMENT GATE"
            shot1 = (
                "Macro tracking glide past a high-frequency financial gateway chassis under explosive transaction surge, "
                "pulsing amber buffer warning indicators and rapid fiber-optic bus activity, dark luxury metallic textures, "
                "atmospheric low-key shadows."
            )
            shot2 = (
                "Cinematic high-angle camera glide over polished obsidian architectural floor channels carrying glowing royal blue "
                "and radiant golden settlement data streams, silky smooth high-frequency flow with zero packet drops."
            )
            cover_desc = (
                f"Peak festive traffic and payment rushes are slamming financial rails at {metric_val}. "
                f"Discover how Jaanucorp's hardened settlement gateway delivers sub-120ms latency and 99.999% fault tolerance."
            )
            h1 = [f"{entity_name} Transaction Peak:", "Settlement Rails", "Under Concurrency Surge"]
            h2 = ["Buffer Saturation", "Threatens Legacy", "Payment Rails"]

        elif archetype == "ORBITAL_MESH":
            domain = "DISTRIBUTED_CLOUD_ORCHESTRATION"
            badge1 = f"🌐 {entity_name} CLUSTER MESH • MULTI-REGION RESILIENCE"
            shot1 = (
                "High-angle cinematic crane sweep overlooking an architectural cloud server topology grid, "
                "regional node indicators flashing warning crimson under sudden network partition and traffic imbalance, "
                "dramatic volumetric shafts cutting through mist."
            )
            shot2 = (
                "Cinematic orbital perspective glide as multi-region distributed failover mesh automatically self-heals, "
                "radiant royal blue inter-AZ relay channels balancing workloads in pristine equilibrium, golden edge nodes glowing."
            )
            cover_desc = (
                f"Multi-region network saturation and cross-AZ latency spikes threaten cloud service continuity. "
                f"See how Jaanucorp's distributed edge mesh guarantees automated failover with sub-120ms round-trip times."
            )
            h1 = [f"{entity_name} Cloud Mesh:", "Multi-Region Cluster", "Scaling Under Burst"]
            h2 = ["Cross-AZ Latency", "Tests Distributed", "Elasticity Limits"]

        elif archetype == "FIBER_PHOTONIC":
            domain = "HIGH_THROUGHPUT_TELECOM_INFRASTRUCTURE"
            badge1 = f"📡 {entity_name} OPTICAL BACKBONE • BANDWIDTH CONCURRENCY"
            shot1 = (
                "High-speed macro camera sweep along endless glass optical fiber bundles under intense throughput burst, "
                "amber laser pulses flickering rapidly inside transparent cladding, dark industrial data center architecture, "
                "prismatic lens refractions."
            )
            shot2 = (
                "Smooth tracking shot through modern optical cross-connect switching array, coherent royal blue and golden laser streams "
                "routing high-bandwidth packets with zero optical loss, pristine reflective floor, clean cinematic clarity."
            )
            cover_desc = (
                f"Massive data ingest bursts at {metric_val} are pushing optical backbones to line rate limits. "
                f"Learn how Jaanucorp's edge aggregation proxies optimize packet throughput and eliminate head-of-line blocking."
            )
            h1 = [f"{entity_name} Optical Backbone:", "Bandwidth Rails", f"Hit {metric_val}"]
            h2 = ["Buffer Bloat", "Spikes Packet Latency", "Across Core Links"]

        else: # HIGH_SPEED_RACK_DOLLY
            domain = "ENTERPRISE_HIGH_CONCURRENCY"
            badge1 = f"🏛️ {entity_name} ENTERPRISE SCALE • HIGH-CONCURRENCY ARCHITECTURE"
            shot1 = (
                "Cinematic high-speed low-angle Dutch-angle dolly sweep across matte-black server cabinets under 98% memory load, "
                "amber warning strobes reflecting on polished obsidian concrete, intense technical tension, 35mm anamorphic lens."
            )
            shot2 = (
                "Smooth cinematic forward dolly tracking down a serene dark server vault aisle, vertical royal blue LED indicator columns "
                "pulsing in steady rhythm with warm golden accents, pristine symmetry, flawless depth of field."
            )
            cover_desc = (
                f"Rapid traffic bursts and database lock contention threaten enterprise application uptime. "
                f"Discover how Jaanucorp's high-concurrency architecture delivers sub-120ms SLAs and bulletproof scalability."
            )
            h1 = [f"{entity_name} Enterprise Surge:", "Scaling Systems Under", "Extreme Concurrency"]
            h2 = ["Monolithic Backends", "Buckle Under", f"{metric_val}"]

        return {
            "domain": domain,
            "archetype": archetype,
            "editorial_badge_phase1": badge1,
            "editorial_badge_phase2": f"MANDATE // {entity_name} DIRECTIVE",
            "editorial_badge_phase3": "ARCHITECTURE VERIFIED // RESILIENCE GATE",
            "editorial_badge_phase4": "ENTERPRISE SCALE // JAANUCORP",
            "phase1_headline": h1,
            "phase2_headline": h2,
            "phase3_headline": ["Sub-120ms Edge Concurrency:", "Zero-Downtime Resilience Gate"],
            "phase4_headline": ["Scale Without The Crash.", "Hardened Architecture by Jaanucorp"],
            "terminal_threat": {
                "header": f"{entity_name} TELEMETRY // INCIDENT RADAR",
                "badge": "⚠️ THREAT SURGE",
                "badge_color": "#FF4D4D",
                "lines": [
                    ("THREAT VECTOR:", f"High-Rate Surge ({archetype})", "#FF4D4D"),
                    ("INCOMING RATE:", metric_val, "#FFA500"),
                    ("LEGACY IMPACT:", "Monolithic Saturation", "#FF4D4D"),
                ]
            },
            "terminal_resolution": {
                "header": "JAANUCORP RESILIENCE PROXY // ACTIVE",
                "badge": "✓ 100% COMPLIANT",
                "badge_color": "#00E5FF",
                "lines": [
                    ("EDGE GATEWAY:", "Jaanucorp Hardened Proxy", "#00E5FF"),
                    ("FILTER LATENCY:", "38ms (Sub-120ms SLA)", "#00FF66"),
                    ("AUDIT STATUS:", "Zero-Downtime Resilience", "#00FF66"),
                ]
            },
            "shot1_prompt": self.clean_prompt(shot1),
            "shot2_prompt": self.clean_prompt(shot2),
            "cover_direction": {
                "hook_badge": badge1,
                "main_headline": [f"{entity_name} GATEWAYS", "COLLAPSE UNDER", metric_val.upper()],
                "highlight_words": ["COLLAPSE", metric_val.split()[0].upper(), entity_name.upper()],
                "telemetry_summary": [
                    ("THREAT SURGE:", metric_val, "#FF4D4D"),
                    ("HARDENED SLA:", "38ms Resilience Gate", "#00FF66"),
                    ("AUDIT COMPLIANCE:", "100% Verified", "#00E5FF"),
                ],
                "interesting_description": cover_desc,
                "play_cta": "▶ WATCH 11s ARCHITECTURE BREAKDOWN",
                "background_concept": f"High-impact physical environment for {archetype} with volumetric chiaroscuro lighting"
            }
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
        and rewrites the director prompt to fix lighting, framing, biomechanics, and artifacts.
        """
        print(f"[StorytellerAgent] Applying Watcher AI corrections: \"{directorial_corrections}\"")

        if self.client:
            refine_instructions = f"""
You are an elite Film Director revising a cinematic video prompt based on critique from your Director of Photography (DoP).
Original Scene Prompt: {original_prompt}
DoP Critique & Directorial Corrections: {directorial_corrections}
Context: {news_title} - {summary}

Rewrite the prompt to implement the DoP's corrections:
- STRICT RULE: ZERO humanoid walking/running figures (eliminates AI gait/biomechanics glitches).
- Enforce: [Camera Movement] + [Physical Material/Chassis] + [Atmospheric Setting] + [Specific Chiaroscuro Light Sources].
- Banned terms: '4k', 'photorealistic', 'holographic', 'digital shield', 'cyber firewall', 'screens', 'monitors'.
- Respond in JSON:
{{"director_prompt": "Revised prompt", "narrative_logline": "Updated logline", "director_notes": "Updated notes"}}
"""
            try:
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

        # Clean deterministic directorial rewrite (NO WALKING HUMANS!)
        refined = (
            "Cinematic low-angle slow dolly push-in down an imposing enterprise server vault. "
            "Towering matte-black server racks hum with rhythmic cyan indicator LEDs pulsing along steel channels, "
            "polished obsidian floor reflecting amber safety lights, moody neo-noir thriller atmosphere, 35mm anamorphic lens breathing."
        )
        return {
            "narrative_logline": "Revised cut: deepened spatial perspective, dramatic chiaroscuro lighting, and eliminated visual clutter and humanoid motion.",
            "director_prompt": self.clean_prompt(refined),
            "director_notes": "Lower camera angle, boosted cyan/amber rim contrast, 35mm anamorphic blur, zero humanoid characters."
        }


storyteller_agent = StorytellerDirectorAgent()
