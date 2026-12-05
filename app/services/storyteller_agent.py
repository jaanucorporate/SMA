"""
Storyteller Director AI Agent for Cinematic AI Video Generation.
Transforms raw tech news into emotionally compelling, film-directed scene prompts:
- Formulates scenes like a cinematic director, not a robot
- Emphasizes architectural tension, physical environment, camera motion, and lighting
- BANS cliché AI buzzwords (4k, photorealistic, holographic firewalls, digital shields, monitors/screens)
- STRICT BANS on humanoid walking/running character prompts (eliminating AI locomotion/gait glitches)
- 9-Archetype Visual Motion Engine:
  1. CONSUMER_TRAFFIC_SURGE (Metropolitan skyline, glowing user connection beams, digital platform nexus)
  2. QUICK_COMMERCE_LOGISTICS (Multi-tiered maglev sorting tracks, automated cargo pods, industrial laser beams)
  3. NEURAL_AI_CORE (Crystalline multi-dimensional tensor lattice, violet/cyan synaptic discharge)
  4. FINANCIAL_CONDUIT (High-frequency settlement conduits, royal blue & gold transaction streams)
  5. CYBER_LOCKDOWN (Vault pressure doors, pneumatic steam, crimson warning beacons)
  6. SILICON_HARDWARE (Macro semiconductor die, copper interconnects, cryogenic liquid flow)
  7. ORBITAL_MESH (Distributed cloud topology, multi-region failover arcs, satellite downlinks)
  8. FIBER_PHOTONIC (Glass fiber bundle cascades, optical cross-connect laser switching)
  9. HIGH_SPEED_RACK_DOLLY (Aggressive low-angle Dutch-angle tracking across matte server arrays)
"""

