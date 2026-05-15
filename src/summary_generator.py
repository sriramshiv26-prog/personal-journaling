"""Summary Generation — AI-powered daily/weekly/monthly summaries

Uses Gemma4 reasoning to synthesize journal entries with context from Phase 4.3
analytics (correlations, patterns, insights) for narrative summaries.
"""

import logging
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class JournalEntry:
    """Simple journal entry representation"""
    date: date
    text: str
    mood: Optional[int] = None
    blockers: Optional[List[str]] = None
    themes: Optional[List[str]] = None


class SummaryGenerator:
    """Generate daily/weekly/monthly summaries using Gemma4 reasoning"""

    def __init__(self, model_name: str = "gemma4:26b-a4b"):
        """
        Initialize summary generator with Gemma4

        Args:
            model_name: Ollama model name (default: gemma4:26b-a4b)
        """
        self.model_name = model_name
        self.available = self._check_gemma4()

    def _check_gemma4(self) -> bool:
        """Check if Gemma4 is available via Ollama"""
        try:
            import ollama
            ollama.show(self.model_name)
            logger.info(f"Gemma4 model available: {self.model_name}")
            return True
        except ImportError:
            logger.warning("ollama package not installed. Install: pip install ollama")
            return False
        except Exception as e:
            logger.warning(f"Gemma4 not available: {e}")
            return False

    def generate_daily_summary(
        self,
        entry: JournalEntry,
        analytics_context: Optional[Dict] = None,
    ) -> Dict:
        """
        Generate 2-3 line daily summary from journal entry

        Args:
            entry: JournalEntry for today
            analytics_context: Dict with mood, blockers, themes, consistency data

        Returns:
            Dict with summary, model, confidence
        """
        if not entry or not entry.text:
            return {
                'summary': 'No entry recorded for today.',
                'model': 'template',
                'confidence': 'low',
                'has_entry': False,
            }

        if not self.available:
            logger.warning("Gemma4 not available, using template summary")
            return self._generate_daily_template(entry, analytics_context)

        try:
            import ollama

            prompt = self._build_daily_prompt(entry, analytics_context)
            response = ollama.generate(model=self.model_name, prompt=prompt, stream=False)
            summary_text = response.get("response", "").strip()

            return {
                'summary': summary_text,
                'model': self.model_name,
                'confidence': 'high',
                'has_entry': True,
            }

        except Exception as e:
            logger.error(f"Gemma4 daily summary failed: {e}")
            return self._generate_daily_template(entry, analytics_context)

    def generate_weekly_summary(
        self,
        entries: List[JournalEntry],
        analytics: Dict,
        period_start: Optional[date] = None,
    ) -> Dict:
        """
        Generate narrative weekly summary from 7 entries

        Args:
            entries: List of JournalEntry objects (ideally 7)
            analytics: Phase 4.3 analytics dict (correlations, patterns, insights)
            period_start: Week start date (default: 7 days ago from today)

        Returns:
            Dict with summary, themes, recommendations, model
        """
        if not entries or len(entries) < 1:
            return {
                'summary': 'Insufficient entries for weekly summary.',
                'themes': [],
                'recommendations': [],
                'model': 'template',
                'has_data': False,
            }

        if not self.available:
            logger.warning("Gemma4 not available, using template summary")
            return self._generate_weekly_template(entries, analytics)

        try:
            import ollama

            prompt = self._build_weekly_prompt(entries, analytics, period_start)
            response = ollama.generate(model=self.model_name, prompt=prompt, stream=False)
            response_text = response.get("response", "").strip()

            parsed = self._parse_weekly_response(response_text)

            return {
                'summary': parsed['summary'],
                'themes': parsed['themes'],
                'recommendations': parsed['recommendations'],
                'model': self.model_name,
                'has_data': True,
                'raw_response': response_text,
            }

        except Exception as e:
            logger.error(f"Gemma4 weekly summary failed: {e}")
            return self._generate_weekly_template(entries, analytics)

    def generate_monthly_summary(
        self,
        entries: List[JournalEntry],
        analytics: Dict,
        month: Optional[date] = None,
    ) -> Dict:
        """
        Generate extended monthly summary from 28-31 entries

        Args:
            entries: List of JournalEntry objects (ideally 28-31)
            analytics: Phase 4.3 analytics dict with full month patterns
            month: Month to summarize (default: current month)

        Returns:
            Dict with summary, key_themes, mood_arc, growth_areas, model
        """
        if not entries or len(entries) < 7:
            return {
                'summary': 'Insufficient entries for monthly summary. Need at least 7 days.',
                'key_themes': [],
                'mood_arc': 'Unknown',
                'growth_areas': [],
                'model': 'template',
                'has_data': False,
            }

        if not self.available:
            logger.warning("Gemma4 not available, using template summary")
            return self._generate_monthly_template(entries, analytics)

        try:
            import ollama

            prompt = self._build_monthly_prompt(entries, analytics, month)
            response = ollama.generate(model=self.model_name, prompt=prompt, stream=False)
            response_text = response.get("response", "").strip()

            parsed = self._parse_monthly_response(response_text)

            return {
                'summary': parsed['summary'],
                'key_themes': parsed['key_themes'],
                'mood_arc': parsed['mood_arc'],
                'growth_areas': parsed['growth_areas'],
                'model': self.model_name,
                'has_data': True,
                'raw_response': response_text,
            }

        except Exception as e:
            logger.error(f"Gemma4 monthly summary failed: {e}")
            return self._generate_monthly_template(entries, analytics)

    # ────────────────────────────────────────────────────────────────────────────
    # Prompt Building Methods
    # ────────────────────────────────────────────────────────────────────────────

    def _build_daily_prompt(self, entry: JournalEntry, context: Optional[Dict]) -> str:
        """Build few-shot prompt for daily summary"""
        context = context or {}

        context_text = ""
        if context:
            weekly_avg = context.get('weekly_average_mood', 'N/A')
            top_blocker = context.get('top_blocker', 'N/A')
            mood_trend = context.get('mood_trend', 'unknown')
            context_text = f"""WEEKLY CONTEXT:
- Weekly mood average: {weekly_avg}/10
- Top blocker this week: {top_blocker}
- Trend: {mood_trend}
"""

        mood_str = f"{entry.mood}/10" if entry.mood else "Not rated"
        blockers_str = ", ".join(entry.blockers) if entry.blockers else "None"
        themes_str = ", ".join(entry.themes) if entry.themes else "General reflection"

        return f"""You are a thoughtful personal coach analyzing daily journal entries.

ENTRY TEXT:
{entry.text}

TODAY'S METRICS:
- Mood: {mood_str}
- Blockers: {blockers_str}
- Themes: {themes_str}

{context_text}

Generate a 2-3 line daily summary capturing:
1. Key emotion or outcome from the entry
2. Notable accomplishments or challenges
3. Brief insight connecting to weekly context

Format as a single paragraph, conversational tone, actionable if relevant.
Write ONLY the summary paragraph, no other text."""

    def _build_weekly_prompt(
        self,
        entries: List[JournalEntry],
        analytics: Dict,
        period_start: Optional[date],
    ) -> str:
        """Build few-shot prompt for weekly summary"""
        period_start = period_start or (date.today() - timedelta(days=6))
        period_end = period_start + timedelta(days=6)

        # Format entries
        entries_text = self._format_entries_for_prompt(entries)

        # Extract analytics context
        correlations = analytics.get('correlations', {})
        patterns = analytics.get('patterns', {})
        insights = analytics.get('insights', {})

        corr_text = self._format_analytics_for_weekly(correlations, patterns)
        insights_text = "\n".join(
            f"- {insight}"
            for insight in insights.get('insights', [])[:3]
        ) or "No specific insights generated"

        # Mood stats
        moods = [e.mood for e in entries if e.mood]
        mood_range = f"{min(moods)}-{max(moods)}" if moods else "N/A"
        mood_avg = sum(moods) / len(moods) if moods else 0

        return f"""You are a thoughtful personal coach synthesizing a week of journal entries.

PERIOD: {period_start.strftime('%A, %b %d')} to {period_end.strftime('%A, %b %d')}

ENTRIES SUMMARY:
{entries_text}

WEEKLY ANALYTICS:
- Mood range: {mood_range} (average: {mood_avg:.1f}/10)
- Days journaled: {len(entries)}/7
{corr_text}

PHASE 4.3 INSIGHTS:
{insights_text}

Generate a 1-paragraph narrative weekly summary with:
1. Overall mood trajectory and key themes
2. Major wins and blockers
3. 2-3 specific recommendations for next week
4. Connection to longer-term patterns

Format response as:

SUMMARY: [narrative paragraph]
THEMES: [comma-separated list]
RECOMMENDATIONS: [bullet points starting with - ]

Write ONLY the formatted response, no other text."""

    def _build_monthly_prompt(
        self,
        entries: List[JournalEntry],
        analytics: Dict,
        month: Optional[date],
    ) -> str:
        """Build few-shot prompt for monthly summary"""
        month = month or date.today().replace(day=1)
        month_str = month.strftime('%B %Y')

        # Format entries
        entries_text = self._format_entries_for_prompt(entries[:3])  # First 3 entries sample
        total_entries = len(entries)

        # Extract analytics
        correlations = analytics.get('correlations', {})
        patterns = analytics.get('patterns', {})
        insights = analytics.get('insights', {})

        corr_text = self._format_analytics_for_monthly(correlations, patterns)
        insights_text = "\n".join(
            f"- {insight}"
            for insight in insights.get('insights', [])[:5]
        ) or "No insights available"

        # Mood stats
        moods = [e.mood for e in entries if e.mood]
        mood_min = min(moods) if moods else "N/A"
        mood_max = max(moods) if moods else "N/A"
        mood_avg = sum(moods) / len(moods) if moods else 0
        improvement = ((moods[-1] - moods[0]) / moods[0] * 100) if moods and moods[0] > 0 else 0

        return f"""You are a thoughtful personal coach synthesizing a full month of journal entries.

MONTH: {month_str}

ENTRIES SAMPLE (showing first 3 of {total_entries}):
{entries_text}

MONTHLY ANALYTICS:
- Mood stats: min={mood_min}, max={mood_max}, avg={mood_avg:.1f}/10
- Total improvement: {improvement:.0f}%
- Days journaled: {total_entries} days
{corr_text}

KEY INSIGHTS FROM PHASE 4.3:
{insights_text}

Generate an extended monthly summary with:
1. Big-picture assessment: mood trajectory and major themes
2. Three clear phases (if applicable) or overall narrative arc
3. Key breakthroughs or challenges overcome
4. Growth areas and opportunities for next month

Format response as:

SUMMARY: [2-3 paragraph narrative]
KEY_THEMES: [comma-separated list]
MOOD_ARC: [brief description of emotional journey]
GROWTH_AREAS: [bullet points starting with - ]

Write ONLY the formatted response, no other text."""

    # ────────────────────────────────────────────────────────────────────────────
    # Response Parsing Methods
    # ────────────────────────────────────────────────────────────────────────────

    def _parse_weekly_response(self, text: str) -> Dict:
        """Parse weekly summary response from Gemma4"""
        result = {
            'summary': '',
            'themes': [],
            'recommendations': [],
        }

        lines = text.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith('SUMMARY:'):
                current_section = 'summary'
                result['summary'] = line.replace('SUMMARY:', '').strip()
            elif line.startswith('THEMES:'):
                current_section = 'themes'
                themes_str = line.replace('THEMES:', '').strip()
                result['themes'] = [t.strip() for t in themes_str.split(',') if t.strip()]
            elif line.startswith('RECOMMENDATIONS:'):
                current_section = 'recommendations'
            elif current_section == 'summary':
                result['summary'] += ' ' + line
            elif current_section == 'recommendations' and (line.startswith('-') or line.startswith('*')):
                rec = line.lstrip('-* ').strip()
                if rec:
                    result['recommendations'].append(rec)

        # Fallback parsing if structured format not found
        if not result['summary']:
            result['summary'] = text[:300]  # First 300 chars

        return result

    def _parse_monthly_response(self, text: str) -> Dict:
        """Parse monthly summary response from Gemma4"""
        result = {
            'summary': '',
            'key_themes': [],
            'mood_arc': '',
            'growth_areas': [],
        }

        lines = text.split('\n')
        current_section = None

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue

            if line_stripped.startswith('SUMMARY:'):
                current_section = 'summary'
                result['summary'] = line_stripped.replace('SUMMARY:', '').strip()
            elif line_stripped.startswith('KEY_THEMES:'):
                current_section = 'key_themes'
                themes_str = line_stripped.replace('KEY_THEMES:', '').strip()
                result['key_themes'] = [t.strip() for t in themes_str.split(',') if t.strip()]
            elif line_stripped.startswith('MOOD_ARC:'):
                current_section = 'mood_arc'
                result['mood_arc'] = line_stripped.replace('MOOD_ARC:', '').strip()
            elif line_stripped.startswith('GROWTH_AREAS:'):
                current_section = 'growth_areas'
            elif current_section == 'summary':
                result['summary'] += ' ' + line_stripped
            elif current_section == 'growth_areas' and (line_stripped.startswith('-') or line_stripped.startswith('*')):
                area = line_stripped.lstrip('-* ').strip()
                if area:
                    result['growth_areas'].append(area)

        # Fallback parsing
        if not result['summary']:
            result['summary'] = text[:400]

        return result

    # ────────────────────────────────────────────────────────────────────────────
    # Template Fallback Methods
    # ────────────────────────────────────────────────────────────────────────────

    def _generate_daily_template(self, entry: JournalEntry, context: Optional[Dict]) -> Dict:
        """Generate template daily summary when Gemma4 unavailable"""
        context = context or {}
        mood = entry.mood or 5
        blockers = entry.blockers or []
        themes = entry.themes or []

        # Build template summary
        parts = []

        if mood > 7:
            parts.append("Positive day with good energy.")
        elif mood < 4:
            parts.append("Challenging day with lower mood.")
        else:
            parts.append("Balanced day with mixed feelings.")

        if blockers:
            parts.append(f"Faced challenges with {blockers[0]}.")
        else:
            parts.append("No major blockers noted.")

        if themes:
            parts.append(f"Focus areas: {', '.join(themes)}.")

        summary = " ".join(parts)

        return {
            'summary': summary,
            'model': 'template',
            'confidence': 'medium',
            'has_entry': True,
        }

    def _generate_weekly_template(self, entries: List[JournalEntry], analytics: Dict) -> Dict:
        """Generate template weekly summary when Gemma4 unavailable"""
        moods = [e.mood for e in entries if e.mood]
        mood_avg = sum(moods) / len(moods) if moods else 5

        # Collect all blockers and themes
        all_blockers = []
        all_themes = []
        for entry in entries:
            if entry.blockers:
                all_blockers.extend(entry.blockers)
            if entry.themes:
                all_themes.extend(entry.themes)

        # Count frequency
        blocker_counts = {}
        for b in all_blockers:
            blocker_counts[b] = blocker_counts.get(b, 0) + 1
        top_blockers = sorted(blocker_counts.items(), key=lambda x: x[1], reverse=True)[:3]

        summary = f"Week averaged {mood_avg:.1f}/10 mood with {len(entries)} journal entries. "
        if top_blockers:
            summary += f"Main blockers: {', '.join([b[0] for b in top_blockers])}. "
        summary += "Maintain consistency with daily journaling and address key blockers."

        return {
            'summary': summary,
            'themes': list(set(all_themes))[:5],
            'recommendations': [
                "Continue daily journaling practice",
                "Address top blockers with specific actions",
                "Build on positive momentum",
            ],
            'model': 'template',
            'has_data': True,
        }

    def _generate_monthly_template(self, entries: List[JournalEntry], analytics: Dict) -> Dict:
        """Generate template monthly summary when Gemma4 unavailable"""
        moods = [e.mood for e in entries if e.mood]
        mood_avg = sum(moods) / len(moods) if moods else 5
        mood_trend = "improving" if len(moods) > 1 and moods[-1] > moods[0] else "stable"

        all_themes = []
        for entry in entries:
            if entry.themes:
                all_themes.extend(entry.themes)
        unique_themes = list(set(all_themes))[:5]

        summary = (
            f"Month showed {mood_trend} mood trend with average {mood_avg:.1f}/10 across "
            f"{len(entries)} journaling days. Key themes: {', '.join(unique_themes) or 'general reflection'}. "
            "Continued consistency and reflection practice. Next month: build on identified patterns "
            "and address recurring challenges."
        )

        return {
            'summary': summary,
            'key_themes': unique_themes,
            'mood_arc': f"{moods[0]:.0f} → {moods[-1]:.0f}" if moods else "Unknown",
            'growth_areas': [
                "Emotional resilience",
                "Blocker mitigation",
                "Consistency maintenance",
            ],
            'model': 'template',
            'has_data': True,
        }

    # ────────────────────────────────────────────────────────────────────────────
    # Utility Methods
    # ────────────────────────────────────────────────────────────────────────────

    def _format_entries_for_prompt(self, entries: List[JournalEntry]) -> str:
        """Format entries for inclusion in prompt"""
        lines = []
        for entry in entries[:7]:  # Max 7 entries
            date_str = entry.date.strftime('%A, %b %d')
            text_sample = entry.text[:150] + "..." if len(entry.text) > 150 else entry.text
            lines.append(f"- {date_str}: {text_sample}")
        return "\n".join(lines)

    def _format_analytics_for_weekly(self, correlations: Dict, patterns: Dict) -> str:
        """Format analytics data for weekly prompt"""
        lines = []

        # Correlations
        if correlations.get('has_sufficient_data'):
            corr = correlations.get('correlations', {})
            if 'mood_vs_blockers' in corr:
                lines.append(f"- Mood-blocker correlation: {corr['mood_vs_blockers'].get('correlation', 0):.2f}")
            if 'mood_vs_consistency' in corr:
                lines.append(f"- Mood-consistency correlation: {corr['mood_vs_consistency'].get('correlation', 0):.2f}")

        # Patterns
        if patterns.get('has_sufficient_data'):
            pattern_data = patterns.get('patterns', {})
            if 'weekly_cycle' in pattern_data:
                best = pattern_data['weekly_cycle'].get('best_day', 'N/A')
                worst = pattern_data['weekly_cycle'].get('worst_day', 'N/A')
                lines.append(f"- Weekly pattern: Best {best}, Worst {worst}")
            if 'trend' in pattern_data:
                direction = pattern_data['trend'].get('direction', 'stable')
                lines.append(f"- Overall trend: {direction}")

        return "\n".join(lines) if lines else "- No specific patterns detected"

    def _format_analytics_for_monthly(self, correlations: Dict, patterns: Dict) -> str:
        """Format analytics data for monthly prompt"""
        lines = []

        # Correlations
        if correlations.get('has_sufficient_data'):
            corr = correlations.get('correlations', {})
            for name, data in corr.items():
                r = data.get('correlation', 0)
                lines.append(f"- {name}: r={r:.2f}")

        # Patterns
        if patterns.get('has_sufficient_data'):
            pattern_data = patterns.get('patterns', {})
            if 'weekly_cycle' in pattern_data:
                lines.append("- Weekly cycles detected in mood patterns")
            if 'monthly_cycle' in pattern_data:
                lines.append("- Monthly cycles detected in mood patterns")
            if 'trend' in pattern_data:
                direction = pattern_data['trend'].get('direction', 'stable')
                r_sq = pattern_data['trend'].get('r_squared', 0)
                lines.append(f"- Linear trend: {direction} (R²={r_sq:.2f})")

        return "\n".join(lines) if lines else "- Limited pattern data"
