"""Phase 3D: Advanced Analytics and Visualizations

Provides semantic search, mood visualizations, and trend analysis for Obsidian plugin.
Uses local Llama 8B for fast inference + optional Sonnet for export polish.
"""

import logging
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json

from .insights_generator import MoodTrendAnalyzer, ThemeAnalyzer, ChallengeDetector
from .vector_search import VectorSearchEngine

logger = logging.getLogger(__name__)


class SemanticSearch:
    """Semantic search for journal entries using FAISS embeddings"""

    def __init__(self, vault_path: Path):
        """
        Initialize semantic search engine

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.search_engine = VectorSearchEngine(vault_path)

    def search_by_query(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar entries using semantic search

        Args:
            query: Search query (natural language)
            top_k: Number of results to return

        Returns:
            List of entries with similarity scores
        """
        try:
            results = self.search_engine.search(query, top_k=top_k)
            return [
                {
                    'file': str(result['file']),
                    'similarity': result['similarity'],
                    'date': result.get('date'),
                    'snippet': result.get('snippet', '')[:200],
                }
                for result in results
            ]
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return []

    def search_by_mood(self, min_mood: int, max_mood: int, days: int = 30) -> List[Dict]:
        """
        Find entries within a mood range

        Args:
            min_mood: Minimum mood value (1-10)
            max_mood: Maximum mood value (1-10)
            days: Look back this many days

        Returns:
            List of matching entries
        """
        results = []
        cutoff_date = date.today() - timedelta(days=days)
        daily_folder = self.vault_path / "00-Daily Notes"

        if not daily_folder.exists():
            return results

        try:
            for note_file in daily_folder.glob("*.md"):
                try:
                    # Extract date from filename
                    note_date_str = note_file.stem
                    note_date = date.fromisoformat(note_date_str)

                    if note_date < cutoff_date:
                        continue

                    # Read mood from file
                    content = note_file.read_text(encoding='utf-8')
                    import re
                    mood_match = re.search(r'mood[:\s]+(\d+)\s*/\s*10', content, re.IGNORECASE)

                    if mood_match:
                        mood = int(mood_match.group(1))
                        if min_mood <= mood <= max_mood:
                            results.append({
                                'file': str(note_file),
                                'date': note_date.isoformat(),
                                'mood': mood,
                            })
                except Exception as e:
                    logger.debug(f"Error processing {note_file}: {e}")

            return sorted(results, key=lambda x: x['date'], reverse=True)
        except Exception as e:
            logger.error(f"Error searching by mood: {e}")
            return []


