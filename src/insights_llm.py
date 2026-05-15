"""LLM-Powered Insight Generation

Uses local Llama 8B to generate human-readable insights from analyzed data.
All processing is local (no API calls, no cloud dependency).
"""

import logging
import json
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class InsightGenerator:
    """Generate weekly insights using Llama 8B"""

    def __init__(self, model_name: str = "llama2"):
        """
        Initialize insight generator with local Llama

        Args:
            model_name: Ollama model name (llama2, neural-chat, etc.)
        """
        self.model_name = model_name
        self.available = self._check_ollama()

    def _check_ollama(self) -> bool:
        """Check if Ollama is running"""
        try:
            import ollama
            return True
        except ImportError:
            logger.warning("ollama package not installed. Install: pip install ollama")
            return False

    def generate_weekly_insights(
        self,
        mood_data: Dict,
        theme_data: Dict,
        blocker_data: Dict,
        productivity_data: Dict,
        week_entries: List[Dict],
    ) -> str:
        """
        Generate weekly insight narrative using Llama

        Args:
            mood_data: MoodTrend result
            theme_data: ThemeAnalysis result
            blocker_data: ChallengeAnalysis result
            productivity_data: ProductivityMetrics result
            week_entries: Raw entries for context

        Returns:
            Markdown-formatted weekly insight
        """
        if not self.available:
            logger.warning("Ollama not available, returning template")
            return self._generate_template_insight(mood_data, theme_data, blocker_data)

        try:
            import ollama

            prompt = self._build_insight_prompt(
                mood_data, theme_data, blocker_data, productivity_data, week_entries
            )

            response = ollama.generate(model=self.model_name, prompt=prompt, stream=False)
            insight_text = response.get("response", "")

            return insight_text
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            return self._generate_template_insight(mood_data, theme_data, blocker_data)

    def _build_insight_prompt(
        self,
        mood_data: Dict,
        theme_data: Dict,
        blocker_data: Dict,
        productivity_data: Dict,
        week_entries: List[Dict],
    ) -> str:
        """Build few-shot prompt for insight generation"""
        return f"""You are a thoughtful journaling assistant. Analyze this week's data and provide insights.

MOOD DATA:
- Average mood: {mood_data.get('average_mood', 0)}/10
- Trend: {mood_data.get('trend', 'unknown')}
- Peak: {mood_data.get('peak_mood', 0)}/10 on {', '.join(mood_data.get('peak_days', [])[:2])}
- Low: {mood_data.get('low_mood', 0)}/10 on {', '.join(mood_data.get('low_days', [])[:2])}

THEMES:
- Dominant: {', '.join(theme_data.get('dominant_themes', []))}
- Total themes: {theme_data.get('total_unique_themes', 0)}

BLOCKERS:
- High impact: {', '.join([b[0] for b in blocker_data.get('high_impact_blockers', [])[:3]])}
- Recurring: {', '.join(blocker_data.get('recurring_blockers', [])[:2])}
- Resolved: {len(blocker_data.get('recently_resolved', []))} challenges

PRODUCTIVITY:
- Entries: {productivity_data.get('total_entries', 0)} ({productivity_data.get('journaling_frequency', 0)}/week)
- Average depth: {productivity_data.get('average_depth', 0)} words
- Consistency: {productivity_data.get('consistency', 0)}%

Based on above, provide:
1. What went well this week (2-3 sentences)
2. Key challenges to address (2-3 sentences)
3. Recommendations for next week (2-3 bullets)

Format as markdown. Be concise, actionable, and encouraging."""

    def _generate_template_insight(
        self, mood_data: Dict, theme_data: Dict, blocker_data: Dict
    ) -> str:
        """Generate insight without LLM (template mode)"""
        avg_mood = mood_data.get("average_mood", 0)
        trend = mood_data.get("trend", "unknown")
        themes = ", ".join(theme_data.get("dominant_themes", []))
        blockers = ", ".join([b[0] for b in blocker_data.get("high_impact_blockers", [])[:2]])

        return f"""## Weekly Insight

**What Went Well**
- Your mood averaged {avg_mood}/10 this week ({trend})
- Focused on key areas: {themes}

**Key Challenges**
- Main blockers: {blockers}

**Next Steps**
- Continue tracking mood patterns
- Address recurring challenges
- Build on momentum"""