import os
import sys
import re
import json
import hashlib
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
    "running down", "strolls down", "man running", "engineer running", "character walks",
    "walking", "walks", "running", "runs", "strolling", "strolls", "person walking"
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
        """Strips robotic buzzwords and strictly bans awkward human locomotion terms."""
        cleaned = prompt
        for term in BANNED_ROBOTIC_TERMS:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            cleaned = pattern.sub("", cleaned)
        for term in BANNED_LOCOMOTION_TERMS:
            pattern = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
            cleaned = pattern.sub("camera tracks past", cleaned)
        # Clean extra spaces and punctuation
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        cleaned = re.sub(r",\s*,", ",", cleaned).strip(", ")
        return cleaned

    def detect_archetype(self, title: str, summary: str) -> str:
        """Categorizes tech news into one of 9 distinct visual archetypes with strict regex boundaries."""
        text = (title + " " + summary).lower()

        def has_any(keywords: List[str]) -> bool:
            for kw in keywords:
                if len(kw) <= 4:
                    if re.search(r"\b" + re.escape(kw) + r"\b", text):
                        return True
                else:
                    if kw in text:
                        return True
            return False

        # 1. Cybersecurity, Breaches, RBI Audits & Incident Radar (Check BEFORE general banking)
        if has_any(["audit", "cyber", "security", "attack", "breach", "ransomware", "hack", "cert-in", "zero-day", "malware", "vulnerability", "cve", "exploit", "ddos"]):
            return "CYBER_LOCKDOWN"

        # 2. Quick Commerce & Automated Delivery Logistics
        elif has_any(["blinkit", "zepto", "instamart", "swiggy", "zomato", "delivery", "logistics", "quick commerce", "warehouse", "fleet", "dark store", "fulfillment", "last-mile"]):
            return "QUICK_COMMERCE_LOGISTICS"

        # 3. Generative AI, Neural Networks & Autonomous Agents (Strict \b for short acronyms)
        elif has_any(["ai", "llm", "neural", "deep learning", "agent", "gpt", "model", "inference", "gemini", "claude", "reasoning", "synthetic", "transformer", "deepseek", "artificial intelligence"]):
            return "NEURAL_AI_CORE"

        # 4. Telecom, 5G & Subsea Optical Cables
        elif has_any(["telecom", "5g", "fiber", "bandwidth", "throughput", "cable", "submarine", "subsea", "optical", "airtel", "jio", "telephony"]):
            return "FIBER_PHOTONIC"

        # 5. Global Cloud, Multi-Region Mesh & Kubernetes
        elif has_any(["cloud", "aws", "azure", "gcp", "multi-region", "kubernetes", "failover", "disaster recovery", "mesh", "cluster", "k8s", "devops"]):
            return "ORBITAL_MESH"

        # 6. Fintech, UPI, Payments & Banking Rails
        elif has_any(["upi", "payment", "fintech", "settlement", "transaction", "checkout", "wallet", "banking rail", "razorpay", "phonepe", "paytm", "npci", "gateway", "rbi"]):
            return "FINANCIAL_CONDUIT"

        # 7. Semiconductors, Chips & Hardware Fabrication
        elif has_any(["chip", "semiconductor", "gpu", "wafer", "nvidia", "tsmc", "transistor", "processor", "hardware", "quantum", "fab", "lithography"]):
            return "SILICON_HARDWARE"

        # 8. Databases, High-Concurrency Monoliths & Storage Racks
        elif has_any(["database", "postgres", "sql", "redis", "concurrency", "backend", "monolith", "memory load", "table lock", "sharding"]):
            return "HIGH_SPEED_RACK_DOLLY"

        # 9. Consumer Apps, Startups, Profit, Revenue & User Scale (Broad Consumer Tech)
        elif has_any(["matrimony", "consumer", "user", "app", "dau", "mau", "profit", "revenue", "startup", "growth", "scale", "subscribers", "active users", "yoy", "valuation", "ipo", "edtech", "social", "d2c", "earning"]):
            return "CONSUMER_TRAFFIC_SURGE"

        else:
            return "CONSUMER_TRAFFIC_SURGE"

    def extract_incident_entities(self, title: str, summary: str) -> Dict[str, str]:
        """Extracts concrete entities, organizations, and numbers from news copy."""
        full_text = f"{title} {summary}"

        # 1. High-priority enterprise entity dictionary
        known_entities = [
            "Matrimony", "Blinkit", "Zepto", "Swiggy", "Zomato", "Nykaa", "Meesho", "Flipkart", "Amazon",
            "RBI", "SEBI", "NPCI", "CERT-In", "HDFC", "SBI", "ICICI", "Axis Bank",
            "Airtel", "Jio", "Reliance", "Tata Electronics", "Tata", "Nvidia", "TSMC", "Intel", "AMD",
            "Zerodha", "Groww", "Razorpay", "PhonePe", "Paytm", "CRED",
            "AWS", "Google Cloud", "Microsoft Azure", "Cloudflare", "Datadog", "Snowflake", "DeepSeek", "OpenAI"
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
                entity = re.sub(r"\s+(?:launches|deploys|migrates|expands|unveils|acquires|reports|enforces|partners|unrolls|releases|hits|breaks|meets|soars)$", "", entity, flags=re.I)

        entity = entity or "ENTERPRISE PLATFORM"

        # Detect scale metric or supply realistic enterprise telemetry
        metrics = re.findall(r"\b(\d+[\d,.]*\s*(?:req/sec|tps|billion|million|tbps|gbps|mbps|ms|%|cr|orders/min|users|yoy))\b", full_text, re.IGNORECASE)
        metric_str = metrics[0] if metrics else "120,000 req/sec"

        return {
            "entity": entity,
            "metric": metric_str
        }

    def direct_autonomous_contextual_package_with_gemini(self, news_title: str, summary: str) -> Optional[Dict[str, Any]]:
        """Uses Gemini to direct a 100% pure cinematic video package (ZERO PPT slides, ZERO fake HUD tables)."""
        if not self.client:
            return None

        prompt_instructions = f"""
You are an elite Hollywood Film Director and Senior Enterprise Cloud Architect for Jaanucorp.
Synthesize a completely unique, bespoke CINEMATIC SHORT-FORM VIDEO story package for this news story:
Title: {news_title}
Context: {summary}

Choose ONE of these 9 visual archetypes:
['CONSUMER_TRAFFIC_SURGE', 'QUICK_COMMERCE_LOGISTICS', 'NEURAL_AI_CORE', 'FINANCIAL_CONDUIT', 'CYBER_LOCKDOWN', 'SILICON_HARDWARE', 'ORBITAL_MESH', 'FIBER_PHOTONIC', 'HIGH_SPEED_RACK_DOLLY']

CRITICAL DIRECTIVES:
1. THIS IS A CINEMATIC VIDEO, NOT A SLIDE PRESENTATION:
   - ZERO PowerPoint slide decks or sequential phase transitions.
   - ZERO monospace terminal logs, terminal tables, or fake HUD metric cards.
   - ZERO red pill badges, radar dots, or rounded chips. Those look tacky and do not blend with the picture.
2. ZERO HUMANOID WALKING/RUNNING:
   - STRICT BAN on characters walking or running (eliminates AI gait/biomechanical glitches).
   - Enforce pure physical architectural, optical, or microscopic camera tracking (high-speed low-angle dolly, cinematic push, crane glide).
3. 2-SHOT CINEMATIC ARC:
   - Shot 1 (Tension/Threat, 0-4.5s): Physical manifestation of the crisis (e.g. server racks under heavy load, maglev sorting tracks under emergency amber beacons, optical subsea cable junction under pressure).
   - Shot 2 (Resolution, 5-11s): Serene, stabilized high-concurrency architecture operating with zero latency and flawless symmetry.
4. COPY / TYPOGRAPHY (Minimalist, borderless, high-impact):
   - hook_line: ONE single punchy curiosity hook for the top of the video (max 8-10 words, e.g. "WHEN 50,000 ACTIVE USERS HIT CHECKOUT AT ONCE").
   - resolution_title: ONE bold, elegant resolution line for the end (max 5 words, e.g. "SCALE WITHOUT THE CRASH.").
   - cover_kicker: Category kicker in clean text without emojis or dots (e.g. "HIGH-CONCURRENCY ARCHITECTURE").
   - cover_title: 3-5 word high-impact film title for the cover poster (e.g. "SCALING UNDER 20.7 CR TRAFFIC SURGE").
   - cover_subtitle: 1 concise sentence explaining the crisis and Jaanucorp's hardened edge resilience.

Respond STRICTLY in valid JSON matching this schema:
{{
  "domain": "string (e.g. CONSUMER_TRAFFIC_SURGE, REGULATORY_SECURITY_AUDIT, FINTECH_HIGH_CONCURRENCY)",
  "archetype": "string (one of the 9 archetypes)",
  "hook_line": "string (max 8-10 words)",
  "resolution_title": "string (max 5 words)",
  "cover_kicker": "string (clean uppercase category, NO emojis or dots)",
  "cover_title": "string (3-5 word clean film title)",
  "cover_subtitle": "string (1 concise sentence)",
  "shot1_prompt": "Cinematic 2s prompt for Shot 1 (pure camera tracking, NO walking humans)",
  "shot2_prompt": "Cinematic 2s prompt for Shot 2 (pure camera tracking, NO walking humans)"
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

            # Populate clean fields for cinematic video engine and cover engine
            hook_text = data.get("hook_line", "SCALE UNDER HIGH CONCURRENCY")
            res_text = data.get("resolution_title", "SCALE WITHOUT THE CRASH.")
            kicker_text = data.get("cover_kicker", "ENTERPRISE ARCHITECTURE")
            cover_title = data.get("cover_title", "HIGH-CONCURRENCY ARCHITECTURE")
            cover_desc = data.get("cover_subtitle", "Zero-downtime edge architecture delivers sub-120ms resilience.")

            data["phase1_headline"] = [hook_text]
            data["phase4_headline"] = [res_text]
            data["editorial_badge_phase1"] = kicker_text
            data["cover_direction"] = {
                "hook_badge": kicker_text,
                "main_headline": [cover_title],
                "highlight_words": ["scale", "crash", "surge", "outage", "resilience", "concurrency", "20.7", "120,000"],
                "interesting_description": cover_desc,
            }
            return data
        except Exception as e:
            print(f"[StorytellerAgent] Gemini synthesis error: {e}. Falling back to dynamic multi-archetype engine.")
            return None

    def direct_autonomous_contextual_package(self, news_title: str, summary: str) -> Dict[str, Any]:
        """
        Synthesizes the complete story package from live news:
        1. Tries dynamic Gemini LLM synthesis first.
        2. Falls back to our diverse 9-Archetype Procedural Storyboard Engine.
        3. Guarantees zero humanoid walking character glitches across all prompts.
        """
        gemini_pkg = self.direct_autonomous_contextual_package_with_gemini(news_title, summary)
        if gemini_pkg:
            return gemini_pkg

        # Diverse 9-Archetype Procedural Storyboard Engine (Intelligent NLP Fallback)
        archetype = self.detect_archetype(news_title, summary)
        entities = self.extract_incident_entities(news_title, summary)
        entity_name = entities["entity"]
        metric_val = entities["metric"]

        # Hash seed from title to ensure consistent variation across runs
        title_hash = int(hashlib.md5(news_title.encode("utf-8")).hexdigest()[:6], 16)
        var_idx = title_hash % 3

        if archetype == "CONSUMER_TRAFFIC_SURGE":
            domain = "CONSUMER_PLATFORM_SURGE"
            badge1 = f"{entity_name} CONSUMER SCALE // HIGH-CONCURRENCY USER GROWTH"
            shot1_variants = [
                (
                    f"Cinematic high-speed camera glide across modern glass skyscraper rooftops at midnight, "
                    f"radiant amber and royal blue data beams arcing between towering buildings into a centralized {entity_name} nexus, "
                    f"intense atmospheric night haze, glowing mobile connection telemetry, 35mm anamorphic chiaroscuro."
                ),
                (
                    f"Cinematic low-angle tracking push through an obsidian futuristic tech plaza, "
                    f"colossal architectural glass monoliths reflecting cascading golden data streams and amber traffic surge pulses, "
                    f"deep atmospheric contrast, pristine reflections on polished wet ground, zero human figures."
                ),
                (
                    f"Dynamic high-altitude dolly sweep over an illuminated tech metropolis cyber-grid, "
                    f"millions of glowing consumer connection nodes pulsing into {entity_name} infrastructure, "
                    f"amber flash-traffic warnings reflecting across obsidian surfaces, moody cinematic lighting."
                )
            ]
            shot2_variants = [
                (
                    f"Smooth cinematic forward tracking through a serene crystalline mobile gateway platform, "
                    f"luminous royal blue and warm gold optical conduits pulsing in steady harmonic cadence, "
                    f"pristine architectural symmetry, flawless depth of field, zero latency data flow."
                ),
                (
                    f"Majestic slow dolly glide along a stabilized edge ingress corridor, "
                    f"vertical cyan LED columns and golden status rails glowing with tranquil steady light, "
                    f"dark obsidian luxury architecture, sub-85ms response time atmosphere."
                ),
                (
                    f"Cinematic steady camera push down an immaculate platform atrium, "
                    f"dual-frequency royal blue and emerald indicator channels operating with frictionless precision, "
                    f"flawless architectural reflections, pristine digital engineering."
                )
            ]
            cover_desc = (
                f"Surging mobile user demand and flash concurrency test {entity_name}'s digital infrastructure. "
                f"As monolithic backends buckle under {metric_val}, discover how Jaanucorp's hardened edge delivers sub-120ms resilience."
            )
            h1 = [f"{entity_name} User Surge:", "Scaling Consumer Traffic", "Under Extreme Load"]
            h2 = ["Monolithic Gateways", "Buckle Under", f"{metric_val}"]
            threat_lines = [
                ("THREAT VECTOR:", "Flash Concurrency Spike", "#FF4D4D"),
                ("TRAFFIC PEAK:", metric_val, "#FFA500"),
                ("LEGACY IMPACT:", "Checkout Drop-off", "#FF4D4D"),
            ]
            res_lines = [
                ("INGRESS PROXY:", "Jaanucorp Hardened Edge", "#00E5FF"),
                ("ROUTING SLA:", "Sub-85ms Concurrency", "#00FF66"),
                ("UPTIME STATUS:", "100% Zero-Drop", "#00FF66"),
            ]

        elif archetype == "QUICK_COMMERCE_LOGISTICS":
            domain = "SUPPLY_CHAIN_LOGISTICS"
            badge1 = f"{entity_name} QUICK COMMERCE // 10-MINUTE DISPATCH RADAR"
            shot1_variants = [
                (
                    f"Cinematic low-angle high-speed dolly tracking along multi-tiered automated maglev sorting tracks, "
                    f"automated modular cargo pods zipping at high velocity under flashing amber dispatch alarms, "
                    f"dense industrial haze, dramatic volumetric sci-fi lighting, zero human figures."
                ),
                (
                    f"Dynamic FPV camera sweep through an ultra-fast autonomous dark store fulfillment hub, "
                    f"robotic high-speed sorting arms manipulating packages amidst amber warning beacons, "
                    f"deep obsidian industrial contrast, 35mm anamorphic lens."
                ),
                (
                    f"Cinematic Dutch-angle glide down a colossal automated logistics corridor, "
                    f"rapid magnetic conveyors carrying inventory pods with pulsing amber telemetry rails, "
                    f"intense technical tension, pure mechanical choreography."
                )
            ]
            shot2_variants = [
                (
                    f"Smooth cinematic camera glide through a pristine stabilized fulfillment hyper-hub, "
                    f"serene electric teal and copper laser guidance conduits operating with frictionless precision, "
                    f"flawless depth of field, synchronized automated choreography."
                ),
                (
                    f"Majestic forward tracking down a stabilized logistics dispatch runway, "
                    f"tranquil royal blue indicator beams and emerald readiness beacons glowing steadily, "
                    f"polished industrial dark floor reflections, zero bottleneck throughput."
                ),
                (
                    f"Slow architectural pan across an immaculate autonomous micro-fulfillment center, "
                    f"steady cyan laser rails guiding frictionless automated shuttles, "
                    f"pristine high-efficiency supply chain architecture."
                )
            ]
            cover_desc = (
                f"Peak festival order volumes and sub-10-minute dispatch SLAs push {entity_name} fulfillment networks to the limit. "
                f"Discover how Jaanucorp's real-time routing engines eliminate dispatch bottlenecks under {metric_val}."
            )
            h1 = [f"{entity_name} Logistics:", "Sub-10-Minute Dispatch", "Under Extreme Spike"]
            h2 = ["Dispatch Networks", "Buckle Under", f"{metric_val}"]
            threat_lines = [
                ("ORDER VOLUME:", metric_val, "#FF4D4D"),
                ("DISPATCH STRAIN:", "Route Contention", "#FFA500"),
                ("LEGACY IMPACT:", "SLA Breaches", "#FF4D4D"),
            ]
            res_lines = [
                ("ROUTING ENGINE:", "Jaanucorp Fleet Mesh", "#00E5FF"),
                ("DISPATCH TIME:", "Sub-3-Minute Ready", "#00FF66"),
                ("FULFILLMENT:", "99.98% On-Time SLA", "#00FF66"),
            ]

        elif archetype == "NEURAL_AI_CORE":
            domain = "AI_DEEP_TECH"
            badge1 = f"{entity_name} NEURAL INFERENCE // DISTRIBUTED COMPUTE CORE"
            shot1_variants = [
                (
                    f"Dramatic macro 35mm lens push into a colossal multi-dimensional crystalline tensor lattice, "
                    f"intense violet and amber synaptic electrical surges arcing under 99% compute saturation in deep obsidian space, "
                    f"intense algorithmic tension, volumetric ray casting, zero humans."
                ),
                (
                    f"Cinematic orbital glide around an imposing synthetic neural intelligence nexus, "
                    f"cascading mathematical tensor equations glowing with high-tension amber discharge, "
                    f"dense cosmic darkness, hyper-detailed crystalline geometry."
                ),
                (
                    f"High-speed forward dolly dive through a dense lattice of glowing neural synapses, "
                    f"flashing crimson attention-layer pulses under extreme inference concurrency, "
                    f"cinematic anamorphic lens flare, deep chiaroscuro contrast."
                )
            ]
            shot2_variants = [
                (
                    f"Majestic slow orbit around a stabilized neural processing nexus, "
                    f"calm indigo filaments and radiant cyan energy rings pulsing in steady harmonic resonance, "
                    f"35mm anamorphic depth of field, pristine mathematical symmetry."
                ),
                (
                    f"Smooth cinematic glide through an immaculate quantum tensor chamber, "
                    f"serene royal blue light channels and warm golden harmonic arcs glowing steadily, "
                    f"pristine zero-drift cognitive architecture."
                ),
                (
                    f"Serene slow-motion camera pull-back revealing a balanced multidimensional intelligence core, "
                    f"pure crystalline facets reflecting tranquil cyan and gold status filaments, "
                    f"sub-15ms token latency atmosphere."
                )
            ]
            cover_desc = (
                f"Next-generation reasoning models and massive token concurrency strain {entity_name} compute clusters. "
                f"Discover how Jaanucorp's hardened inference proxy delivers sub-40ms time-to-first-token resilience."
            )
            h1 = [f"{entity_name} Neural Core:", "Scaling Reasoning Models", "Under Extreme Concurrency"]
            h2 = ["Inference Clusters", "Buckle Under", f"{metric_val}"]
            threat_lines = [
                ("TOKEN CONCURRENCY:", metric_val, "#FF4D4D"),
                ("MEMORY SATURATION:", "KV Cache Spill", "#FFA500"),
                ("LATENCY RISK:", "Inference Degradation", "#FF4D4D"),
            ]
            res_lines = [
                ("INFERENCE PROXY:", "Jaanucorp AI Mesh", "#00E5FF"),
                ("TTFT LATENCY:", "Sub-35ms SLA", "#00FF66"),
                ("THROUGHPUT:", "Zero Dropped Tokens", "#00FF66"),
            ]

        elif archetype == "CYBER_LOCKDOWN":
            domain = "REGULATORY_SECURITY_AUDIT"
            badge1 = f"{entity_name} REGULATORY MANDATE // INCIDENT RADAR"
            shot1_variants = [
                (
                    f"Cinematic slow low-angle tracking push into high-security cyber vault pressure doors sealing shut, "
                    f"pulsing crimson emergency beacon lights cutting through dense atmospheric steam vents, "
                    f"dark obsidian steel threshold reflecting warning flashes, 35mm anamorphic chiaroscuro lighting."
                ),
                (
                    f"Cinematic low-angle Dutch-angle sweep across heavy titanium blast doors with red strobe alarms, "
                    f"pneumatic pressure releases venting steam across polished dark steel floor, "
                    f"intense security lockdown tension, zero human figures."
                ),
                (
                    f"Slow dramatic camera tracking along an obsidian cyber vault corridor under full lockdown, "
                    f"revolving crimson warning beacons casting harsh shadows across armored bulkhead panels, "
                    f"cinematic neo-noir security atmosphere."
                )
            ]
            shot2_variants = [
                (
                    f"Cinematic smooth forward camera tracking through a stabilized enterprise security vault corridor, "
                    f"dual-frequency biometric gate illumination glowing with serene royal blue light channels and amber indicators, "
                    f"polished dark floor reflections, pristine cyber infrastructure."
                ),
                (
                    f"Majestic forward glide down an immaculate high-assurance security perimeter, "
                    f"tranquil cyan indicator columns and emerald status beacons pulsing in calm cadence, "
                    f"bulletproof cryptographic architecture."
                ),
                (
                    f"Smooth symmetrical tracking shot through a reinforced zero-trust ingress aisle, "
                    f"serene royal blue safety channels illuminating dark brushed steel panels, "
                    f"flawless depth of field, 100% audit compliance."
                )
            ]
            cover_desc = (
                f"Severe credential stuffing attacks and zero-day threat vectors just triggered emergency {entity_name} cyber audits. "
                f"As vulnerable monolithic gateways buckle under {metric_val}, discover how Jaanucorp's hardened proxy delivers zero-downtime resilience."
            )
            h1 = [f"{entity_name} Security Audit:", "Hardening Banking Rails", "Against Critical Breaches"]
            h2 = ["Vulnerable Gateways", "Buckle Under", f"{metric_val}"]
            threat_lines = [
                ("THREAT VECTOR:", "Credential Stuffing", "#FF4D4D"),
                ("ATTACK RATE:", metric_val, "#FFA500"),
                ("AUDIT STATUS:", "Urgent Directive", "#FF4D4D"),
            ]
            res_lines = [
                ("PROXY GATEWAY:", "Jaanucorp Hardened Edge", "#00E5FF"),
                ("FILTER LATENCY:", "Sub-120ms SLA", "#00FF66"),
                ("COMPLIANCE:", "100% Verified Safe", "#00FF66"),
            ]

        elif archetype == "SILICON_HARDWARE":
            domain = "SEMICONDUCTOR_FAB_HARDWARE"
            badge1 = f"{entity_name} HARDWARE RADAR // SEMICONDUCTOR LITHOGRAPHY"
            shot1_variants = [
                (
                    f"Macro 35mm lens push-in over a polished silicon wafer micro-die, "
                    f"glowing amber circuit traces overheating with pulsing warning strobes, "
                    f"swirling cryogenic nitrogen mist across reflective cleanroom metal, intense micro-scale tension."
                ),
                (
                    f"Cinematic extreme macro tracking shot across an advanced 3nm semiconductor die, "
                    f"heat dissipation ripples glowing with deep amber thermal radiation under extreme wattage draw, "
                    f"pristine robotic lithography cleanroom, zero human figures."
                ),
                (
                    f"High-speed microscopic dive into intricate multi-layer copper interconnects, "
                    f"pulsing amber resistance flashes reflecting off nano-scale transistors, "
                    f"cinematic anamorphic lens breathing, moody sci-fi industrial lighting."
                )
            ]
            shot2_variants = [
                (
                    f"Cinematic ultra-smooth tracking glide across a pristine 3nm semiconductor wafer disc, "
                    f"electric cyan and gold laser lithography beams etching microscopic circuitry with surgical precision, "
                    f"dense chilled vapor cascading over spotless cleanroom surfaces."
                ),
                (
                    f"Majestic macro glide over a perfectly stabilized microprocessor core, "
                    f"radiant royal blue circuit lines and gold power rails glowing with steady cool luminescence, "
                    f"zero thermal throttling atmosphere."
                ),
                (
                    f"Slow architectural camera pull-back across a cryogenic cleanroom fabrication chamber, "
                    f"pristine robotic arms handling micro-dies under tranquil cyan and emerald status lights, "
                    f"flawless yield rate precision."
                )
            ]
            cover_desc = (
                f"Thermal throttling and micro-die defects threaten next-generation {entity_name} hardware deployment. "
                f"Discover how Jaanucorp's hardened edge firmware maximizes silicon throughput under {metric_val}."
            )
            h1 = [f"{entity_name} Silicon Fab:", "Pushing 3nm Hardware", "To Absolute Limits"]
            h2 = ["Compute Nodes", "Throttle Under", f"{metric_val}"]
            threat_lines = [
                ("CHIP THERMALS:", "98.4°C Threshold", "#FF4D4D"),
                ("POWER SURGE:", metric_val, "#FFA500"),
                ("HARDWARE STRAIN:", "Gate Leakage", "#FF4D4D"),
            ]
            res_lines = [
                ("FIRMWARE ENGINE:", "Jaanucorp Micro-Edge", "#00E5FF"),
                ("CLOCK STABILITY:", "Sub-15μs Jitter", "#00FF66"),
                ("YIELD EFFICIENCY:", "99.9% Peak", "#00FF66"),
            ]

        elif archetype == "FINANCIAL_CONDUIT":
            domain = "FINTECH_HIGH_CONCURRENCY"
            badge1 = f"{entity_name} FINTECH CONDUIT // REAL-TIME SETTLEMENT"
            shot1_variants = [
                (
                    f"High-speed low-angle Dutch-angle dolly sweep along pressurized gold and deep crimson payment conduits, "
                    f"microsecond transaction streams flickering and arcing with amber latency warnings under flash settlement volume, "
                    f"dark obsidian floor with high-contrast reflections."
                ),
                (
                    f"Cinematic rapid tracking shot down a pressurized transaction conduit tunnel, "
                    f"pulsing amber gateway timeout strobes reflecting off metallic cryptographic bus conduits, "
                    f"intense banking rail tension, zero human presence."
                ),
                (
                    f"Dynamic camera push along a high-frequency settlement pipeline, "
                    f"surging amber transaction packets colliding under bank gateway congestion, "
                    f"35mm anamorphic chiaroscuro, cinematic financial urgency."
                )
            ]
            shot2_variants = [
                (
                    f"Smooth cinematic glide down a serene cryptographic settlement corridor, "
                    f"luminous royal blue and warm gold optical conduits pulsing in steady harmonic synchrony, "
                    f"pristine symmetry, reflections on obsidian concrete, zero dropped transactions."
                ),
                (
                    f"Majestic forward tracking shot through an immaculate high-concurrency payment nexus, "
                    f"serene cyan and gold data streams flowing with sub-30ms settlement speed, "
                    f"pristine enterprise fintech architecture."
                ),
                (
                    f"Tranquil architectural glide along a hardened banking rail corridor, "
                    f"vertical emerald and royal blue status indicators glowing with flawless reliability, "
                    f"100% verified settlement throughput."
                )
            ]
            cover_desc = (
                f"Peak UPI settlement volumes and volatile gateway timeouts test {entity_name} payment rails. "
                f"As monolithic payment proxies drop transactions under {metric_val}, Jaanucorp's hardened proxy guarantees sub-120ms settlement."
            )
            h1 = [f"{entity_name} Payment Surge:", "Protecting Settlement Rails", "From Dropped Transactions"]
            h2 = ["Banking Gateways", "Buckle Under", f"{metric_val}"]
            threat_lines = [
                ("PEAK TPS SURGE:", metric_val, "#FF4D4D"),
                ("SETTLEMENT RISK:", "Timeout Spike", "#FFA500"),
                ("LEGACY IMPACT:", "Transaction Drop", "#FF4D4D"),
            ]
            res_lines = [
                ("PAYMENT PROXY:", "Jaanucorp Hardened Ingress", "#00E5FF"),
                ("SETTLEMENT SLA:", "Sub-65ms Latency", "#00FF66"),
                ("TRANSACTION SLA:", "100% Zero-Drop", "#00FF66"),
            ]

        elif archetype == "ORBITAL_MESH":
            domain = "CLOUD_INFRASTRUCTURE_MESH"
            badge1 = f"{entity_name} CLOUD MESH // MULTI-REGION RESILIENCE"
            shot1_variants = [
                (
                    f"Cinematic sweeping orbital perspective tracking across a multi-region cloud mesh over Earth, "
                    f"amber packet drop flares erupting along transatlantic satellite downlinks under severe BGP route contention, "
                    f"intense planetary network drama, deep space chiaroscuro."
                ),
                (
                    f"Dynamic orbital camera tracking past a high-altitude cloud relay constellation, "
                    f"flashing amber failover beacons cutting through atmospheric haze during major cloud zone partition, "
                    f"cinematic anamorphic lens flare, zero humans."
                ),
                (
                    f"Sweeping orbital dive toward Earth's dark hemisphere, "
                    f"interconnected cyan data arcs turning warning amber as network latency spikes across global regions, "
                    f"colossal planetary scale, moody cinematic lighting."
                )
            ]
            shot2_variants = [
                (
                    f"Serene orbital tracking glide over a synchronized planetary Kubernetes cluster, "
                    f"radiant cyan failover arcs and golden satellite downlinks linking seamlessly in real-time, "
                    f"pristine Earth curve, zero-latency global routing."
                ),
                (
                    f"Majestic orbital push over a stabilized global cloud topology, "
                    f"tranquil royal blue data streams and emerald health beacons linking continents without packet loss, "
                    f"pristine high-availability infrastructure."
                ),
                (
                    f"Slow architectural pan over an immaculate multi-region cloud mesh, "
                    f"flawless cyan interconnect arcs linking global nodes with zero downtime, "
                    f"sub-45ms cross-region latency atmosphere."
                )
            ]
            cover_desc = (
                f"Multi-region network partitions and routing flaps threaten global {entity_name} cloud availability. "
                f"Discover how Jaanucorp's autonomous mesh proxy delivers sub-45ms cross-region failover under {metric_val}."
            )
            h1 = [f"{entity_name} Cloud Mesh:", "Multi-Region Failover", "Under Global Partition"]
            h2 = ["Availability Zones", "Partition Under", f"{metric_val}"]
            threat_lines = [
                ("CROSS-REGION TRAFFIC:", metric_val, "#FF4D4D"),
                ("ROUTE PARTITION:", "BGP Latency Spike", "#FFA500"),
                ("FAILOVER STATUS:", "Zone Degraded", "#FF4D4D"),
            ]
            res_lines = [
                ("MESH PROXY:", "Jaanucorp Multi-Region Edge", "#00E5FF"),
                ("FAILOVER SPEED:", "Sub-250ms Routing", "#00FF66"),
                ("GLOBAL UPTIME:", "99.999% SLA", "#00FF66"),
            ]

        elif archetype == "FIBER_PHOTONIC":
            domain = "OPTICAL_TELECOM_INFRASTRUCTURE"
            badge1 = f"{entity_name} SUBSEA OPTICAL // 800 GBPS PHOTONIC CORE"
            shot1_variants = [
                (
                    f"Cinematic low-angle sweep across an abyssal ocean subsea fiber optic cable junction, "
                    f"amber laser attenuation strobes flashing through deep indigo water under extreme terabit congestion, "
                    f"underwater particles, atmospheric oceanic darkness, 35mm anamorphic lighting."
                ),
                (
                    f"Macro camera tracking along high-density pure glass fiber optic strands, "
                    f"amber light refraction pulses warning of optical signal degradation under massive packet throughput, "
                    f"deep obsidian shadow, cinematic optical tension, zero humans."
                ),
                (
                    f"Cinematic underwater glide alongside armored subsea fiber trunks, "
                    f"crimson status beacons pulsing against dark oceanic trenches under cable pressure strain, "
                    f"moody sci-fi deep-sea cinematography."
                )
            ]
            shot2_variants = [
                (
                    f"Smooth cinematic macro glide along a stabilized photonic cross-connect core, "
                    f"pristine pure-glass fiber bundles transmitting coherent neon cyan and gold laser beams with zero packet loss, "
                    f"flawless optical clarity, high-speed photonic switching."
                ),
                (
                    f"Majestic tracking shot through an immaculate optical regeneration facility, "
                    f"serene royal blue laser conduits and warm golden photonic filaments glowing steadily, "
                    f"800 Gbps subsea line operating with absolute zero jitter."
                ),
                (
                    f"Slow architectural push through a subsea cable landing station terminal, "
                    f"tranquil cyan laser channels illuminating dark titanium conduits with pristine reflections, "
                    f"100% optical signal integrity."
                )
            ]
            cover_desc = (
                f"Surging international bandwidth and subsea fiber link congestion test {entity_name}'s optical core. "
                f"Discover how Jaanucorp's hardened optical proxy routes {metric_val} with zero jitter and zero packet loss."
            )
            h1 = [f"{entity_name} Optical Core:", "Hardening 800G Subsea", "Against Massive Congestion"]
            h2 = ["Optical Conduits", "Saturate Under", f"{metric_val}"]
            threat_lines = [
                ("BANDWIDTH SURGE:", metric_val, "#FF4D4D"),
                ("OPTICAL JITTER:", "Signal Attenuation", "#FFA500"),
                ("LINK HEALTH:", "High Latency Warning", "#FF4D4D"),
            ]
            res_lines = [
                ("PHOTONIC PROXY:", "Jaanucorp Optical Ingress", "#00E5FF"),
                ("THROUGHPUT:", "800 Gbps Verified", "#00FF66"),
                ("PACKET LOSS:", "Absolute 0.00%", "#00FF66"),
            ]

        else: # HIGH_SPEED_RACK_DOLLY
            domain = "ENTERPRISE_HIGH_CONCURRENCY"
            badge1 = f"{entity_name} ENTERPRISE SCALE // HIGH-CONCURRENCY ARCHITECTURE"
            shot1_variants = [
                (
                    f"Cinematic high-speed low-angle Dutch-angle dolly sweep across matte-black server cabinets under 98% memory load, "
                    f"amber warning strobes reflecting on polished obsidian concrete, intense technical tension, 35mm anamorphic lens."
                ),
                (
                    f"Rapid low-angle camera glide past titanium blade server arrays with flashing amber warning indicators, "
                    f"deep obsidian shadows, liquid cooling fluid circulating rapidly, zero humans."
                ),
                (
                    f"Cinematic tracking push down an imposing server vault aisle, "
                    f"rhythmic amber saturation lights reflecting across polished dark flooring under heavy database load, "
                    f"intense enterprise engineering atmosphere."
                )
            ]
            shot2_variants = [
                (
                    f"Smooth cinematic forward dolly tracking down a serene dark server vault aisle, vertical royal blue LED indicator columns "
                    f"pulsing in steady rhythm with warm golden accents, pristine symmetry, flawless depth of field."
                ),
                (
                    f"Majestic forward tracking through an immaculate enterprise data center aisle, "
                    f"vertical cyan status columns and emerald ready lights glowing with steady quiet power, "
                    f"sub-120ms response time architecture."
                ),
                (
                    f"Tranquil architectural camera glide down a stabilized server corridor, "
                    f"serene royal blue illumination reflecting on dark granite tiles, "
                    f"zero lock contention, pristine database throughput."
                )
            ]
            cover_desc = (
                f"Rapid traffic bursts and database lock contention threaten enterprise application uptime. "
                f"Discover how Jaanucorp's high-concurrency architecture delivers sub-120ms SLAs and bulletproof scalability."
            )
            h1 = [f"{entity_name} Enterprise Surge:", "Scaling Systems Under", "Extreme Concurrency"]
            h2 = ["Monolithic Backends", "Buckle Under", f"{metric_val}"]
            threat_lines = [
                ("THREAT VECTOR:", f"High-Rate Surge ({archetype})", "#FF4D4D"),
                ("INCOMING RATE:", metric_val, "#FFA500"),
                ("LEGACY IMPACT:", "Monolithic Saturation", "#FF4D4D"),
            ]
            res_lines = [
                ("PROXY GATEWAY:", "Jaanucorp Hardened Edge", "#00E5FF"),
                ("EDGE CONCURRENCY:", "Sub-120ms SLA", "#00FF66"),
                ("DATABASE LOCKS:", "Zero Contention", "#00FF66"),
            ]

        shot1 = shot1_variants[var_idx]
        shot2 = shot2_variants[var_idx]

        return {
            "domain": domain,
            "archetype": archetype,
            "editorial_badge_phase1": badge1,
            "phase1_headline": h1,
            "phase4_headline": ["SCALE WITHOUT THE CRASH."],
            "cover_direction": {
                "hook_badge": badge1,
                "main_headline": [f"{entity_name.upper()} SCALE", "UNDER CONCURRENCY SURGE"],
                "highlight_words": ["SCALE", "SURGE", entity_name.upper()],
                "interesting_description": cover_desc,
            },
            "shot1_prompt": self.clean_prompt(shot1),
            "shot2_prompt": self.clean_prompt(shot2),
            "cover_direction": {
                "hook_badge": badge1,
                "main_headline": [f"{entity_name.upper()} SCALE", "OVERLOADS MONOLITHS", metric_val.upper()],
                "highlight_words": ["SCALE", "OVERLOADS", entity_name.upper()],
                "telemetry_summary": [
                    (threat_lines[0][0], threat_lines[0][1], threat_lines[0][2]),
                    ("HARDENED SLA:", "Sub-85ms Resilience", "#00FF66"),
                    ("AUDIT STATUS:", "100% Verified Safe", "#00E5FF"),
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
        and rewrites the director prompt to fix lighting, framing, biomechanics, and artifacts,
        preserving the active archetype domain.
        """
        print(f"[StorytellerAgent] Applying Watcher AI corrections: \"{directorial_corrections}\"")

        archetype = self.detect_archetype(news_title, summary)
        entities = self.extract_incident_entities(news_title, summary)
        entity_name = entities["entity"]

        if self.client:
            refine_instructions = f"""
You are an elite Film Director revising a cinematic video prompt based on critique from your Director of Photography (DoP).
Original Scene Prompt: {original_prompt}
DoP Critique & Directorial Corrections: {directorial_corrections}
Domain: {archetype}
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
                print(f"[StorytellerAgent] LLM refinement error: {e}. Using contextual directorial rewrite.")

        # Contextual directorial rewrite matching the active archetype domain (NO WALKING HUMANS!)
        if archetype == "CONSUMER_TRAFFIC_SURGE":
            refined = (
                f"Cinematic wide low-angle camera glide across reflective obsidian skyscraper glass, "
                f"dense golden and electric blue data pulses cascading toward a central {entity_name} nexus, "
                f"atmospheric night mist, boosted chiaroscuro contrast, 35mm anamorphic lens breathing, zero human figures."
            )
        elif archetype == "QUICK_COMMERCE_LOGISTICS":
            refined = (
                f"Cinematic ground-level tracking push along multi-tiered maglev tracks, "
                f"high-speed automated cargo pods zipping under focused cyan and amber laser guidance rails, "
                f"atmospheric industrial haze, deep obsidian contrast, zero human figures."
            )
        elif archetype == "NEURAL_AI_CORE":
            refined = (
                f"Macro 35mm slow orbital glide around an imposing crystalline tensor neural core, "
                f"pulsing with deep indigo and brilliant cyan synaptic discharge in obsidian void, "
                f"volumetric light rays, pristine mathematical symmetry, zero human figures."
            )
        elif archetype == "CYBER_LOCKDOWN":
            refined = (
                f"Cinematic low-angle slow dolly push-in toward heavy titanium cyber vault pressure doors, "
                f"dual-frequency biometric illumination glowing with serene royal blue and amber indicators, "
                f"polished dark floor reflections, dense atmospheric steam, zero human figures."
            )
        elif archetype == "FINANCIAL_CONDUIT":
            refined = (
                f"Cinematic steady forward glide along pressurized cryptographic settlement bus conduits, "
                f"warm gold and royal blue microsecond transaction pulses reflecting on dark obsidian steel, "
                f"flawless depth of field, 35mm anamorphic chiaroscuro, zero human presence."
            )
        elif archetype == "SILICON_HARDWARE":
            refined = (
                f"Macro 35mm lens tracking shot across a cryogenic silicon semiconductor die, "
                f"radiant gold and electric blue circuit lines glowing under focused laser lithography beams, "
                f"chilled nitrogen mist swirling over polished cleanroom surfaces, zero human presence."
            )
        elif archetype == "ORBITAL_MESH":
            refined = (
                f"Majestic sweeping orbital tracking shot across an illuminated cloud constellation over Earth, "
                f"radiant cyan failover arcs and golden satellite downlinks linking seamlessly, "
                f"deep space chiaroscuro, zero-latency global mesh."
            )
        elif archetype == "FIBER_PHOTONIC":
            refined = (
                f"Macro camera glide along pure glass optical cross-connect fiber bundles, "
                f"coherent neon cyan laser beams transmitting at 800 Gbps, "
                f"deep shadow contrast, surgical optical precision, zero human presence."
            )
        else:
            refined = (
                f"Cinematic low-angle slow dolly push-in down an imposing enterprise server vault aisle, "
                f"matte-black server racks humming with rhythmic cyan indicator LEDs pulsing along steel channels, "
                f"polished obsidian floor reflecting amber safety lights, 35mm anamorphic lens breathing, zero human figures."
            )

        return {
            "narrative_logline": f"Revised cut for {archetype}: boosted chiaroscuro contrast, lowered camera angle, and strictly eliminated humanoid motion.",
            "director_prompt": self.clean_prompt(refined),
            "director_notes": "Lower camera angle, boosted cyan/amber contrast, 35mm anamorphic blur, zero humanoid characters."
        }

    def direct_3beat_synergy_story(self, news_title: str, summary: str, trend_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Synthesizes a 3-beat narrative video story connecting input news directly to the output reel:
        - Beat 1 (0 to 3.8s): The Incident / Real-World Friction (Realistic smartphone/terminal alert)
        - Beat 2 (3.8 to 7.8s): The Architectural Bottleneck (System telemetry / database lock contention)
        - Beat 3 (7.8 to 11.2s): The Engineered Solution (Jaanucorp multi-gateway failover / high-throughput architecture)
        - Synthesizes matching human voiceover script and kinetic typography
        """
        text = (news_title + " " + summary).lower()

        # 1. Fintech & Banking Outage / UPI Decline
        if any(k in text for k in ["coinbase", "inr", "bank", "banking", "withdrawal", "payment", "upi", "fintech", "wallet", "razorpay", "paytm", "settlement"]):
            domain = "FINTECH_TRANSACTION_FAILURE"
            b1_headline = ["BANK PARTNER OUTAGE", "FREEZES CUSTOMER FUNDS"]
            b1_word = "FREEZES"
            b1_tag = "BANKING INCIDENT // GATEWAY OUTAGE"
            b1_kicker = "RADAR // 504 TIMEOUT"
            b1_cards = [
                {"metric": "100% FREEZE", "title": "CUSTOMER WITHDRAWALS", "desc": "Pending payout timeout cascade", "status": "CRITICAL ALERT", "accent": (239, 68, 68)},
                {"metric": "504 ERROR", "title": "BANK API TIMEOUT", "desc": "Partner webhook unresponsive", "status": "OFFLINE", "accent": (245, 158, 11)},
                {"metric": "Rs 10Cr+", "title": "DAILY REVENUE RISK", "desc": "Support queues surge with disputes", "status": "HIGH RISK", "accent": (239, 68, 68)},
            ]
            b1_prompt = "Cinematic photorealistic macro shot of a sleek smartphone in dark modern office displaying a red alert 'INR Withdrawal Suspended: Bank Partner Timeout', high tension chiaroscuro lighting, 8k render, photorealistic, no blur, no text overlay"
            b1_narration = "When banking partners fail, customer transactions freeze instantly."

            b2_headline = ["SINGLE GATEWAYS ARE A", "SILENT POINT OF FAILURE"]
            b2_word = "FAILURE"
            b2_tag = "SYSTEM BOTTLENECK // TIMEOUT CASCADE"
            b2_kicker = "DIAGNOSTIC // QUEUE LOCK"
            b2_cards = [
                {"metric": "SINGLE", "title": "POINT OF FAILURE", "desc": "Zero automated secondary routing", "status": "BOTTLENECK", "accent": (245, 158, 11)},
                {"metric": "98% DROP", "title": "SETTLEMENT PIPELINE", "desc": "Contention halts transaction flow", "status": "SATURATED", "accent": (239, 68, 68)},
                {"metric": ">120 SEC", "title": "RETRY QUEUE SPIKE", "desc": "Default timeout cascade fails", "status": "THREAD LOCK", "accent": (245, 158, 11)},
            ]
            b2_prompt = "Cinematic technical system telemetry terminal displaying '504 Gateway Timeout: Bank API Unreachable', transaction queue spiking to 99%, dark obsidian cyber theme, amber alert graphs, 8k"
            b2_narration = "Single payment gateways create a silent single point of failure."

            b3_headline = ["AUTONOMOUS MULTI-BANK", "ZERO DOWNTIME ROUTING"]
            b3_word = "ZERO"
            b3_tag = "JAANUCORP SOLUTIONS // RESILIENT SCALE"
            b3_kicker = "SOLUTION // SUB-50MS FAILOVER"
            b3_cards = [
                {"metric": "<50ms", "title": "AUTONOMOUS FAILOVER", "desc": "Instant multi-bank traffic rerouting", "status": "VERIFIED SLA", "accent": (6, 182, 212)},
                {"metric": "99.99%", "title": "SETTLEMENT UPTIME", "desc": "Zero manual intervention required", "status": "ACTIVE", "accent": (16, 185, 129)},
                {"metric": "MULTI-BANK", "title": "RESILIENT MESH", "desc": "Scale with resilience at jaanucorp.com", "status": "ENTERPRISE", "accent": (6, 182, 212)},
            ]
            b3_prompt = "Cinematic futuristic cloud architecture topology with multi-bank failover routing lines glowing in electric cyan and gold, sub-50ms latency metrics, pristine server infrastructure, 8k"
            b3_narration = "Jaanucorp engineers multi-bank failover with zero downtime. Visit jaanucorp dot com."

        # 2. Concurrency Surge / Scale Breakdown
        elif any(k in text for k in ["matrimony", "concurrency", "traffic", "surge", "50,000", "users", "scale", "crash", "down", "outage", "spikes", "cloud"]):
            domain = "HIGH_CONCURRENCY_BREAKDOWN"
            b1_headline = ["TRAFFIC SURGE CRASHES", "LEGACY CLOUD BACKENDS"]
            b1_word = "CRASHES"
            b1_tag = "CONCURRENCY CRISIS // 50K+ USERS"
            b1_kicker = "ALERT // POD CRASHLOOP"
            b1_cards = [
                {"metric": "50,000+", "title": "ACTIVE USER SURGE", "desc": "Traffic spike overwhelms cloud pods", "status": "CRITICAL ALERT", "accent": (239, 68, 68)},
                {"metric": "504 FAIL", "title": "GATEWAY TIMEOUT", "desc": "Microservices stop responding", "status": "CRASH LOOP", "accent": (245, 158, 11)},
                {"metric": "38% DROP", "title": "CHECKOUT ABANDONMENT", "desc": "User sessions terminated abruptly", "status": "REVENUE LEAK", "accent": (239, 68, 68)},
            ]
            b1_prompt = "Cinematic photorealistic macro shot of a smartphone in dark office displaying an Indian checkout screen with a red '504 Gateway Timeout: Server Unresponsive' error, high tension chiaroscuro, 8k, photorealistic"
            b1_narration = "Cloud backends crash when traffic crosses fifty thousand users."

            b2_headline = ["DATABASE CONTENTION", "LOCKS INFRASTRUCTURE"]
            b2_word = "LOCKS"
            b2_tag = "SYSTEM BOTTLENECK // CONNECTION SATURATION"
            b2_kicker = "DIAGNOSTIC // 98% SATURATION"
            b2_cards = [
                {"metric": "98% FULL", "title": "CONNECTION POOL", "desc": "Monolithic database saturated", "status": "SATURATED", "accent": (239, 68, 68)},
                {"metric": "100% CPU", "title": "THREAD EXHAUSTION", "desc": "Read-write locks freeze queries", "status": "THREAD LOCK", "accent": (245, 158, 11)},
                {"metric": "ZERO", "title": "AUTOSCALE HEADROOM", "desc": "Container spin-up lag > 90s", "status": "BOTTLENECK", "accent": (245, 158, 11)},
            ]
            b2_prompt = "Cinematic system architecture dashboard showing database connection pool saturation at 98%, red latency spikes, glowing amber warning metrics, dark obsidian terminal theme, 8k"
            b2_narration = "Monolithic database contention locks up production servers."

            b3_headline = ["EDGE-ROUTED SCALE", "ZERO DOWNTIME FAILOVER"]
            b3_word = "ZERO"
            b3_tag = "JAANUCORP SOLUTIONS // EXTREME CONCURRENCY"
            b3_kicker = "BENCHMARK // SUB-40MS EDGE"
            b3_cards = [
                {"metric": "<40ms", "title": "DISTRIBUTED EDGE ROUTE", "desc": "Edge nodes absorb 90% of dynamic reads", "status": "VERIFIED SLA", "accent": (6, 182, 212)},
                {"metric": "100%", "title": "THROUGHPUT RETENTION", "desc": "Virtual pool prevents DB lockups", "status": "ACTIVE", "accent": (16, 185, 129)},
                {"metric": "ZERO", "title": "DOWNTIME FAILOVER", "desc": "Scale with resilience at jaanucorp.com", "status": "ENTERPRISE", "accent": (6, 182, 212)},
            ]
            b3_prompt = "Cinematic futuristic cloud architecture topology with distributed edge caching nodes glowing in electric cyan, 100% throughput status, sub-40ms response time, 8k"
            b3_narration = "Jaanucorp deploys edge routing to guarantee zero downtime. Visit jaanucorp dot com."

        # 3. Cybersecurity, Breaches & RBI Audits
        elif any(k in text for k in ["audit", "cyber", "security", "rbi", "breach", "cert-in", "attack", "hack", "ransomware", "vulnerability"]):
            domain = "CYBERSECURITY_COMPLIANCE_AUDIT"
            b1_headline = ["RBI SECURITY AUDIT", "FINDS CRITICAL ZERO-DAYS"]
            b1_word = "CRITICAL"
            b1_tag = "SECURITY INCIDENT // COMPLIANCE MANDATE"
            b1_kicker = "AUDIT // ZERO-DAY DETECTED"
            b1_cards = [
                {"metric": "ZERO-DAY", "title": "SECURITY AUDIT ALERT", "desc": "Regulatory scan exposes vulnerability", "status": "CRITICAL ALERT", "accent": (239, 68, 68)},
                {"metric": "EXPOSED", "title": "INTERNAL ENDPOINTS", "desc": "Debug routes routed to public DNS", "status": "UNSHIELDED", "accent": (245, 158, 11)},
                {"metric": "RBI AUDIT", "title": "COMPLIANCE PENALTY", "desc": "Operational freeze and penalty risk", "status": "HIGH RISK", "accent": (239, 68, 68)},
            ]
            b1_prompt = "Cinematic operations terminal displaying red vulnerability alerts 'RBI MANDATED SECURITY AUDIT: ZERO-DAY EXPLOIT DETECTED', dark cybersecurity room ambiance, 8k render"
            b1_narration = "Security audits are catching enterprise platforms with critical zero-days."

            b2_headline = ["EXPOSED API ENDPOINTS", "LEAKING PRODUCTION DATA"]
            b2_word = "LEAKING"
            b2_tag = "VULNERABILITY VECTOR // PRIVILEGE ESCALATION"
            b2_kicker = "DIAGNOSTIC // UNPROTECTED ROUTE"
            b2_cards = [
                {"metric": "NO AUTH", "title": "TOKEN PRIVILEGE ESCAPE", "desc": "Legacy tokens allow unauthorized access", "status": "VULNERABILITY", "accent": (239, 68, 68)},
                {"metric": "UNSHIELDED", "title": "DATABASE QUERIES", "desc": "Automated credential stuffing attacks", "status": "EXPLOITED", "accent": (245, 158, 11)},
                {"metric": "0 RATE", "title": "MISSING RATE LIMITING", "desc": "Brute-force floods bypass detection", "status": "BOTTLENECK", "accent": (245, 158, 11)},
            ]
            b2_prompt = "Macro technical terminal displaying compromised API access tokens and unauthorized query alerts, glowing crimson code lines on dark screen, cinematic depth of field, 8k"
            b2_narration = "Unshielded API endpoints leak sensitive production database records."

            b3_headline = ["ZERO-TRUST ENCRYPTION", "COMPLIANCE-FIRST DEFENSE"]
            b3_word = "DEFENSE"
            b3_tag = "JAANUCORP SOLUTIONS // ENTERPRISE SECURITY"
            b3_kicker = "SECURITY // 100% AUDIT PASS"
            b3_cards = [
                {"metric": "100%", "title": "ZERO-TRUST ENCRYPTION", "desc": "End-to-end cryptographic shielding", "status": "VERIFIED SLA", "accent": (6, 182, 212)},
                {"metric": "CERT-IN", "title": "COMPLIANCE CERTIFIED", "desc": "Automated RBAC access defense", "status": "HARDENED", "accent": (16, 185, 129)},
                {"metric": "24/7", "title": "SECURITY CODE AUDIT", "desc": "Protect your stack at jaanucorp.com", "status": "ENTERPRISE", "accent": (6, 182, 212)},
            ]
            b3_prompt = "Cinematic high-security cryptographic vault interface with glowing emerald encryption status and biometric authorization conduits, 8k, dark obsidian aesthetic"
            b3_narration = "Jaanucorp conducts code audits and zero-trust defense. Secure your stack at jaanucorp dot com."

        # 4. Default / Technical SEO & E-commerce
        else:
            domain = "PERFORMANCE_CONVERSION_LEAK"
            b1_headline = ["SLOW MOBILE LATENCY", "KILLS 40% CONVERSIONS"]
            b1_word = "KILLS"
            b1_tag = "CONVERSION LEAK // TIER-2/3 LATENCY"
            b1_kicker = "LATENCY RADAR // 4.2s LCP"
            b1_cards = [
                {"metric": "40% LOSS", "title": "CHECKOUT DROP SPIKE", "desc": "Cart abandonment spikes above 2.4s", "status": "CRITICAL ALERT", "accent": (239, 68, 68)},
                {"metric": "4.2s LCP", "title": "SLOW MOBILE LATENCY", "desc": "Tier-2/3 devices experience severe lag", "status": "HIGH LATENCY", "accent": (245, 158, 11)},
                {"metric": "THREAD LOCK", "title": "MAIN-THREAD FREEZE", "desc": "Default Next/Shopify bundles overload", "status": "MEMORY SPIKE", "accent": (239, 68, 68)},
            ]
            b1_prompt = "Cinematic macro shot of an Indian mobile checkout cart with spinning loading wheel stuck at 99%, red alert 'Cart Abandonment Spike', moody dramatic lighting, 8k"
            b1_narration = "Slow mobile latency bleeds Indian checkout conversion revenue."

            b2_headline = ["CLIENT-SIDE JAVASCRIPT", "CHOKES CORE WEB VITALS"]
            b2_word = "CHOKES"
            b2_tag = "FRONTEND BOTTLENECK // LCP > 3.8s"
            b2_kicker = "DIAGNOSTIC // THREAD LOCK"
            b2_cards = [
                {"metric": "1.8MB JS", "title": "BLOATED CLIENT BUNDLE", "desc": "Massive JavaScript delays first render", "status": "PAYLOAD BLOAT", "accent": (245, 158, 11)},
                {"metric": "480ms", "title": "INTERACTION DELAY (INP)", "desc": "Hydration halts touch responsiveness", "status": "FAILING METRIC", "accent": (239, 68, 68)},
                {"metric": "-65%", "title": "GOOGLE SEO RANKING", "desc": "Organic traffic bleeds on Core Web Vitals", "status": "RANKING DROP", "accent": (245, 158, 11)},
            ]
            b2_prompt = "Cinematic performance audit waterfall graph on dark monitor displaying failing red Core Web Vitals, LCP 4.2 seconds, INP 480ms, 8k render"
            b2_narration = "Default frontend bundles choke mobile devices under scale."

            b3_headline = ["SUB-1.1s SSR ENGINES", "MAXIMUM GOOGLE RANKING"]
            b3_word = "MAXIMUM"
            b3_tag = "JAANUCORP SOLUTIONS // RESILIENT SCALE"
            b3_kicker = "BENCHMARK // 0.8s LCP"
            b3_cards = [
                {"metric": "0.8s LCP", "title": "SUB-SECOND SSR ENGINE", "desc": "Server-rendered lightweight code <120KB", "status": "VERIFIED SLA", "accent": (6, 182, 212)},
                {"metric": "14 PoPs", "title": "INDIAN EDGE NETWORK", "desc": "Distributed caching across Indian cities", "status": "ACCELERATED", "accent": (16, 185, 129)},
                {"metric": "100% GREEN", "title": "CORE WEB VITALS SCORE", "desc": "Boost conversions at jaanucorp.com", "status": "OPTIMIZED", "accent": (6, 182, 212)},
            ]
            b3_prompt = "Cinematic futuristic mobile screen benchmark displaying 100% green Core Web Vitals score, LCP 0.8 seconds, instant sub-second checkout, glowing cyan accents, 8k"
            b3_narration = "Jaanucorp builds sub-second SSR engines. Boost conversions at jaanucorp dot com."

        full_narration = f"{b1_narration} {b2_narration} {b3_narration}"

        return {
            "domain": domain,
            "beat1": {
                "headline": b1_headline,
                "highlight_word": b1_word,
                "category_tag": b1_tag,
                "kicker": b1_kicker,
                "cards": b1_cards,
                "visual_prompt": b1_prompt,
                "narration": b1_narration,
                "duration": 3.8
            },
            "beat2": {
                "headline": b2_headline,
                "highlight_word": b2_word,
                "category_tag": b2_tag,
                "kicker": b2_kicker,
                "cards": b2_cards,
                "visual_prompt": b2_prompt,
                "narration": b2_narration,
                "duration": 4.0
            },
            "beat3": {
                "headline": b3_headline,
                "highlight_word": b3_word,
                "category_tag": b3_tag,
                "kicker": b3_kicker,
                "cards": b3_cards,
                "visual_prompt": b3_prompt,
                "narration": b3_narration,
                "duration": 3.7
            },
            "full_voiceover_script": full_narration,
            "editorial_badge_phase1": b1_tag,
            "phase1_headline": b1_headline,
            "cover_headline": " ".join(b1_headline),
            "cover_badge": b1_tag,
            "archetype": domain
        }


storyteller_agent = StorytellerDirectorAgent()