class MoodVisualization:
    """Generate mood visualizations and heatmaps"""

    def __init__(self, vault_path: Path):
        self.vault_path = Path(vault_path)
        self.analyzer = MoodTrendAnalyzer(vault_path)

    def get_mood_data(self, days: int = 30) -> Dict:
        """
        Collect mood data for visualization

        Args:
            days: Number of past days to include

        Returns:
            Dict with mood data points and statistics
        """
        mood_data = []
        cutoff_date = date.today() - timedelta(days=days)
        daily_folder = self.vault_path / "00-Daily Notes"

        if not daily_folder.exists():
            return {'data': [], 'average': 0, 'trend': 'stable'}

        try:
            import re
            for note_file in sorted(daily_folder.glob("*.md")):
                try:
                    note_date_str = note_file.stem
                    note_date = date.fromisoformat(note_date_str)

                    if note_date < cutoff_date:
                        continue

                    content = note_file.read_text(encoding='utf-8')
                    mood_match = re.search(r'mood[:\s]+(\d+)\s*/\s*10', content, re.IGNORECASE)

                    if mood_match:
                        mood = int(mood_match.group(1))
                        mood_data.append({
                            'date': note_date.isoformat(),
                            'mood': mood,
                        })
                except Exception as e:
                    logger.debug(f"Error processing mood for {note_file}: {e}")

            # Calculate statistics
            if mood_data:
                moods = [m['mood'] for m in mood_data]
                average = sum(moods) / len(moods)
                trend = self._calculate_trend(moods)
            else:
                average = 0
                trend = 'stable'

            return {
                'data': mood_data,
                'average': round(average, 1),
                'trend': trend,
                'count': len(mood_data),
            }
        except Exception as e:
            logger.error(f"Error collecting mood data: {e}")
            return {'data': [], 'average': 0, 'trend': 'stable'}

    def _calculate_trend(self, moods: List[int]) -> str:
        """Calculate mood trend from data"""
        if len(moods) < 3:
            return 'stable'

        early = sum(moods[:len(moods)//2]) / (len(moods)//2)
        late = sum(moods[len(moods)//2:]) / (len(moods) - len(moods)//2)

        if late > early + 0.5:
            return 'improving'
        elif late < early - 0.5:
            return 'declining'
        return 'stable'

    def generate_text_chart(self, days: int = 30) -> str:
        """
        Generate ASCII mood chart (for terminal display)

        Args:
            days: Number of past days

        Returns:
            ASCII art mood chart
        """
        data = self.get_mood_data(days)
        mood_points = data['data']

        if not mood_points:
            return "No mood data available"

        # Create simple ASCII chart
        chart_lines = [
            "Mood Trend (Last {} days)".format(len(mood_points)),
            "10 |" + " " * (len(mood_points) * 2),
        ]

        for mood_level in range(9, 0, -1):
            line = f" {mood_level} |"
            for point in mood_points:
                if point['mood'] >= mood_level:
                    line += "■ "
                else:
                    line += "  "
            chart_lines.append(line)

        chart_lines.append("  +" + "-" * (len(mood_points) * 2))
        chart_lines.append(f"Average: {data['average']}/10 | Trend: {data['trend'].capitalize()}")

        return "\n".join(chart_lines)


class AdvancedTrendAnalysis:
    """Advanced trend analysis combining multiple metrics"""

    def __init__(self, vault_path: Path):
        self.vault_path = Path(vault_path)
        self.mood_analyzer = MoodTrendAnalyzer(vault_path)
        self.theme_analyzer = ThemeAnalyzer(vault_path)
        self.challenge_detector = ChallengeDetector(vault_path)

    def analyze_correlations(self, days: int = 30) -> Dict:
        """
        Analyze correlations between mood, themes, and blockers

        Args:
            days: Number of past days to analyze

        Returns:
            Dict with correlation findings
        """
        try:
            mood_data = self.mood_analyzer.analyze_mood_trends(days=days)
            themes = self.theme_analyzer.analyze_theme_distribution(days=days)
            challenges = self.challenge_detector.detect_blockers(days=days)

            return {
                'period_days': days,
                'mood': {
                    'average': mood_data.average_mood,
                    'trend': mood_data.trend,
                },
                'top_themes': list(themes.theme_frequency.keys())[:5],
                'top_blockers': [c for c in challenges.blocker_trends][:5],
                'generated_at': datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error analyzing correlations: {e}")
            return {'error': str(e)}

    def get_weekly_summary(self, week_ending: Optional[date] = None) -> Dict:
        """
        Get comprehensive weekly summary

        Args:
            week_ending: End date of week (defaults to today)

        Returns:
            Dict with weekly metrics and insights
        """
        if week_ending is None:
            week_ending = date.today()

        week_start = week_ending - timedelta(days=6)

        try:
            mood = self.mood_analyzer.analyze_mood_trends(
                start_date=week_start,
                end_date=week_ending
            )
            themes = self.theme_analyzer.analyze_theme_distribution(
                start_date=week_start,
                end_date=week_ending
            )

            return {
                'week': f"{week_start.isoformat()} to {week_ending.isoformat()}",
                'mood_average': round(mood.average_mood, 1),
                'mood_trend': mood.trend,
                'themes': dict(list(themes.theme_frequency.items())[:5]),
                'mood_peak_day': mood.peak_day.isoformat() if mood.peak_day else None,
                'mood_low_day': mood.low_day.isoformat() if mood.low_day else None,
            }
        except Exception as e:
            logger.error(f"Error generating weekly summary: {e}")
            return {'error': str(e)}


class ExportFormatter:
    """Format analytics data for various export formats"""

    @staticmethod
    def format_json(data: Dict) -> str:
        """Format data as JSON"""
        return json.dumps(data, indent=2, default=str)

    @staticmethod
    def format_markdown(data: Dict, title: str = "Analytics Report") -> str:
        """Format data as Markdown"""
        md_lines = [f"# {title}\n"]

        if 'mood' in data:
            md_lines.append("## Mood")
            md_lines.append(f"- Average: {data['mood'].get('average', 'N/A')}/10")
            md_lines.append(f"- Trend: {data['mood'].get('trend', 'N/A')}\n")

        if 'themes' in data:
            md_lines.append("## Themes")
            for theme, count in data['themes'].items():
                md_lines.append(f"- {theme}: {count}")
            md_lines.append("")

        if 'blockers' in data:
            md_lines.append("## Blockers")
            for blocker in data['blockers']:
                md_lines.append(f"- {blocker}")
            md_lines.append("")

        md_lines.append(f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
        return "\n".join(md_lines)

    @staticmethod
    def format_html(data: Dict, title: str = "Analytics Report") -> str:
        """Format data as HTML (for export or dashboard)"""
        html_lines = [
            "<!DOCTYPE html>",
            "<html>",
            "<head>",
            f"<title>{title}</title>",
            "<style>",
            "body { font-family: sans-serif; margin: 20px; }",
            ".metric { display: inline-block; margin: 10px; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }",
            ".chart { margin: 20px 0; }",
            "</style>",
            "</head>",
            "<body>",
            f"<h1>{title}</h1>",
        ]

        if 'mood' in data:
            avg = data['mood'].get('average', 'N/A')
            trend = data['mood'].get('trend', 'N/A')
            html_lines.append(f'<div class="metric"><strong>Average Mood</strong><br/>{avg}/10<br/><small>Trend: {trend}</small></div>')

        if 'themes' in data:
            html_lines.append('<div class="chart"><h3>Themes</h3><ul>')
            for theme, count in data['themes'].items():
                html_lines.append(f"<li>{theme}: {count}</li>")
            html_lines.append("</ul></div>")

        html_lines.extend([
            f"<p><small>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</small></p>",
            "</body>",
            "</html>",
        ])

        return "\n".join(html_lines)
