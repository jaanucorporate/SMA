"""
Autonomous Trend Listener & Mining Engine - Indian Dev Studio Edition.
Monitors Indian tech, startup, and commerce publications (Medianama, Inc42, YourStory, ET Tech)
and Google News India to identify acute business & engineering bottlenecks,
formulating Problem-and-Solution hooks for a software development agency.
"""

import sys
import re
import html
import time
import calendar
import urllib.parse
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import requests
import feedparser

from config import NICHE_PROFILES, DEFAULT_NICHE

# Force UTF-8 on Windows stdout/stderr to properly render Indian Rupee (₹) and regional symbols
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


@dataclass
class DevStudioTrend:
    title: str
    source: str
    url: str
    summary: str
    published: str
    age_hours: float = 0.0
    detected_problems: List[str] = field(default_factory=list)
    detected_solutions: List[str] = field(default_factory=list)
    detected_india_signals: List[str] = field(default_factory=list)
    client_persona: str = "Indian Startup Founder / CTO"
    hook_angle_hint: str = "Problem & Solution Case Study"
    trend_score: float = 0.0

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "source": self.source,
            "url": self.url,
            "summary": self.summary,
            "published": self.published,
            "age_hours": round(self.age_hours, 1),
            "client_persona": self.client_persona,
            "detected_problems": self.detected_problems,
            "detected_solutions": self.detected_solutions,
            "detected_india_signals": self.detected_india_signals,
            "hook_angle_hint": self.hook_angle_hint,
            "trend_score": round(self.trend_score, 1),
        }

    def format_dossier(self) -> str:
        """Packages the trend for the Hook & Marketing Engine."""
        lines = [
            f"TRENDING INDIAN TOPIC: {self.title}",
            f"SOURCE: {self.source} ({self.published})",
            f"TARGET CLIENT PERSONA: {self.client_persona}",
            f"DEV STUDIO HOOK ANGLE: {self.hook_angle_hint}",
        ]
        if self.detected_problems:
            lines.append(f"ACUTE PROBLEM / BOTTLENECK: {', '.join(self.detected_problems)}")
        if self.detected_solutions:
            lines.append(f"RELEVANT TECH CAPABILITIES: {', '.join(self.detected_solutions)}")
        if self.detected_india_signals:
            lines.append(f"INDIAN CONTEXT: {', '.join(self.detected_india_signals)}")
        if self.summary:
            lines.append(f"CONTEXT & DETAILS: {self.summary}")
        lines.append(f"REFERENCE: {self.url}")
        return "\n".join(lines)