class GoalAnalyzer:
    """Analyze goal progress using LLM"""

    def __init__(self, model_name: str = "llama2"):
        """
        Initialize goal analyzer

        Args:
            model_name: Ollama model name
        """
        self.model_name = model_name
        self.available = self._check_ollama()

    def _check_ollama(self) -> bool:
        """Check if Ollama is running"""
        try:
            import ollama
            return True
        except ImportError:
            return False

    def analyze_goal_progress(
        self,
        goals_file: Path,
        vault_entries: List[Dict],
    ) -> str:
        """
        Analyze goal progress from vault and goals file

        Args:
            goals_file: Path to Goals.md file
            vault_entries: All journal entries

        Returns:
            Goal progress narrative
        """
        try:
            goals_content = goals_file.read_text() if goals_file.exists() else ""
        except Exception as e:
            logger.error(f"Could not read goals file: {e}")
            goals_content = ""

        active_goals = self._extract_goals(goals_content)
        goal_mentions = self._find_goal_mentions(active_goals, vault_entries)
        completed = self._identify_completed(vault_entries, goals_content)

        if not self.available:
            return self._generate_goal_template(active_goals, goal_mentions, completed)

        try:
            import ollama

            prompt = f"""Analyze goal progress based on:

ACTIVE GOALS:
{chr(10).join([f"- {g}" for g in active_goals[:10]])}

GOAL MENTIONS IN ENTRIES:
{chr(10).join([f"- {g}: {c} mentions" for g, c in list(goal_mentions.items())[:5]])}

COMPLETED:
{chr(10).join([f"- {g}" for g in completed[:5]])}

Provide:
1. Overall progress assessment
2. Goals on track vs at risk
3. Recommendations for next period"""

            response = ollama.generate(model=self.model_name, prompt=prompt, stream=False)
            return response.get("response", "")
        except Exception as e:
            logger.error(f"Goal analysis failed: {e}")
            return self._generate_goal_template(active_goals, goal_mentions, completed)

    def _extract_goals(self, goals_content: str) -> List[str]:
        """Extract goal list from Goals.md"""
        goals = []
        for line in goals_content.split("\n"):
            if line.startswith("- [ ]") or line.startswith("- [x]"):
                goal = line.replace("- [ ]", "").replace("- [x]", "").strip()
                if goal:
                    goals.append(goal)
        return goals

    def _find_goal_mentions(self, goals: List[str], entries: List[Dict]) -> Dict[str, int]:
        """Find how often goals are mentioned in entries"""
        mentions = {}
        for goal in goals:
            count = 0
            goal_keywords = goal.lower().split()[:3]
            for entry in entries:
                text = entry.get("text", "").lower()
                if any(kw in text for kw in goal_keywords):
                    count += 1
            if count > 0:
                mentions[goal] = count
        return mentions

    def _identify_completed(self, entries: List[Dict], goals_content: str) -> List[str]:
        """Identify completed goals"""
        completed = []
        for line in goals_content.split("\n"):
            if line.startswith("- [x]"):
                goal = line.replace("- [x]", "").strip()
                if goal:
                    completed.append(goal)
        return completed

    def _generate_goal_template(
        self, goals: List[str], mentions: Dict, completed: List[str]
    ) -> str:
        """Generate goal template without LLM"""
        active = len(goals) - len(completed)
        return f"""## Goal Progress

**Active Goals:** {active}
**Completed:** {len(completed)}

**Goals in Focus:**
{chr(10).join([f"- {g}: {mentions.get(g, 0)} mentions" for g in list(mentions.keys())[:3]])}

**Completed This Period:**
{chr(10).join([f"- ✓ {g}" for g in completed[:3]])}

**Next Steps:**
- Continue momentum on active goals
- Plan next quarter objectives
- Review and adjust as needed"""
