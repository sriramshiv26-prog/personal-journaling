"""Reflection Templates for Personal Journaling

Provides templates and content generation for daily/weekly reviews.
"""

from datetime import datetime, date, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ReflectionPrompt:
    """Single reflection prompt"""
    theme: str
    question: str
    guidance: str  # Brief guidance on answering


class DailyReflectionTemplate:
    """Generate daily reflection prompts and summaries"""

    def __init__(self, user_themes: List[str] = None):
        self.user_themes = user_themes or ["Career", "Health", "Relationships"]
        self.default_prompts = {
            "Career": "What's one thing you accomplished today that moved you closer to your goals?",
            "Health": "How did you take care of yourself today?",
            "Relationships": "Who did you connect with today, and how?",
            "Learning": "What did you learn today?",
            "Community": "How did you contribute to others today?",
        }

    def generate_prompts(self) -> List[ReflectionPrompt]:
        """Generate daily reflection prompts"""
        prompts = []

        for theme in self.user_themes:
            if theme in self.default_prompts:
                prompts.append(
                    ReflectionPrompt(
                        theme=theme,
                        question=self.default_prompts[theme],
                        guidance="2-3 sentences is enough"
                    )
                )

        return prompts

    def generate_daily_reflection_template(
        self,
        date_obj: date,
        mood: int = None,
        meetings_today: List[str] = None,
        voice_journals_today: List[str] = None,
    ) -> str:
        """Generate markdown template for daily reflection"""

        meetings_today = meetings_today or []
        voice_journals_today = voice_journals_today or []

        prompts = self.generate_prompts()
        prompts_text = "\n".join(
            f"**{p.theme}:** {p.question}" for p in prompts
        )

        meetings_text = "\n".join(f"- [[{m}]]" for m in meetings_today) if meetings_today else "[No meetings today]"
        journals_text = "\n".join(f"- [[{j}]]" for j in voice_journals_today) if voice_journals_today else "[No journals today]"

        template = f"""# Daily Reflection — {date_obj.strftime('%Y-%m-%d')}

## Mood Check-In
Current mood: {mood}/10 (optional)

## Guided Prompts
{prompts_text}

## Your Reflection
[Write 2-3 sentences per prompt above]

## Today's Activity
### Meetings
{meetings_text}

### Voice Journals
{journals_text}

## Completed Today
[Auto-populated from action items marked done]

## Tomorrow's Focus
[Auto-populated from upcoming action items]

## Quick Wins
[2-3 things that went well today]

## Notes
[Add any other reflections or observations]
"""

        return template


class WeeklyReviewTemplate:
    """Generate weekly review template and aggregation"""

    def __init__(self):
        self.review_structure = {
            "overview": "What was this week like overall?",
            "what_went_well": "What went well this week?",
            "what_needs_improvement": "What could have been better?",
            "blockers": "What blocked progress?",
            "next_week": "What are next week's priorities?",
            "learnings": "What did you learn?",
            "mood_trend": "How did your mood trend?"
        }

    def generate_weekly_template(
        self,
        week_num: int,
        year: int,
        mood_average: float = None,
        entries_count: int = 0,
        completed_actions: int = 0,
        decisions_made: int = 0,
    ) -> str:
        """Generate markdown template for weekly review"""

        template = f"""# Weekly Review — Week {week_num}, {year}

## Overview
Entries this week: {entries_count}
Mood average: {mood_average}/10 (if tracked)
Actions completed: {completed_actions}
Decisions made: {decisions_made}

## What Went Well This Week?
[AI can pre-fill positive sentiment entries from journals]

### Your Reflection
[Write 2-3 sentences about highlights]

## What Could Be Better?
[AI can pre-fill from challenges mentioned in journals]

### Your Reflection
[Write 2-3 sentences about improvements]

## Blockers & Resolutions
| Blocker | Status | Resolution |
|---------|--------|-----------|
| | Open | |
| | Resolved | |

## Next Week Priorities
1. [Auto-populated from action items due next week]
2. [Auto-populated from ongoing goals]
3. [Your custom priority]

## Patterns & Insights
[AI-generated insights will appear here]
- Productivity patterns
- Mood drivers
- Theme distribution

## Theme Distribution
[Chart will appear here]
- Career: X%
- Health: X%
- Relationships: X%

## Connected Entries
- Meetings: [X entries]
- Voice journals: [X entries]
- Impact on goals: [X%]

## Mood Trend
Mon: X/10 → Tue: X/10 → Wed: X/10 → Thu: X/10 → Fri: X/10 → Sat: X/10 → Sun: X/10
Trend: [Stable/Increasing/Decreasing]

## Learnings
[What did you learn this week?]

## Notes
[Additional reflections]
"""

        return template


