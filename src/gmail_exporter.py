"""Gmail Integration for Alert Delivery

Export burnout alerts and anomalies to Gmail via Google API:
- Burnout alert email: Risk assessment with contributing factors
- Anomaly alert email: Detected anomalies grouped by type
- Weekly digest email: Optional summary of weekly metrics
"""

import logging
from typing import Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)


class GmailExporter:
    """Export insights to Gmail emails"""

    COLOR_MAP = {
        'critical': '#C00000',
        'high': '#FF6600',
        'medium': '#FFC000',
        'low': '#008000',
        'unknown': '#999999',
    }

    def __init__(self):
        """Initialize Gmail exporter"""
        pass

    def export_burnout_alert_email(self, burnout_assessment: Dict) -> str:
        """
        Generate HTML email for burnout risk alert

        Args:
            burnout_assessment: Dict with burnout_risk_score, risk_level, contributing_factors, factor_scores

        Returns:
            HTML email body string
        """
        try:
            burnout_score = burnout_assessment.get('burnout_risk_score', 0)
            risk_level = burnout_assessment.get('risk_level', 'unknown')
            contributing_factors = burnout_assessment.get('contributing_factors', [])
            factor_scores = burnout_assessment.get('factor_scores', {})

            color = self.COLOR_MAP.get(risk_level, self.COLOR_MAP['unknown'])
            risk_text = risk_level.upper()

            html = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; color: #333; line-height: 1.6; }}
                    .container {{ max-width: 600px; margin: 0 auto; }}
                    .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                    .header h2 {{ margin: 0 0 10px 0; }}
                    .header p {{ margin: 0; font-size: 12px; color: #666; }}
                    .alert-box {{
                        background-color: {color};
                        color: white;
                        padding: 20px;
                        border-radius: 8px;
                        margin: 20px 0;
                        border-left: 5px solid {color};
                    }}
                    .alert-title {{ font-size: 16px; font-weight: bold; margin-bottom: 10px; }}
                    .alert-score {{ font-size: 28px; font-weight: bold; }}
                    .section {{ margin: 20px 0; }}
                    .section-title {{ font-size: 14px; font-weight: bold; color: #333; margin: 15px 0 10px 0; border-bottom: 2px solid #f0f0f0; padding-bottom: 5px; }}
                    .factor {{ margin: 8px 0; padding: 8px; background: #f9f9f9; border-left: 3px solid {color}; }}
                    .factor-score {{ font-size: 12px; color: #666; margin-top: 3px; }}
                    .recommendation {{ background: #e8f4f8; padding: 12px; border-radius: 5px; margin: 15px 0; border-left: 4px solid #0078d4; }}
                    .recommendation-title {{ font-weight: bold; color: #0078d4; margin-bottom: 5px; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>Burnout Risk Alert</h2>
                        <p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>

                    <div class="alert-box">
                        <div class="alert-title">Risk Level: {risk_text}</div>
                        <div class="alert-score">{burnout_score:.0f}/100</div>
                    </div>

                    <div class="section">
                        <div class="section-title">Contributing Factors</div>
            """

            for factor in contributing_factors[:5]:
                html += f'<div class="factor">{factor}</div>\n'

            if factor_scores:
                html += '<div class="section">\n'
                html += '<div class="section-title">Factor Breakdown</div>\n'
                for key, value in list(factor_scores.items())[:4]:
                    label = key.replace('_', ' ').title()
                    html += f'<div class="factor"><strong>{label}:</strong> {value:.1f} <div class="factor-score">Impact score</div></div>\n'
                html += '</div>\n'

            html += """
                    </div>

                    <div class="recommendation">
                        <div class="recommendation-title">Recommended Actions</div>
                        <ul>
            """

            if burnout_score > 75:
                html += '<li>Schedule recovery time immediately - consider taking a day off</li>\n'
                html += '<li>Reduce workload or delegate tasks where possible</li>\n'
            elif burnout_score > 60:
                html += '<li>Plan some recovery time this week</li>\n'
                html += '<li>Identify one blocker to remove</li>\n'

            html += """
                            <li>Review your journal for patterns and themes</li>
                            <li>Connect with someone you trust about how you're feeling</li>
                        </ul>
                    </div>

                    <div class="footer">
                        <p>This is an automated alert from your Personal Journaling System. Burnout alerts are generated when risk assessment indicates elevated burnout risk.</p>
                        <p>To disable these alerts, update your configuration settings.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return html

        except Exception as e:
            logger.error(f"Failed to generate burnout alert email: {e}")
            return f"<html><body><p>Burnout Risk: {burnout_assessment.get('risk_level', 'unknown').upper()}</p><p>Score: {burnout_assessment.get('burnout_risk_score', 0):.0f}/100</p></body></html>"

    def export_anomaly_alert_email(self, anomalies: List[Dict]) -> str:
        """
        Generate HTML email for detected anomalies

        Args:
            anomalies: List of anomaly dicts with type, severity, date, context

        Returns:
            HTML email body string
        """
        try:
            if not anomalies:
                return """
                <html>
                <head>
                    <style>
                        body { font-family: Arial, sans-serif; color: #333; }
                        .container { max-width: 600px; margin: 0 auto; }
                        .header { background: #f0f0f0; padding: 20px; border-radius: 5px; }
                    </style>
                </head>
                <body>
                    <div class="container">
                        <div class="header">
                            <h2>Anomaly Detection Report</h2>
                            <p>No anomalies detected. Your patterns are normal.</p>
                        </div>
                    </div>
                </body>
                </html>
                """

            type_labels = {
                'mood_drop': 'Mood Drop',
                'blocker_spike': 'Blocker Spike',
                'theme_shift': 'Theme Shift'
            }

            grouped = {}
            for anomaly in anomalies:
                anomaly_type = anomaly.get('type', 'unknown')
                if anomaly_type not in grouped:
                    grouped[anomaly_type] = []
                grouped[anomaly_type].append(anomaly)

            html = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; color: #333; line-height: 1.6; }}
                    .container {{ max-width: 600px; margin: 0 auto; }}
                    .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                    .header h2 {{ margin: 0 0 10px 0; }}
                    .header p {{ margin: 0; font-size: 12px; color: #666; }}
                    .anomaly-group {{ margin: 20px 0; }}
                    .anomaly-type {{ font-size: 14px; font-weight: bold; color: #333; margin: 15px 0 10px 0; border-bottom: 2px solid #FFD700; padding-bottom: 5px; }}
                    .anomaly-item {{ margin: 8px 0; padding: 10px; background: #fffacd; border-left: 4px solid #FFD700; }}
                    .anomaly-severity {{ display: inline-block; padding: 2px 6px; border-radius: 3px; font-size: 11px; font-weight: bold; margin-right: 8px; }}
                    .severity-high {{ background: #FF6600; color: white; }}
                    .severity-medium {{ background: #FFC000; color: #333; }}
                    .severity-low {{ background: #90EE90; color: #333; }}
                    .anomaly-date {{ font-size: 12px; color: #666; margin-top: 3px; }}
                    .summary {{ background: #f9f9f9; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>Anomaly Detection Alert</h2>
                        <p>Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                    </div>

                    <div class="summary">
                        <strong>Total anomalies detected:</strong> {len(anomalies)}
                    </div>
            """

            for anomaly_type, items in grouped.items():
                type_label = type_labels.get(anomaly_type, anomaly_type.replace('_', ' ').title())
                html += f'<div class="anomaly-group">\n'
                html += f'<div class="anomaly-type">{type_label}</div>\n'

                for item in items:
                    severity = item.get('severity', 'medium').lower()
                    severity_class = f"severity-{severity}"
                    date_str = item.get('date', 'Unknown date')

                    html += f'<div class="anomaly-item">\n'
                    html += f'<div><span class="anomaly-severity {severity_class}">{severity.upper()}</span> {type_label}</div>\n'
                    html += f'<div class="anomaly-date">Date: {date_str}</div>\n'

                    if item.get('context'):
                        html += f'<div style="margin-top: 5px; font-size: 13px;">{item.get("context")}</div>\n'

                    html += '</div>\n'

                html += '</div>\n'

            html += """
                    <div class="footer">
                        <p>Anomalies are detected when your journaling patterns deviate significantly from your baseline. Review the details above to understand what triggered these alerts.</p>
                        <p>This is an automated alert from your Personal Journaling System.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return html

        except Exception as e:
            logger.error(f"Failed to generate anomaly alert email: {e}")
            return f"<html><body><p>Anomalies detected: {len(anomalies)} items</p></body></html>"

    def export_weekly_digest_email(self, weekly_data: Dict) -> str:
        """
        Generate HTML email for weekly digest summary

        Args:
            weekly_data: Dict with mood, themes, blockers, productivity data

        Returns:
            HTML email body string
        """
        try:
            mood_data = weekly_data.get('mood', {})
            themes_data = weekly_data.get('themes', {})
            blockers_data = weekly_data.get('blockers', {})
            productivity_data = weekly_data.get('productivity', {})

            average_mood = mood_data.get('average_mood', 0)
            mood_trend = mood_data.get('trend', 'unknown')

            trend_color = '#008000' if mood_trend == 'improving' else ('#FF6600' if mood_trend == 'declining' else '#999999')

            html = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; color: #333; line-height: 1.6; }}
                    .container {{ max-width: 600px; margin: 0 auto; }}
                    .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                    .header h2 {{ margin: 0 0 10px 0; }}
                    .header p {{ margin: 0; font-size: 12px; color: #666; }}
                    .metric-box {{
                        background: #f9f9f9;
                        border-left: 4px solid {trend_color};
                        padding: 12px;
                        margin: 10px 0;
                        border-radius: 3px;
                    }}
                    .metric-label {{ font-weight: bold; color: #333; }}
                    .metric-value {{ font-size: 18px; color: {trend_color}; margin: 5px 0; }}
                    .section {{ margin: 20px 0; }}
                    .section-title {{ font-size: 14px; font-weight: bold; color: #333; margin: 15px 0 10px 0; border-bottom: 2px solid #f0f0f0; padding-bottom: 5px; }}
                    .item {{ margin: 8px 0; padding: 8px; background: #f9f9f9; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>Weekly Journaling Summary</h2>
                        <p>Generated: {datetime.now().strftime('%B %d, %Y')}</p>
                    </div>

                    <div class="section">
                        <div class="section-title">Mood Summary</div>
                        <div class="metric-box">
                            <div class="metric-label">Average Mood</div>
                            <div class="metric-value">{average_mood:.1f}/10</div>
                            <div style="font-size: 12px; color: #666;">Trend: {mood_trend.capitalize()}</div>
                        </div>
                    </div>
            """

            if themes_data.get('dominant_themes'):
                themes_text = ', '.join(themes_data['dominant_themes'][:3])
                html += f"""
                    <div class="section">
                        <div class="section-title">Focus Areas</div>
                        <div class="item">{themes_text}</div>
                    </div>
                """

            blocker_count = blockers_data.get('total', 0)
            if blocker_count > 0:
                html += f"""
                    <div class="section">
                        <div class="section-title">Active Blockers</div>
                        <div class="item">{blocker_count} items blocking progress</div>
                    </div>
                """

            consistency = productivity_data.get('consistency', 0)
            html += f"""
                    <div class="section">
                        <div class="section-title">Journaling Consistency</div>
                        <div class="metric-box">
                            <div class="metric-label">This Week</div>
                            <div class="metric-value">{consistency:.0f}%</div>
                        </div>
                    </div>

                    <div class="footer">
                        <p>Keep journaling regularly to maintain insights and track your wellbeing over time.</p>
                        <p>Generated by Personal Journaling System</p>
                    </div>
                </div>
            </body>
            </html>
            """
            return html

        except Exception as e:
            logger.error(f"Failed to generate weekly digest email: {e}")
            return "<html><body><p>Weekly digest generation failed</p></body></html>"
