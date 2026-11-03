"""
Configuration for the Autonomous Trend Listener.
Tailored for a Software Development Studio targeting the Indian market,
focusing on real engineering problems, tech bottlenecks, and commercial solutions.
"""

NICHE_PROFILES = {
    "indian_dev_studio": {
        "display_name": "Indian Dev Studio (Problems & Solutions)",
        "description": "Indian tech, fintech, D2C, startup scaling issues, and enterprise software bottlenecks.",
        "rss_feeds": [
            {
                "name": "Inc42 (Startups & Tech)",
                "url": "https://inc42.com/feed/",
                "category": "indian_startups"
            },
            {
                "name": "YourStory (Tech & Innovation)",
                "url": "https://yourstory.com/feed",
                "category": "indian_startups"
            },
            {
                "name": "Medianama (Digital Policy, FinTech & Telecom)",
                "url": "https://www.medianama.com/feed/",
                "category": "policy_and_fintech"
            },
            {
                "name": "ET Tech (Software & Enterprise)",
                "url": "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms",
                "category": "indian_enterprise"
            },
            {
                "name": "Livemint Tech",
                "url": "https://www.livemint.com/rss/technology",
                "category": "industry_trends"
            }
        ],
        "google_news_queries": [
            'India ("payment gateway" OR UPI OR Razorpay OR NPCI) (failure OR update OR checkout OR friction OR mandate)',
            'India D2C ("ecommerce" OR Shopify OR "custom app" OR quick commerce) (checkout OR mobile OR latency OR scale)',
            'India ("startups" OR "SME") ("custom software" OR "tech debt" OR "app development" OR automation OR ERP)',
            'India ("AI adoption" OR "AI automation") ("enterprises" OR "startups" OR "business")',
            'Indian startups (downtime OR outage OR architecture OR rewrite OR "cyber attack")'
        ],
        "problem_keywords": [
            "downtime", "failure", "outage", "drop-off", "slow", "latency", "crash",
            "friction", "bug", "breach", "leak", "tech debt", "churn", "expensive",
            "costly", "ban", "mandate", "regulations", "rewrite", "scam"
        ],
        "solution_keywords": [
            "custom", "architecture", "microservices", "scale", "automation", "api",
            "integration", "optimization", "refactor", "security", "failover",
            "headless", "ai agent", "audit", "framework", "performance"
        ],
        "india_context_keywords": [
            "upi", "npci", "rbi", "razorpay", "tier 2", "tier 3", "d2c", "ondc",
            "whatsapp", "sme", "crore", "lakh", "meity", "delaware", "rupee", "quick commerce"
        ]
    },
    "indian_fintech_and_commerce": {
        "display_name": "Indian FinTech, UPI & Commerce",
        "description": "High-velocity financial tech, payments compliance, and ecommerce infrastructure in India.",
        "rss_feeds": [
            {
                "name": "Medianama FinTech",
                "url": "https://www.medianama.com/feed/",
                "category": "fintech_policy"
            },
            {
                "name": "Inc42 FinTech",
                "url": "https://inc42.com/feed/",
                "category": "startups"
            }
        ],
        "google_news_queries": [
            'India UPI NPCI rules 2026',
            'India payment gateway downtime Razorpay Cashfree PayU',
            'India ONDC ecommerce tech'
        ],
        "problem_keywords": ["failure", "downtime", "chargeback", "kyc", "fraud", "penalty", "delay"],
        "solution_keywords": ["routing", "multi-gateway", "failover", "reconciliation", "api integration"],
        "india_context_keywords": ["upi", "npci", "rbi", "razorpay", "ondc", "pinelabs", "crore"]
    }
}

DEFAULT_NICHE = "indian_dev_studio"
DEFAULT_MAX_RESULTS = 5
