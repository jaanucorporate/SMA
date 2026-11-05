"""
Instagram Engine Optimizer: Unified high-level interface bridging
instagram-agent-skill tools (hookscore, caption, humanize, beats) into
the autonomous marketing pipeline.
"""

import os
import sys
import json
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional

# Force UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from .hookscore import run as run_hookscore
from .caption import analyse as run_caption_lint, visible_window, TRUNCATE, LIMIT, HASHTAG_LIMIT
from .humanize import humanize as run_humanize, load_lexicon
from .beats import analyse as run_beats_analysis


class InstagramOptimizer:
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.lexicon = load_lexicon(str(self.base_dir / "slop.json"))
        with open(self.base_dir / "hooks.json", encoding="utf-8") as f:
            self.hooks_data = json.load(f)
            self.hook_formulas = {h["id"]: h for h in self.hooks_data.get("hooks", [])}
            self.classify_order = self.hooks_data.get("classify_order", list(self.hook_formulas.keys()))

    def classify_hook(self, hook_text: str) -> Optional[Dict[str, Any]]:
        """
        Classifies hook into one of the 26 proven Instagram hook formulas.
        Returns formula dict (name, template, on_screen, best_for) or None.
        """
        for fid in self.classify_order:
            formula = self.hook_formulas.get(fid)
            if not formula:
                continue
            pattern_str = formula.get("match")
            if pattern_str:
                try:
                    if re.search(pattern_str, hook_text, re.IGNORECASE):
                        return {
                            "id": formula["id"],
                            "name": formula["name"],
                            "template": formula["template"],
                            "on_screen": formula.get("on_screen", ""),
                            "best_for": formula.get("best_for", ""),
                            "trap": formula.get("trap", ""),
                        }
                except re.error:
                    continue
        return None

    def score_and_rank_hooks(self, hooks: List[str]) -> List[Dict[str, Any]]:
        """
        Runs the 5-factor scoring panel across a list of candidate hooks:
        - LENGTH (ideal 3-second delivery)
        - SPECIFICITY (concrete figures, numbers, data)
        - STAKES (identifies consequences or risks)
        - FRONTLOAD (payload in first 3 words)
        - ADDRESS (explicit target audience)
        Ranks from strongest to weakest.
        """
        ranked = []
        for h in hooks:
            h_clean = h.strip()
            if not h_clean:
                continue
            results, overall, verdict, flags = run_hookscore(h_clean)
            formula_info = self.classify_hook(h_clean)

            ranked.append({
                "hook": h_clean,
                "overall_score": round(overall, 1),
                "verdict": verdict,  # STRONG, OK, WEAK
                "dealbreakers": flags,
                "formula": formula_info["name"] if formula_info else "Custom Architectural Angle",
                "on_screen_suggestion": formula_info["on_screen"] if formula_info else "",
                "breakdown": {
                    k: {"score": v[0], "notes": v[1]} for k, v in results.items()
                },
            })

        ranked.sort(key=lambda x: x["overall_score"], reverse=True)
        return ranked

    def humanize(self, text: str) -> Tuple[str, Dict[str, Any]]:
        """
        Applies the 3-pass anti-AI filter to text:
        1. Invisible character stripping (Unicode watermarks, zero-width chars)
        2. Typographic normalization (replaces em dashes '—' with natural commas)
        3. Lexicon purge (removes 154 LLM buzzwords and filler phrases)
        Returns (clean_text, audit_report).
        """
        clean_text, report = run_humanize(text, self.lexicon)
        return clean_text, report

    def lint_caption(self, caption_text: str, keywords: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Lints an Instagram caption against the mobile layout:
        - Visible feed window (first 125 characters before '... more')
        - Hashtag cap (max 5 tags, flags generic/banned tags)
        - Single clear CTA check (keyword, save, share, DM)
        """
        return run_caption_lint(caption_text, cut=TRUNCATE, keywords=keywords)

    def generate_timed_reel_beats(self, script_text: str, target_seconds: int = 30) -> Dict[str, Any]:
        """
        Generates a timed beat-sheet for an Instagram Reel with timestamped delivery lines.
        """
        return run_beats_analysis(script_text, target=target_seconds)


# Singleton helper
_default_optimizer: Optional[InstagramOptimizer] = None

def get_instagram_optimizer() -> InstagramOptimizer:
    global _default_optimizer
    if _default_optimizer is None:
        _default_optimizer = InstagramOptimizer()
    return _default_optimizer
