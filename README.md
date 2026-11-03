# Autonomous Digital Marketing & Lead Generation Engine
### Tailored for a Software Development Studio (Indian Market Focus)

An automated, data-driven content engine that eliminates manual brainstorming, detects acute engineering and business problems across the Indian tech ecosystem in real time, and synthesizes them into high-converting social campaigns and Canva visual carousels.

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph S1["Stage 1: Autonomous Indian Tech Radar"]
        A1["Medianama<br/>(Fintech, RBI, UPI, Policy)"]
        A2["Inc42 & YourStory<br/>(Startups, D2C, Funding)"]
        A3["ET Tech & Google News IN<br/>(Enterprise, Cyberattacks)"]
        A1 & A2 & A3 --> B["Recency Decay & Problem Scoring Engine"]
        B --> C["Ranked Problem Dossier<br/>+ Target Client Persona"]
    end

    subgraph S2["Stage 2: Multi-Pillar Hook Engine"]
        C --> D["Capability Analyzer"]
        D --> E1["⚡ Technical SEO<br/>(Core Web Vitals, SSR, Crawlability)"]
        D --> E2["🛠️ Web Engine<br/>(Failover Routing, Caching, APIs)"]
        D --> E3["🎨 UI/UX Design<br/>(1-Click Mobile UPI, Ergonomics)"]
        E1 & E2 & E3 --> F["Anti-Cliché Copywriter<br/>(Zero emojis, executive standard)"]
        F --> G1["3 Hook Angles (Cold Open, Paradox, Fix)"]
        F --> G2["LinkedIn Memo & Twitter Thread"]
        F --> G3["5-Slide Canva Blueprint"]
    end

    subgraph S3["Stage 3: Canva Asset Generator"]
        G3 --> H["Canva MCP Server / Connect API"]
        H --> I["Editable 5-Slide Presentation in Canva"]
        I --> J["High-Res PNG / PDF Carousel Export"]
    end

    subgraph Storage["Output & Records"]
        G2 & G3 & J --> K["output/campaign_YYYYMMDD_HHMMSS.json"]
    end
```

---

## Pipeline Breakdown

### Stage 1: The Indian Tech Radar (`trend_listener.py`)
* **Zero-Input Monitoring:** Monitors RSS feeds and real-time news across Medianama, Inc42, YourStory, Economic Times Tech, and Google News India (`gl=IN`).
* **Problem Scoring:** Looks for acute business and engineering friction points: *UPI technical declines, payment gateway outages, checkout drop-offs, mobile latency in Tier 2/3 cities, API security breaches, compliance shifts*.
* **Client Persona Mapping:** Classifies each story to the right buyer persona (*FinTech PMs, Indian D2C Founders, Post-Seed Startup CTOs, SME Leaders*).
* **Domestic Filter:** Deducts score from foreign syndicated news to ensure 100% focus on the domestic Indian market.

### Stage 2: Anti-Cliché Multi-Pillar Hook Engine (`hook_engine.py`)
* **Intelligent Capability Injection:** Dynamically incorporates three core dev studio pillars based on the problem:
  1. **Web Engine Architecture:** Multi-gateway failover routing, microservices, edge caching.
  2. **Technical SEO:** Core Web Vitals optimization (LCP < 1.1s, INP), Server-Side Rendering (SSR).
  3. **UI/UX Product Design:** Native UPI intent sheets, mobile thumb ergonomics, cognitive drop-off elimination.
* **Anti-AI Executive Tone:** 
  - Strictly **zero emojis** (no `🛠️`, `🎨`, `⚡`, `🚀`, `👇`).
  - No hashtag walls (max 0–2 clean tags).
  - Written in the tone of a **Principal Software Architect** writing a technical memo.
  - Rooted in hard numbers (₹ Lakhs/Crores, milliseconds, failure percentages).

### Stage 3: Canva Asset Generator (`canva_builder.py`)
* **Live Canva MCP Integration:** Converts campaign blueprints into editable 5-slide presentations directly inside your Canva account (`DAHZ1m4fde0`).
* **Visual Aesthetic:** Minimalist, Swiss-style typography with generous whitespace (no clip-art or cartoon icons).
* **High-Res Export:** Renders the design into high-resolution PNGs and PDFs ready for social carousel upload.

---

## File Structure

```text
DM automation/
├── .env                       # API keys (optional: GEMINI_API_KEY)
├── .gitignore                  # Keeps credentials and outputs private
├── config.py                  # Feeds, keywords, scoring weights, and niche profiles
├── trend_listener.py          # Stage 1: Autonomous trend listener
├── hook_engine.py             # Stage 2: Anti-cliché multi-pillar copy engine
├── canva_builder.py           # Stage 3: Canva payload generator
├── main.py                    # Master orchestrator CLI script
├── README.md                  # System architecture documentation
└── output/                    # Generated campaign JSON packages
```

---

## Quick Start Guide

### 1. Environment Setup
```powershell
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Dependencies installed: requests, feedparser, python-dotenv, google-genai
```

### 2. Run the Full Pipeline
```powershell
.\.venv\Scripts\python.exe main.py
```
This automatically:
1. Mines the top fresh problem from the Indian tech radar.
2. Drafts the multi-pillar campaign and hooks.
3. Packages the Canva blueprint and outputs a ready-to-publish LinkedIn post.
