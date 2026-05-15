"""Slack Integration for Real-Time Alerts and Digests

Export insights and alerts to Slack via webhook for real-time notifications:
- Weekly digest: formatted summary of journaling insights
- Burnout alert: burnout risk assessment with risk level
- Anomaly alert: detected anomalies (mood drops, blocker spikes, theme shifts)
"""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class SlackExporter:
    """Export insights to Slack messages via webhook"""

    # Slack color mapping for risk levels (hex codes without #)
    COLOR_MAP = {
        'critical': 'danger',    # Red
        'high': 'warning',       # Orange
        'medium': '#FFC000',     # Yellow
        'low': 'good',           # Green
        'unknown': '#999999',    # Gray
    }

    def __init__(self):
        """Initialize Slack exporter"""
        pass

    def export_weekly_message(self, weekly_data: Dict) -> Dict:
        """
        Format weekly summary as Slack message blocks

        Args:
            weekly_data: Dict with mood, themes, blockers, productivity data

        Returns:
            Slack message dict with blocks ready for webhook POST
        """
        try:
            mood_data = weekly_data.get('mood', {})
            themes_data = weekly_data.get('themes', {})
            blockers_data = weekly_data.get('blockers', {})
            productivity_data = weekly_data.get('productivity', {})

            average_mood = mood_data.get('average_mood', 0)
            mood_trend = mood_data.get('trend', 'unknown')

            # Color code based on trend
            trend_color = 'good' if mood_trend == 'improving' else ('warning' if mood_trend == 'declining' else '')

            message = {
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": "Weekly Journaling Summary"
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": f"*Mood Trend*\n{mood_trend.capitalize()}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Average Mood*\n{average_mood}/10"
                            }
                        ]
                    },
                    {
                        "type": "divider"
                    }
                ]
            }

            # Add themes if available
            if themes_data.get('dominant_themes'):
                themes_text = ', '.join(themes_data['dominant_themes'][:3])
                message['blocks'].append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Focus Areas*\n{themes_text}"
                    }
                })

            # Add blockers summary
            blocker_count = blockers_data.get('total', 0)
            if blocker_count > 0:
                message['blocks'].append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Active Blockers*\n{blocker_count} items"
                    }
                })

            # Add productivity score
            consistency = productivity_data.get('consistency', 0)
            message['blocks'].append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"*Journaling Consistency*\n{consistency:.0f}%"
                }
            })

            message['blocks'].append({
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "Personal Journaling System"
                    }
                ]
            })

            return message

        except Exception as e:
            logger.error(f"Failed to format weekly Slack message: {e}")
            return {"text": "Failed to generate weekly summary"}

    def export_burnout_alert(self, burnout_assessment: Dict) -> Dict:
        """
        Format burnout alert as Slack message blocks

        Args:
            burnout_assessment: BurnoutAssessment dict with score, risk level, factors

        Returns:
            Slack message dict with color-coded alert
        """
        try:
            burnout_score = burnout_assessment.get('burnout_risk_score', 0)
            risk_level = burnout_assessment.get('risk_level', 'unknown')
            contributing_factors = burnout_assessment.get('contributing_factors', [])
            factor_scores = burnout_assessment.get('factor_scores', {})

            # Get color for risk level
            color = self.COLOR_MAP.get(risk_level, self.COLOR_MAP['unknown'])

            # Risk level emoji/indicator
            risk_indicators = {
                'critical': 'CRITICAL',
                'high': 'HIGH',
                'medium': 'MEDIUM',
                'low': 'LOW',
                'unknown': 'UNKNOWN'
            }
            risk_text = risk_indicators.get(risk_level, 'UNKNOWN')

            message = {
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": "Burnout Risk Assessment"
                        }
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Risk Level: {risk_text}*\nScore: {burnout_score:.0f}/100"
                        },
                        "accessory": {
                            "type": "button",
                            "text": {
                                "type": "plain_text",
                                "text": "View Full Report"
                            },
                            "value": "view_burnout_report"
                        }
                    }
                ]
            }

            # Add color bar (using divider as visual separator)
            if color and color not in ['good', 'warning', 'danger']:
                message['blocks'].append({
                    "type": "divider"
                })

            # Add contributing factors
            if contributing_factors:
                factors_text = "\n".join([f"• {factor}" for factor in contributing_factors[:5]])
                message['blocks'].append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Contributing Factors*\n{factors_text}"
                    }
                })

            # Add factor breakdown if available
            if factor_scores:
                score_items = [f"• {k.replace('_', ' ').title()}: {v:.1f}"
                              for k, v in list(factor_scores.items())[:3]]
                if score_items:
                    message['blocks'].append({
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Factor Breakdown*\n" + "\n".join(score_items)
                        }
                    })

            message['blocks'].append({
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"Assessment generated | Risk Level: {risk_text}"
                    }
                ]
            })

            return message

        except Exception as e:
            logger.error(f"Failed to format burnout alert: {e}")
            return {"text": f"Burnout Risk: {burnout_assessment.get('risk_level', 'unknown')} ({burnout_assessment.get('burnout_risk_score', 0):.0f}/100)"}

    def export_anomaly_alert(self, anomalies: List[Dict]) -> Dict:
        """
        Format detected anomalies as Slack message blocks

        Args:
            anomalies: List of Anomaly dicts with type, severity, date, context

        Returns:
            Slack message dict with grouped anomalies
        """
        try:
            if not anomalies:
                return {
                    "blocks": [
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": "No anomalies detected. Pattern is normal."
                            }
                        }
                    ]
                }

            # Group anomalies by type
            grouped = {}
            for anomaly in anomalies:
                anomaly_type = anomaly.get('type', 'unknown')
                if anomaly_type not in grouped:
                    grouped[anomaly_type] = []
                grouped[anomaly_type].append(anomaly)

            message = {
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": "Anomalies Detected"
                        }
                    }
                ]
            }

            # Add each anomaly group
            type_labels = {
                'mood_drop': 'Mood Drop',
                'blocker_spike': 'Blocker Spike',
                'theme_shift': 'Theme Shift'
            }

            for anomaly_type, items in grouped.items():
                type_label = type_labels.get(anomaly_type, anomaly_type.replace('_', ' ').title())

                # Group by severity
                severity_items = {}
                for item in items:
                    severity = item.get('severity', 'medium')
                    if severity not in severity_items:
                        severity_items[severity] = []
                    severity_items[severity].append(item)

                # Create section for this anomaly type
                anomaly_text = f"*{type_label}*\n"
                for severity in ['high', 'medium', 'low']:
                    if severity in severity_items:
                        count = len(severity_items[severity])
                        anomaly_text += f"• {severity.capitalize()}: {count} occurrence(s)\n"

                message['blocks'].append({
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": anomaly_text.rstrip()
                    }
                })

            message['blocks'].append({
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": f"Total anomalies: {len(anomalies)}"
                    }
                ]
            })

            return message

        except Exception as e:
            logger.error(f"Failed to format anomaly alert: {e}")
            return {"text": f"Anomalies detected: {len(anomalies)} items"}
