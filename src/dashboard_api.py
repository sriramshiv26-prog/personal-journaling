"""Dashboard API — REST endpoints for web visualization

Aggregates PersonalJournalingSystem data into chart-ready JSON:
- Burnout risk score and trend
- Mood forecast and history
- Blocker frequency analysis
- Journaling consistency metrics
- Advanced analytics: correlations, patterns, insights
"""

import logging
import io
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
from flask import Flask, jsonify, request
from flask_cors import CORS

from .analytics_advanced import (
    CorrelationAnalyzer,
    PatternDetector,
    InsightGenerator
)
from .summary_generator import SummaryGenerator, JournalEntry
from .report_generator import ReportGenerator

logger = logging.getLogger(__name__)


class DashboardAPI:
    """REST API for dashboard data aggregation"""

    def __init__(self, journaling_system):
        """
        Initialize dashboard API with PersonalJournalingSystem instance

        Args:
            journaling_system: PersonalJournalingSystem instance
        """
        self.system = journaling_system
        self.app = Flask(__name__)
        CORS(self.app)
        self.report_generator = ReportGenerator(dashboard_api=self, summary_generator=getattr(journaling_system, 'summary_generator', None))
        self._register_routes()

    def _register_routes(self):
        """Register Flask routes"""

        @self.app.route('/api/dashboard/summary', methods=['GET'])
        def get_dashboard_summary():
            """Get dashboard summary: burnout, mood, blockers, consistency"""
            try:
                summary = {
                    'timestamp': datetime.now().isoformat(),
                    'burnout': self._get_burnout_data(),
                    'mood': self._get_mood_data(),
                    'blockers': self._get_blocker_data(),
                    'consistency': self._get_consistency_data(),
                    'anomalies': self._get_anomaly_data(),
                }
                return jsonify(summary), 200
            except Exception as e:
                logger.error(f"Error fetching dashboard summary: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/burnout', methods=['GET'])
        def get_burnout():
            """Get burnout risk assessment and trend"""
            try:
                data = self._get_burnout_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching burnout data: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/mood', methods=['GET'])
        def get_mood():
            """Get mood history and forecast"""
            try:
                data = self._get_mood_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching mood data: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/blockers', methods=['GET'])
        def get_blockers():
            """Get blocker frequency and trends"""
            try:
                data = self._get_blocker_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching blocker data: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/consistency', methods=['GET'])
        def get_consistency():
            """Get journaling consistency metrics"""
            try:
                data = self._get_consistency_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching consistency data: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/anomalies', methods=['GET'])
        def get_anomalies():
            """Get detected anomalies"""
            try:
                data = self._get_anomaly_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching anomaly data: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/advanced', methods=['GET'])
        def get_advanced():
            """Get advanced analytics: correlations, patterns, insights"""
            try:
                data = self._get_advanced_analytics_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching advanced analytics: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/dashboard/summaries', methods=['GET'])
        def get_summaries():
            """Get daily/weekly/monthly summaries with Phase 4.3 analytics context"""
            try:
                data = self._get_summaries_data()
                return jsonify(data), 200
            except Exception as e:
                logger.error(f"Error fetching summaries: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/reports/generate', methods=['POST'])
        def generate_report():
            """Generate monthly or quarterly report in requested formats

            Request body (JSON):
            {
                "month": "2026-05-01" (ISO format, required),
                "quarter": "Q2" (Q1/Q2/Q3/Q4, optional for quarterly reports),
                "formats": ["pdf", "html", "docx", "json"] (optional, defaults to ["pdf", "html"])
            }

            Returns: PDF/DOCX bytes or JSON/HTML string depending on format
            """
            try:
                data = request.get_json()
                if not data:
                    return jsonify({'error': 'Request body must be JSON'}), 400

                # Validate required parameters
                month_str = data.get('month')
                quarter_str = data.get('quarter')
                formats = data.get('formats', ['pdf', 'html'])

                # Determine if quarterly or monthly report
                if quarter_str:
                    # Quarterly report
                    if quarter_str not in ['Q1', 'Q2', 'Q3', 'Q4']:
                        return jsonify({'error': f'Invalid quarter: {quarter_str}'}), 400

                    year_str = data.get('year', datetime.now().year)
                    try:
                        year = int(year_str)
                    except (ValueError, TypeError):
                        return jsonify({'error': f'Invalid year: {year_str}'}), 400

                    # Generate single format for quarterly (simplification)
                    format_single = formats[0] if formats else 'pdf'
                    result = self.report_generator.generate_quarterly_report(
                        quarter=quarter_str,
                        year=year,
                        format=format_single
                    )

                    if result is None:
                        return jsonify({'error': 'Failed to generate quarterly report'}), 500

                    # For quarterly, return first result
                    if isinstance(result, bytes):
                        from flask import send_file
                        return send_file(
                            io.BytesIO(result),
                            mimetype='application/pdf',
                            as_attachment=True,
                            download_name=f'report-{quarter_str}-{year}.pdf'
                        )
                    else:
                        return result, 200

                else:
                    # Monthly report
                    if not month_str:
                        return jsonify({'error': 'month parameter required for monthly reports'}), 400

                    try:
                        from datetime import datetime as dt
                        month = dt.fromisoformat(month_str)
                    except (ValueError, TypeError):
                        return jsonify({'error': f'Invalid month format: {month_str} (use YYYY-MM-01)'}), 400

                    # Validate formats
                    valid_formats = {'pdf', 'html', 'docx', 'json'}
                    if not all(fmt in valid_formats for fmt in formats):
                        invalid = [fmt for fmt in formats if fmt not in valid_formats]
                        return jsonify({'error': f'Invalid formats: {invalid}'}), 400

                    # Generate monthly report
                    results = self.report_generator.generate_monthly_report(
                        month=month,
                        formats=formats
                    )

                    if not results or all(v is None for v in results.values()):
                        return jsonify({'error': 'Failed to generate monthly report'}), 500

                    # Return requested format (default PDF)
                    if 'pdf' in results and results['pdf']:
                        from flask import send_file
                        return send_file(
                            io.BytesIO(results['pdf']),
                            mimetype='application/pdf',
                            as_attachment=True,
                            download_name=f'report-{month.strftime("%Y-%m")}.pdf'
                        )
                    elif 'html' in results and results['html']:
                        return results['html'], 200
                    elif 'docx' in results and results['docx']:
                        from flask import send_file
                        return send_file(
                            io.BytesIO(results['docx']),
                            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                            as_attachment=True,
                            download_name=f'report-{month.strftime("%Y-%m")}.docx'
                        )
                    elif 'json' in results and results['json']:
                        return results['json'], 200
                    else:
                        return jsonify({'error': 'No valid report format generated'}), 500

            except Exception as e:
                logger.error(f"Error generating report: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/reports/latest', methods=['GET'])
        def get_latest_report():
            """Get metadata of the most recently generated report

            Returns:
            {
                "timestamp": "2026-05-15T10:30:00",
                "month": "2026-05-01",
                "formats_available": ["pdf", "html", "docx"],
                "file_size_bytes": 45230,
                "summary": "May 2026 monthly report"
            }
            """
            try:
                # Return latest report metadata
                # This is a placeholder; in production, would query a report storage/database
                return jsonify({
                    'timestamp': datetime.now().isoformat(),
                    'status': 'no_reports_generated_yet',
                    'message': 'Generate a report via POST /api/reports/generate'
                }), 200
            except Exception as e:
                logger.error(f"Error fetching latest report: {e}")
                return jsonify({'error': str(e)}), 500

        @self.app.route('/api/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200

    def _get_burnout_data(self) -> Dict:
        """Get burnout risk assessment"""
        assessment = self.system.assess_burnout_risk()

        return {
            'risk_score': assessment.get('burnout_risk_score', 0),
            'risk_level': assessment.get('risk_level', 'unknown'),
            'contributing_factors': assessment.get('contributing_factors', []),
            'factor_scores': assessment.get('factor_scores', {}),
            'recommendations': assessment.get('recommendations', []),
            'threshold_alert': assessment.get('burnout_risk_score', 0) > 60,
            'threshold_recovery': assessment.get('burnout_risk_score', 0) > 75,
        }

    def _get_mood_data(self) -> Dict:
        """Get mood history and forecast"""
        try:
            # Get historical mood data (last 30 days)
            mood_history = self.system._extract_mood_history(days=30)

            # Get forecast
            forecast = self.system.forecast_mood(days=7)

            # Format history as chart-ready data
            history_chart = []
            if mood_history:
                for i, mood_value in enumerate(mood_history):
                    date_obj = date.today() - timedelta(days=len(mood_history) - 1 - i)
                    history_chart.append({
                        'date': date_obj.isoformat(),
                        'mood': mood_value,
                    })

            # Format forecast
            forecast_chart = []
            if forecast.get('has_sufficient_data'):
                forecast_list = forecast.get('forecast_7day', [])
                for i, mood_value in enumerate(forecast_list):
                    date_obj = date.today() + timedelta(days=i + 1)
                    forecast_chart.append({
                        'date': date_obj.isoformat(),
                        'mood': mood_value,
                        'confidence': forecast.get('confidence_r2', 0),
                    })

            return {
                'history': history_chart,
                'forecast': forecast_chart,
                'trend': forecast.get('trend_direction', 'stable'),
                'average_mood': sum(mood_history) / len(mood_history) if mood_history else 0,
                'current_mood': mood_history[-1] if mood_history else None,
                'min_mood': min(mood_history) if mood_history else None,
                'max_mood': max(mood_history) if mood_history else None,
            }
        except Exception as e:
            logger.warning(f"Error getting mood data: {e}")
            return {
                'history': [],
                'forecast': [],
                'trend': 'unknown',
                'average_mood': 0,
                'current_mood': None,
                'error': str(e),
            }

    def _get_blocker_data(self) -> Dict:
        """Get blocker frequency and trends"""
        try:
            blocker_history = self.system._extract_blocker_history(days=30)

            # Aggregate blocker frequency
            blocker_counts = {}
            for blockers_list in blocker_history:
                for blocker in blockers_list:
                    blocker_counts[blocker] = blocker_counts.get(blocker, 0) + 1

            # Sort by frequency
            top_blockers = sorted(
                blocker_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]  # Top 5

            return {
                'top_blockers': [
                    {'name': blocker, 'frequency': count}
                    for blocker, count in top_blockers
                ],
                'total_unique_blockers': len(blocker_counts),
                'average_blockers_per_day': len(blocker_history) and sum(len(b) for b in blocker_history) / len(blocker_history) or 0,
            }
        except Exception as e:
            logger.warning(f"Error getting blocker data: {e}")
            return {
                'top_blockers': [],
                'total_unique_blockers': 0,
                'average_blockers_per_day': 0,
                'error': str(e),
            }

    def _get_consistency_data(self) -> Dict:
        """Get journaling consistency metrics"""
        try:
            consistency = self.system._extract_consistency(days=30)

            # Get entry count by day (for streak calculation)
            entries = self.system.vault.get_entries(period_days=30)
            entry_dates = set(entry.created_at.date() for entry in entries if entry.created_at)

            # Calculate streak
            current_streak = 0
            today = date.today()
            for i in range(30):
                check_date = today - timedelta(days=i)
                if check_date in entry_dates:
                    current_streak += 1
                else:
                    break

            return {
                'consistency_percentage': consistency,
                'entries_this_month': len(entries),
                'days_journaled': len(entry_dates),
                'current_streak': current_streak,
                'threshold_alert': consistency < 50,  # Alert if < 50%
            }
        except Exception as e:
            logger.warning(f"Error getting consistency data: {e}")
            return {
                'consistency_percentage': 0,
                'entries_this_month': 0,
                'days_journaled': 0,
                'current_streak': 0,
                'error': str(e),
            }

    def _get_anomaly_data(self) -> Dict:
        """Get detected anomalies"""
        try:
            result = self.system.detect_anomalies(days=30)

            anomalies = result.get('anomalies', [])

            # Group by type
            by_type = {}
            for anomaly in anomalies:
                atype = anomaly.get('type', 'unknown')
                if atype not in by_type:
                    by_type[atype] = []
                by_type[atype].append(anomaly)

            return {
                'total_anomalies': len(anomalies),
                'by_type': by_type,
                'severity_distribution': result.get('severity_distribution', {}),
                'anomalies': anomalies[:10],  # Return top 10
            }
        except Exception as e:
            logger.warning(f"Error getting anomaly data: {e}")
            return {
                'total_anomalies': 0,
                'by_type': {},
                'severity_distribution': {},
                'anomalies': [],
                'error': str(e),
            }

    def _get_advanced_analytics_data(self) -> Dict:
        """Get advanced analytics: correlations, patterns, and insights"""
        try:
            # Initialize analyzers
            corr_analyzer = CorrelationAnalyzer()
            pattern_detector = PatternDetector()
            insight_gen = InsightGenerator()

            # Extract historical data (30 days for analytics)
            mood_history = self.system._extract_mood_history(days=30)
            blocker_history = self.system._extract_blocker_history(days=30)
            consistency_history = self.system._extract_consistency(days=30)
            entries = self.system.vault.get_entries(period_days=30)

            # Generate dates for analysis
            dates = [date.today() - timedelta(days=i) for i in range(len(mood_history)-1, -1, -1)]

            # Check if we have sufficient data
            if not mood_history or len(mood_history) < 14:
                return {
                    'timestamp': datetime.now().isoformat(),
                    'has_sufficient_data': False,
                    'message': 'Insufficient data for advanced analytics (minimum 14 days required)',
                    'correlations': None,
                    'patterns': None,
                    'insights': None,
                }

            # Calculate blocker counts for correlation analysis
            blocker_counts = [len(b) for b in blocker_history]

            # Run correlation analysis
            correlations = corr_analyzer.analyze_correlations(
                mood_history, blocker_counts, consistency_history, dates
            )

            # Run pattern detection
            patterns = pattern_detector.detect_patterns(mood_history, blocker_history, dates)

            # Prepare data for insight generation
            mood_stats = {
                'current_mood': mood_history[-1] if mood_history else 0,
                'average_mood': sum(mood_history) / len(mood_history) if mood_history else 0,
                'min_mood': min(mood_history) if mood_history else 0,
                'max_mood': max(mood_history) if mood_history else 0,
            }

            blocker_stats = {
                'average_blockers_per_day': sum(blocker_counts) / len(blocker_counts) if blocker_counts else 0,
                'total_unique_blockers': len(set(b for blockers in blocker_history for b in blockers)),
            }

            # Extract trend info for insights
            trend_data = patterns.get('patterns', {}).get('trend', {})

            # Generate insights
            insights = insight_gen.generate_insights(
                correlations, patterns, trend_data, mood_stats, blocker_stats
            )

            return {
                'timestamp': datetime.now().isoformat(),
                'has_sufficient_data': True,
                'data_points': len(mood_history),
                'correlations': correlations,
                'patterns': patterns,
                'insights': insights,
            }

        except Exception as e:
            logger.warning(f"Error getting advanced analytics: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'has_sufficient_data': False,
                'error': str(e),
                'correlations': None,
                'patterns': None,
                'insights': None,
            }

    def _get_summaries_data(self) -> Dict:
        """Get daily/weekly/monthly summaries with Phase 4.3 analytics context"""
        try:
            summary_gen = SummaryGenerator()
            today = date.today()

            # Get advanced analytics context (Phase 4.3)
            advanced_analytics = self._get_advanced_analytics_data()

            result = {
                'timestamp': datetime.now().isoformat(),
                'daily': {},
                'weekly': {},
                'monthly': {},
            }

            # ──────────────────────────────────────────────────────────────
            # Daily Summary
            # ──────────────────────────────────────────────────────────────
            try:
                today_entries = self.system.vault.get_entries(
                    period_days=1,
                    start_date=today
                )

                if today_entries:
                    entry = today_entries[-1]  # Most recent entry for today
                    today_mood = self._extract_entry_mood(entry)
                    today_blockers = self._extract_entry_blockers(entry)
                    today_themes = self._extract_entry_themes(entry)

                    # Build context from Phase 4.3
                    analytics_context = {
                        'weekly_average_mood': self._get_weekly_mood_average(),
                        'top_blocker': self._get_top_blocker(),
                        'mood_trend': advanced_analytics.get('insights', {}).get('model', 'template'),
                    }

                    # Convert entry to JournalEntry
                    journal_entry = JournalEntry(
                        date=today,
                        text=entry.content or '',
                        mood=today_mood,
                        blockers=today_blockers,
                        themes=today_themes,
                    )

                    result['daily'] = summary_gen.generate_daily_summary(
                        journal_entry,
                        analytics_context
                    )
                else:
                    result['daily'] = {
                        'summary': 'No entry recorded for today.',
                        'model': 'template',
                        'confidence': 'low',
                        'has_entry': False,
                    }

            except Exception as e:
                logger.warning(f"Error generating daily summary: {e}")
                result['daily'] = {
                    'summary': 'Unable to generate daily summary.',
                    'model': 'template',
                    'has_entry': False,
                    'error': str(e),
                }

            # ──────────────────────────────────────────────────────────────
            # Weekly Summary
            # ──────────────────────────────────────────────────────────────
            try:
                week_start = today - timedelta(days=today.weekday())  # Monday
                week_entries = self.system.vault.get_entries(period_days=7)

                if week_entries and len(week_entries) >= 1:
                    # Convert entries to JournalEntry objects
                    journal_entries = []
                    for entry in week_entries[-7:]:  # Last 7 entries
                        journal_entries.append(JournalEntry(
                            date=entry.created_at.date() if entry.created_at else today,
                            text=entry.content or '',
                            mood=self._extract_entry_mood(entry),
                            blockers=self._extract_entry_blockers(entry),
                            themes=self._extract_entry_themes(entry),
                        ))

                    result['weekly'] = summary_gen.generate_weekly_summary(
                        journal_entries,
                        advanced_analytics,
                        week_start
                    )
                else:
                    result['weekly'] = {
                        'summary': 'Insufficient entries for weekly summary.',
                        'themes': [],
                        'recommendations': [],
                        'model': 'template',
                        'has_data': False,
                    }

            except Exception as e:
                logger.warning(f"Error generating weekly summary: {e}")
                result['weekly'] = {
                    'summary': 'Unable to generate weekly summary.',
                    'themes': [],
                    'recommendations': [],
                    'model': 'template',
                    'has_data': False,
                    'error': str(e),
                }

            # ──────────────────────────────────────────────────────────────
            # Monthly Summary
            # ──────────────────────────────────────────────────────────────
            try:
                month_start = today.replace(day=1)
                month_entries = self.system.vault.get_entries(period_days=31)

                if month_entries and len(month_entries) >= 7:
                    # Convert entries to JournalEntry objects
                    journal_entries = []
                    for entry in month_entries[-31:]:  # Last 31 entries
                        journal_entries.append(JournalEntry(
                            date=entry.created_at.date() if entry.created_at else today,
                            text=entry.content or '',
                            mood=self._extract_entry_mood(entry),
                            blockers=self._extract_entry_blockers(entry),
                            themes=self._extract_entry_themes(entry),
                        ))

                    result['monthly'] = summary_gen.generate_monthly_summary(
                        journal_entries,
                        advanced_analytics,
                        month_start
                    )
                else:
                    result['monthly'] = {
                        'summary': 'Insufficient entries for monthly summary. Need at least 7 days.',
                        'key_themes': [],
                        'mood_arc': 'Unknown',
                        'growth_areas': [],
                        'model': 'template',
                        'has_data': False,
                    }

            except Exception as e:
                logger.warning(f"Error generating monthly summary: {e}")
                result['monthly'] = {
                    'summary': 'Unable to generate monthly summary.',
                    'key_themes': [],
                    'mood_arc': 'Unknown',
                    'growth_areas': [],
                    'model': 'template',
                    'has_data': False,
                    'error': str(e),
                }

            return result

        except Exception as e:
            logger.error(f"Error in _get_summaries_data: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'daily': {},
                'weekly': {},
                'monthly': {},
            }

    def _extract_entry_mood(self, entry) -> Optional[int]:
        """Extract mood from journal entry"""
        if hasattr(entry, 'mood') and entry.mood:
            return entry.mood
        # Parse from content if available
        if hasattr(entry, 'content') and entry.content:
            # Simple extraction: look for "mood: X" or "Mood: X"
            import re
            match = re.search(r'[Mm]ood[:\s]+(\d+)', entry.content)
            if match:
                return int(match.group(1))
        return None

    def _extract_entry_blockers(self, entry) -> List[str]:
        """Extract blockers from journal entry"""
        if hasattr(entry, 'blockers') and entry.blockers:
            return entry.blockers
        return []

    def _extract_entry_themes(self, entry) -> List[str]:
        """Extract themes from journal entry"""
        if hasattr(entry, 'themes') and entry.themes:
            return entry.themes
        return []

    def _get_weekly_mood_average(self) -> float:
        """Get average mood for the week"""
        try:
            mood_history = self.system._extract_mood_history(days=7)
            return sum(mood_history) / len(mood_history) if mood_history else 0.0
        except Exception:
            return 0.0

    def _get_top_blocker(self) -> str:
        """Get most common blocker this week"""
        try:
            blocker_history = self.system._extract_blocker_history(days=7)
            blocker_counts = {}
            for blockers_list in blocker_history:
                for blocker in blockers_list:
                    blocker_counts[blocker] = blocker_counts.get(blocker, 0) + 1

            if blocker_counts:
                top = max(blocker_counts.items(), key=lambda x: x[1])
                return top[0]
        except Exception:
            pass

        return "Unknown"

    def run(self, host: str = '127.0.0.1', port: int = 5000, debug: bool = False):
        """
        Run the Flask API server

        Args:
            host: Host to bind to (default localhost)
            port: Port to run on (default 5000)
            debug: Enable debug mode (default False)
        """
        logger.info(f"Starting dashboard API on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)