class IndianDevTrendListener:
    def __init__(self, niche_key: str = DEFAULT_NICHE, max_age_days: int = 4):
        self.niche_key = niche_key
        self.max_age_days = max_age_days
        self.max_age_hours = max_age_days * 24
        self.profile = NICHE_PROFILES.get(niche_key, NICHE_PROFILES[DEFAULT_NICHE])
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36 IndianDevStudioBot/1.0"
            )
        }

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        clean = re.sub(r"<[^>]+>", " ", text)
        clean = html.unescape(clean)
        clean = re.sub(r"\s+via\s+@\w+(?:,\s*@\w+)*", "", clean, flags=re.IGNORECASE)
        return re.sub(r"\s+", " ", clean).strip()

    def _compute_age_hours(self, struct_time_val) -> float:
        if not struct_time_val:
            return 12.0
        try:
            entry_epoch = calendar.timegm(struct_time_val)
            now_epoch = time.time()
            return max((now_epoch - entry_epoch) / 3600.0, 0.1)
        except Exception:
            return 12.0

    def fetch_indian_rss_feeds(self, limit_per_feed: int = 10) -> List[DevStudioTrend]:
        items = []
        feeds = self.profile.get("rss_feeds", [])

        for feed_info in feeds:
            feed_name = feed_info.get("name", "Indian Tech RSS")
            feed_url = feed_info.get("url")

            try:
                parsed = feedparser.parse(feed_url, request_headers=self.headers)
                for entry in parsed.entries[:limit_per_feed]:
                    title = self._clean_text(entry.get("title", ""))
                    summary = self._clean_text(entry.get("summary", "") or entry.get("description", ""))
                    link = entry.get("link", "")

                    parsed_date = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
                    age_hours = self._compute_age_hours(parsed_date)

                    if age_hours > self.max_age_hours:
                        continue

                    if title:
                        items.append(
                            DevStudioTrend(
                                title=title,
                                source=feed_name,
                                url=link,
                                summary=summary[:300] + ("..." if len(summary) > 300 else ""),
                                published=f"{round(age_hours, 1)}h ago",
                                age_hours=age_hours,
                            )
                        )
            except Exception:
                continue
        return items

    def fetch_google_news_india(self, limit_per_query: int = 5) -> List[DevStudioTrend]:
        items = []
        queries = self.profile.get("google_news_queries", [])

        for q in queries:
            try:
                encoded_q = urllib.parse.quote(q)
                feed_url = f"https://news.google.com/rss/search?q={encoded_q}&hl=en-IN&gl=IN&ceid=IN:en"
                parsed = feedparser.parse(feed_url, request_headers=self.headers)

                for entry in parsed.entries[:limit_per_query]:
                    raw_title = self._clean_text(entry.get("title", ""))
                    link = entry.get("link", "")
                    raw_summary = self._clean_text(entry.get("summary", ""))

                    parsed_date = getattr(entry, "published_parsed", None)
                    age_hours = self._compute_age_hours(parsed_date)

                    if age_hours > self.max_age_hours:
                        continue

                    source_name = "India Tech Press"
                    clean_title = raw_title
                    if " - " in raw_title:
                        parts = raw_title.rsplit(" - ", 1)
                        clean_title = parts[0].strip()
                        source_name = parts[1].strip()

                    snippet = raw_summary if len(raw_summary) > 30 and "<a" not in raw_summary else f"Report on {clean_title}"

                    if clean_title:
                        items.append(
                            DevStudioTrend(
                                title=clean_title,
                                source=source_name,
                                url=link,
                                summary=snippet[:250],
                                published=f"{round(age_hours, 1)}h ago",
                                age_hours=age_hours,
                            )
                        )
            except Exception:
                continue
        return items

    def _score_and_enrich(self, item: DevStudioTrend):
        score = 25.0
        inspect_text = f"{item.title.lower()} {item.summary.lower()}"

        prob_kws = self.profile.get("problem_keywords", []) + [
            "declines", "decline", "cyberattack", "attack", "piracy", "blocking", "ban", "outage", "fraud", "churn"
        ]
        matched_problems = []
        for kw in prob_kws:
            if re.search(r"\b" + re.escape(kw) + r"\b", inspect_text):
                matched_problems.append(kw)
        item.detected_problems = list(set(matched_problems))

        if item.detected_problems:
            score += 25.0 + min(len(item.detected_problems) * 10.0, 20.0)

        sol_kws = self.profile.get("solution_keywords", []) + [
            "voice ai", "wearables", "builder", "builders", "tools", "cloud", "platform", "checkout", "app", "custom"
        ]
        matched_solutions = []
        for kw in sol_kws:
            if re.search(r"\b" + re.escape(kw) + r"\b", inspect_text):
                matched_solutions.append(kw)
        item.detected_solutions = list(set(matched_solutions))
        score += min(len(item.detected_solutions) * 8.0, 20.0)

        ind_kws = self.profile.get("india_context_keywords", []) + ["rbi", "meity", "sbi", "delaware", "india", "indian"]
        matched_india = []
        for kw in ind_kws:
            if re.search(r"\b" + re.escape(kw) + r"\b", inspect_text):
                matched_india.append(kw)
        if "₹" in inspect_text or "inr" in inspect_text or "rs." in inspect_text:
            matched_india.append("₹ (INR)")
        item.detected_india_signals = list(set(matched_india))

        if item.detected_india_signals:
            score += 15.0 + min(len(item.detected_india_signals) * 6.0, 20.0)
        else:
            # Heavily deprioritize syndicated foreign news from Indian feeds (e.g. Australia/US news)
            score -= 25.0

        # Recency bonus
        if item.age_hours <= 18:
            score += 15.0
        elif item.age_hours <= 36:
            score += 10.0

        # Persona & Angle routing
        if any(w in inspect_text for w in ["upi", "npci", "rbi", "payment", "razorpay", "decline", "declines"]):
            item.client_persona = "FinTech & E-Commerce Product Leaders"
            item.hook_angle_hint = "Payment Routing Failover & Slashing Checkout Drop-Offs"
        elif any(w in inspect_text for w in ["cyberattack", "breach", "security", "blocking", "piracy"]):
            item.client_persona = "Enterprise CTOs & FinTech Founders"
            item.hook_angle_hint = "Security Hardening, Compliance & API Vulnerability Audits"
        elif any(w in inspect_text for w in ["d2c", "shopify", "tier 2", "quick commerce", "cart", "brand", "commerce"]):
            item.client_persona = "Indian D2C & Retail Founders"
            item.hook_angle_hint = "Headless Storefronts vs Shopify: Slashing 4G Mobile Latency"
        elif any(w in inspect_text for w in ["sme", "erp", "crm", "automation", "legacy", "manufacturing"]):
            item.client_persona = "Indian SME Owners & Traditional Business Leaders"
            item.hook_angle_hint = "Replacing WhatsApp & Excel with Custom Internal Portals"
        elif any(w in inspect_text for w in ["ai", "prompt", "builder", "wearables", "agent"]):
            item.client_persona = "Startup Founders & Innovation Heads"
            item.hook_angle_hint = "Beyond AI Wrappers: Building Practical AI Agents That Take Action"
        elif any(w in inspect_text for w in ["delaware", "tech debt", "outage", "scale", "crash", "rewrite", "raise"]):
            item.client_persona = "Funded Indian Startup Founders (Post-Seed / Series A)"
            item.hook_angle_hint = "Why Cheap Freelance MVPs Force a ₹40L Code Rewrite at Scale"
        else:
            item.client_persona = "Indian Tech Executives"
            item.hook_angle_hint = "Engineering Strategy & Scalable Architecture"

        item.trend_score = min(score, 100.0)

    def _deduplicate_and_diversify(self, items: List[DevStudioTrend], top_n: int) -> List[DevStudioTrend]:
        """Eliminates duplicates and ensures topic diversity across angles and sources."""
        items.sort(key=lambda x: x.trend_score, reverse=True)
        unique_items = []
        seen_title_tokens = []
        angle_counts = {}

        for item in items:
            tokens = set(re.findall(r"\b\w{4,}\b", item.title.lower()))
            if not tokens:
                continue

            # Token overlap check
            is_dup = False
            for seen in seen_title_tokens:
                if len(tokens.intersection(seen)) / max(len(tokens), 1) >= 0.45:
                    is_dup = True
                    break
            if is_dup:
                continue

            # Diversity cap: Allow max 2 items per specific hook angle
            current_angle_count = angle_counts.get(item.hook_angle_hint, 0)
            if current_angle_count >= 2 and len(unique_items) < top_n:
                # If we already have 2 of this angle, deprioritize unless we run out of diverse items
                continue

            unique_items.append(item)
            seen_title_tokens.append(tokens)
            angle_counts[item.hook_angle_hint] = current_angle_count + 1

            if len(unique_items) == top_n:
                break

        # Fallback: if diversity cap filtered too many, fill remaining slots
        if len(unique_items) < top_n:
            for item in items:
                if item not in unique_items:
                    unique_items.append(item)
                    if len(unique_items) == top_n:
                        break

        return unique_items

    def discover_trends(self, top_n: int = 5) -> List[DevStudioTrend]:
        all_items: List[DevStudioTrend] = []
        all_items.extend(self.fetch_indian_rss_feeds())
        all_items.extend(self.fetch_google_news_india())

        for item in all_items:
            self._score_and_enrich(item)

        return self._deduplicate_and_diversify(all_items, top_n=top_n)


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Indian Dev Studio Trend & Problem Listener")
    parser.add_argument("--top", type=int, default=5, help="Number of trends to display")
    parser.add_argument("--days", type=int, default=4, help="Max age in days")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    listener = IndianDevTrendListener(max_age_days=args.days)
    print(f"\nScanning Indian Tech Radar for Dev Studio Opportunities (Last {args.days} days)...")
    results = listener.discover_trends(top_n=args.top)

    if args.json:
        print(json.dumps([r.to_dict() for r in results], indent=2))
    else:
        print(f"\n{'='*78}")
        print(f" TOP {len(results)} INDIAN BUSINESS PROBLEMS & TECH SOLUTION HOOKS")
        print(f"{'='*78}\n")
        for idx, item in enumerate(results, 1):
            print(f"[{idx}] {item.title}")
            print(f"    Source:          {item.source} ({item.published})")
            print(f"    Score:           {item.trend_score}/100")
            print(f"    Target Client:   {item.client_persona}")
            print(f"    Dev Hook Angle:  {item.hook_angle_hint}")
            if item.detected_problems:
                print(f"    Pain Points:     {', '.join(item.detected_problems)}")
            if item.detected_solutions:
                print(f"    Tech Solutions:  {', '.join(item.detected_solutions)}")
            if item.detected_india_signals:
                print(f"    India Context:   {', '.join(item.detected_india_signals)}")
            if item.summary:
                print(f"    Summary:         {item.summary[:130]}...")
            print(f"    Link:            {item.url}")
            print(f"{'-'*78}")