class MonthlyOKRTemplate:
    """Generate monthly OKR review template"""

    def __init__(self):
        pass

    def generate_monthly_okr_template(
        self,
        month: int,
        year: int,
        active_goals: List[str] = None,
        decisions_made: int = 0,
        mood_average: float = None,
    ) -> str:
        """Generate markdown template for monthly OKR review"""

        active_goals = active_goals or []
        goals_table = "\n".join(
            f"| {goal} | 100% | X% | In Progress | [Link to goal] |"
            for goal in active_goals
        )

        template = f"""# Monthly OKR Review — {year}-{month:02d}

## Goals Progress
| Goal | Target | Actual | Status | Notes |
|------|--------|--------|--------|-------|
{goals_table}

## Summary Metrics
- Average mood: {mood_average}/10
- Decisions made: {decisions_made}
- Action items completed: X
- Entries this month: X

## What Worked Well This Month?
[Reflect on successes and wins]

## What Needs Adjustment?
[Reflect on challenges and learnings]

## Decisions Made & Outcomes
[Log major decisions and their results]

## Theme Breakdown
- Career: X%
- Health: X%
- Relationships: X%

## Learnings
[What did you learn about yourself, your goals, your process?]

## Next Month Focus
[Based on this month, what should you prioritize next month?]

## Goal Progress Trajectory
[Is momentum building, stable, or declining?]

## Support & Resources
[What support or resources did you use? What else might help?]

## Notes
[Additional reflections and observations]
"""

        return template


class YearlyRetrospectiveTemplate:
    """Generate yearly retrospective template"""

    def __init__(self):
        pass

    def generate_yearly_template(
        self,
        year: int,
        goals_achieved: int = 0,
        goals_total: int = 0,
        mood_average: float = None,
        decisions_made: int = 0,
    ) -> str:
        """Generate markdown template for yearly retrospective"""

        success_rate = (goals_achieved / goals_total * 100) if goals_total > 0 else 0

        template = f"""# Yearly Retrospective — {year}

## Annual Summary
- Goals achieved: {goals_achieved}/{goals_total} ({success_rate:.0f}%)
- Average mood: {mood_average}/10
- Major decisions: {decisions_made}
- Total entries: X

## Annual Theme
[What word captures this year? Success, Growth, Challenge, Transformation, etc.]

## What Went Well This Year?
[Your top wins and highlights]

## Key Learnings
[What did you learn about yourself?]
1.
2.
3.

## Major Decisions & Outcomes
[Review significant decisions and their results]

## Theme Breakdown (Full Year)
- Career: X%
- Health: X%
- Relationships: X%
- Learning: X%

## Quarter-by-Quarter Progression
- Q1: [Summary]
- Q2: [Summary]
- Q3: [Summary]
- Q4: [Summary]

## Patterns Discovered
[What patterns emerged throughout the year?]

## Challenges Overcome
[What was difficult and how did you handle it?]

## Growth Areas
[Where did you grow the most?]

## Relationships
[How did your key relationships evolve?]

## Health & Wellness
[How was your physical and mental health?]

## Recommendations for Next Year
[Based on this year, what should you prioritize?]

## Gratitude & Appreciation
[Who/what are you grateful for?]

## Looking Forward
[What's your vision for next year?]

## Goals for {year + 1}
[Start planning next year's goals]

## Notes
[Final thoughts on the year]
"""

        return template


class PromptGenerator:
    """Generate customized prompts based on user themes"""

    def __init__(self, user_themes: List[str] = None):
        self.user_themes = user_themes or ["Career", "Health", "Relationships"]
        self.prompt_library = {
            "Career": [
                "What's one thing you accomplished today that moved you closer to your goals?",
                "How did you contribute to your team or projects?",
                "What skill did you practice or learn today?",
                "Did you make progress on your current projects?",
                "How did you lead or support others?",
            ],
            "Health": [
                "How did you take care of yourself today?",
                "Did you exercise, eat well, sleep well?",
                "How was your energy level today?",
                "Did you do anything that made you feel physically better?",
                "What's one health goal you're working toward?",
            ],
            "Relationships": [
                "Who did you connect with today, and how?",
                "Did you have meaningful conversations?",
                "How did you support someone else?",
                "What relationships are important to you right now?",
                "Did you express appreciation to someone?",
            ],
            "Learning": [
                "What did you learn today?",
                "How did you challenge yourself intellectually?",
                "What sparked your curiosity?",
                "Did you read, listen, or watch something interesting?",
                "How did you apply new knowledge?",
            ],
            "Community": [
                "How did you contribute to others today?",
                "Did you help someone in need?",
                "What community are you part of?",
                "How did you make a difference?",
                "Did you volunteer or contribute time?",
            ],
        }

    def get_prompt(self, theme: str, include_guidance: bool = True) -> str:
        """Get a prompt for a specific theme"""
        if theme not in self.prompt_library:
            return f"Reflect on your {theme.lower()} today."

        import random
        prompt = random.choice(self.prompt_library[theme])

        if include_guidance:
            return f"{prompt}\n(2-3 sentences is enough)"

        return prompt

    def generate_daily_prompts(self) -> List[ReflectionPrompt]:
        """Generate today's prompts based on user themes"""
        prompts = []

        for theme in self.user_themes:
            prompt_text = self.get_prompt(theme, include_guidance=False)
            prompts.append(
                ReflectionPrompt(
                    theme=theme,
                    question=prompt_text,
                    guidance="2-3 sentences"
                )
            )

        return prompts
