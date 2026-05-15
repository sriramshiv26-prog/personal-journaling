"""Export Formatters for Insights

Export insights to multiple formats:
- DOCX: Professional monthly/weekly reports
- Email: HTML for sharing via email
- JSON: Structured data for APIs
- Vault: Shareable markdown format
"""

import logging
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import io

logger = logging.getLogger(__name__)


class DocxExporter:
    """Export insights to professional DOCX format"""

    def __init__(self):
        """Initialize DOCX exporter"""
        try:
            from docx import Document
            from docx.shared import Pt, RGBColor, Inches
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            self.Document = Document
            self.Pt = Pt
            self.RGBColor = RGBColor
            self.Inches = Inches
            self.WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH
            self.available = True
        except ImportError:
            logger.warning("python-docx not installed. Install: pip install python-docx")
            self.available = False

    def export_weekly_report(
        self, insight_text: str, metrics: Dict, output_file: Path
    ) -> Optional[Path]:
        """
        Export weekly report to DOCX

        Args:
            insight_text: Generated insight markdown
            metrics: Mood, theme, blocker data
            output_file: Output file path

        Returns:
            Path to created file or None
        """
        if not self.available:
            logger.error("DOCX export not available")
            return None

        try:
            doc = self.Document()

            doc.add_heading("Weekly Insight Report", 0)
            doc.add_paragraph(
                f"Generated: {datetime.now().strftime('%B %d, %Y')}"
            ).italic = True

            doc.add_heading("Metrics", level=1)
            mood = metrics.get("mood", {})
            doc.add_paragraph(f"Mood: {mood.get('average_mood', 0)}/10 ({mood.get('trend', 'unknown')})")

            themes = metrics.get("themes", {})
            if themes.get("dominant_themes"):
                doc.add_paragraph(f"Focus: {', '.join(themes['dominant_themes'])}")

            doc.add_heading("Insights", level=1)
            for line in insight_text.split("\n"):
                if line.strip():
                    doc.add_paragraph(line)

            output_file.parent.mkdir(parents=True, exist_ok=True)
            doc.save(output_file)
            logger.info(f"Exported weekly report to {output_file}")
            return output_file

        except Exception as e:
            logger.error(f"DOCX export failed: {e}")
            return None

    def export_monthly_report(
        self, insights: Dict, output_file: Path
    ) -> Optional[Path]:
        """
        Export comprehensive monthly report

        Args:
            insights: Dict with weekly insights, goals, metrics
            output_file: Output file path

        Returns:
            Path to created file or None
        """
        if not self.available:
            logger.error("DOCX export not available")
            return None

        try:
            doc = self.Document()

            doc.add_heading("Monthly Report", 0)
            doc.add_paragraph(datetime.now().strftime("%B %Y")).bold = True

            doc.add_heading("Executive Summary", level=1)
            doc.add_paragraph(insights.get("summary", "No summary available"))

            doc.add_heading("Weekly Breakdown", level=1)
            for week in insights.get("weeks", []):
                doc.add_heading(week.get("title", "Week"), level=2)
                doc.add_paragraph(week.get("content", ""))

            doc.add_heading("Goals Progress", level=1)
            doc.add_paragraph(insights.get("goals_summary", "No goals data"))

            doc.add_heading("Key Learnings", level=1)
            for learning in insights.get("learnings", []):
                doc.add_paragraph(learning, style="List Bullet")

            output_file.parent.mkdir(parents=True, exist_ok=True)
            doc.save(output_file)
            logger.info(f"Exported monthly report to {output_file}")
            return output_file

        except Exception as e:
            logger.error(f"Monthly export failed: {e}")
            return None

    def add_forecast_chart(
        self, doc, forecast_data: Dict, title: str = "Mood Forecast"
    ) -> None:
        """
        Add mood forecast chart to DOCX document

        Args:
            doc: python-docx Document object
            forecast_data: ForecastResult dict with forecast_7day, forecast_30day, etc.
            title: Chart title
        """
        try:
            import matplotlib.pyplot as plt
            import numpy as np

            # Extract forecast data
            forecast_7day = forecast_data.get('forecast_7day', [])
            has_data = forecast_data.get('has_sufficient_data', False)

            if not has_data or not forecast_7day:
                doc.add_paragraph("Insufficient data for forecast chart (need 7+ days)")
                return

            # Create simple line chart
            fig, ax = plt.subplots(figsize=(6, 3), dpi=100)
            days = list(range(1, len(forecast_7day) + 1))
            ax.plot(days, forecast_7day, marker='o', linestyle='-', color='#2E86AB', linewidth=2)
            ax.set_xlabel('Days')
            ax.set_ylabel('Mood (1-10)')
            ax.set_title(title)
            ax.set_ylim(0, 10)
            ax.grid(True, alpha=0.3)

            # Save chart to bytes
            img_bytes = io.BytesIO()
            fig.savefig(img_bytes, format='png', bbox_inches='tight', dpi=100)
            img_bytes.seek(0)
            plt.close(fig)

            # Add to DOCX
            doc.add_heading(title, level=2)
            doc.add_picture(img_bytes, width=self.Inches(5.5))

            # Add interpretation
            trend = forecast_data.get('trend_direction', 'unknown')
            confidence = forecast_data.get('confidence_r2', 0)
            doc.add_paragraph(
                f"Trend: {trend} | Confidence: {confidence:.1%}"
            ).italic = True

        except ImportError:
            logger.warning("matplotlib not available for forecast charts")
            doc.add_paragraph(f"{title}: matplotlib required for charts")
        except Exception as e:
            logger.warning(f"Could not add forecast chart: {e}")

    def export_predictive_report(
        self, predictive_data: Dict, output_file: Path
    ) -> Optional[Path]:
        """
        Export comprehensive predictive report to DOCX with forecasts and burnout assessment

        Args:
            predictive_data: Dict with forecast, burnout, and anomalies
            output_file: Output file path

        Returns:
            Path to created file or None
        """
        if not self.available:
            logger.error("DOCX export not available")
            return None

        try:
            doc = self.Document()

            doc.add_heading("Predictive Insights Report", 0)
            doc.add_paragraph(
                f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}"
            ).italic = True

            # Mood Forecast Section
            forecast = predictive_data.get('forecast', {})
            if forecast.get('has_sufficient_data'):
                self.add_forecast_chart(doc, forecast, "Mood Forecast (7-Day)")

            # Burnout Assessment Section
            burnout = predictive_data.get('burnout', {})
            if burnout:
                doc.add_heading("Burnout Assessment", level=1)
                score = burnout.get('burnout_risk_score', 0)
                level = burnout.get('risk_level', 'unknown')

                # Color-coded paragraph
                p = doc.add_paragraph()
                run = p.add_run(f"Risk Level: {level.upper()} ({score:.0f}/100)")
                if level == 'critical':
                    run.font.color.rgb = self.RGBColor(192, 0, 0)
                elif level == 'high':
                    run.font.color.rgb = self.RGBColor(255, 102, 0)
                elif level == 'medium':
                    run.font.color.rgb = self.RGBColor(255, 192, 0)
                else:
                    run.font.color.rgb = self.RGBColor(0, 128, 0)
                run.font.bold = True

                # Contributing factors
                if burnout.get('contributing_factors'):
                    doc.add_paragraph("Contributing Factors:", style='List Bullet')
                    for factor in burnout['contributing_factors']:
                        doc.add_paragraph(factor, style='List Bullet 2')

            # Anomalies Section
            anomalies = predictive_data.get('anomalies', {})
            if anomalies.get('anomalies'):
                doc.add_heading("Detected Anomalies", level=1)
                for anomaly in anomalies['anomalies'][:5]:
                    doc.add_paragraph(
                        f"{anomaly.get('date')}: {anomaly.get('type')} "
                        f"({anomaly.get('severity')}) - {anomaly.get('context')}",
                        style='List Bullet'
                    )

            output_file.parent.mkdir(parents=True, exist_ok=True)
            doc.save(output_file)
            logger.info(f"Exported predictive report to {output_file}")
            return output_file

        except Exception as e:
            logger.error(f"Predictive report export failed: {e}")
            return None


class EmailExporter:
    """Export insights as HTML email"""

    def export_weekly_email(
        self, insight_text: str, metrics: Dict
    ) -> str:
        """
        Export weekly insight as HTML email

        Args:
            insight_text: Generated insight
            metrics: Mood, theme, blocker data

        Returns:
            HTML email body
        """
        mood = metrics.get("mood", {})
        themes = metrics.get("themes", {})

        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .metric {{ margin: 10px 0; }}
                .insight {{ margin-top: 20px; line-height: 1.6; }}
                .footer {{ margin-top: 30px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>Weekly Insight Report</h2>
                <p>{datetime.now().strftime('%B %d, %Y')}</p>
            </div>

            <div class="metrics">
                <h3>Key Metrics</h3>
                <div class="metric">
                    <strong>Mood:</strong> {mood.get('average_mood', 0)}/10 ({mood.get('trend', 'unknown')})
                </div>
                <div class="metric">
                    <strong>Focus Areas:</strong> {', '.join(themes.get('dominant_themes', []))}
                </div>
            </div>

            <div class="insight">
                <h3>This Week's Insights</h3>
                {insight_text.replace(chr(10), '<br>')}
            </div>

            <div class="footer">
                <p>Generated by Personal Journaling System</p>
            </div>
        </body>
        </html>
        """
        return html

    def export_predictive_email(
        self, forecast_data: Dict, burnout_data: Dict, anomalies_data: Dict
    ) -> str:
        """
        Export predictive insights as HTML email with burnout alert

        Args:
            forecast_data: Mood forecast result
            burnout_data: Burnout assessment result
            anomalies_data: Anomalies detection result

        Returns:
            HTML email body
        """
        # Color mapping for burnout levels
        color_map = {
            'critical': '#C00000',
            'high': '#FF6600',
            'medium': '#FFC000',
            'low': '#008000',
            'unknown': '#999999',
        }

        burnout_score = burnout_data.get('burnout_risk_score', 0)
        burnout_level = burnout_data.get('risk_level', 'unknown')
        burnout_color = color_map.get(burnout_level, '#999999')

        factors = burnout_data.get('contributing_factors', [])
        anomalies = anomalies_data.get('anomalies', [])[:3]

        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
                .alert-box {{
                    background-color: {burnout_color};
                    color: white;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 20px 0;
                    font-weight: bold;
                }}
                .alert-title {{ font-size: 18px; margin-bottom: 10px; }}
                .alert-score {{ font-size: 24px; }}
                .section {{ margin: 20px 0; }}
                .section-title {{ font-size: 14px; font-weight: bold; color: #333; margin: 15px 0 10px 0; }}
                .factor {{ margin: 5px 0; padding: 5px; background: #f9f9f9; border-left: 3px solid {burnout_color}; }}
                .anomaly {{ margin: 5px 0; padding: 5px; background: #fffacd; border-left: 3px solid #FFD700; }}
                .footer {{ margin-top: 30px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h2>Predictive Insights Alert</h2>
                <p>{datetime.now().strftime('%B %d, %Y')}</p>
            </div>

            <div class="alert-box">
                <div class="alert-title">Burnout Risk Assessment</div>
                <div class="alert-score">{burnout_level.upper()}: {burnout_score:.0f}/100</div>
            </div>

            <div class="section">
                <div class="section-title">Contributing Factors</div>
        """

        for factor in factors:
            html += f'<div class="factor">{factor}</div>\n'

        html += """
            </div>

            <div class="section">
                <div class="section-title">Mood Forecast (7-Day)</div>
        """

        forecast_7day = forecast_data.get('forecast_7day', [])
        if forecast_7day:
            trend = forecast_data.get('trend_direction', 'unknown')
            html += f'<p>Trend: <strong>{trend}</strong> | Starting mood: {forecast_7day[0]:.1f}/10</p>'
        else:
            html += '<p>Insufficient data for forecast</p>'

        html += """
            </div>
        """

        if anomalies:
            html += """
            <div class="section">
                <div class="section-title">Recent Anomalies</div>
            """
            for anomaly in anomalies:
                html += f'''<div class="anomaly">
                    <strong>{anomaly.get('date')}</strong>: {anomaly.get('type')} ({anomaly.get('severity')})
                    <br>{anomaly.get('context')}
                </div>
                '''
            html += """
            </div>
            """

        html += """
            <div class="footer">
                <p>This is an automated predictive alert from your Personal Journaling System.</p>
                <p>If burnout risk is high or critical, consider reaching out for support.</p>
            </div>
        </body>
        </html>
        """
        return html


class JsonExporter:
    """Export insights as structured JSON"""

    def export_to_json(
        self, insights: Dict, metrics: Dict, output_file: Path
    ) -> Optional[Path]:
        """
        Export insights and metrics as JSON

        Args:
            insights: Generated insights dict
            metrics: Analysis metrics
            output_file: Output file path

        Returns:
            Path to created file or None
        """
        try:
            export_data = {
                "generated_at": datetime.now().isoformat(),
                "metrics": {
                    "mood": metrics.get("mood", {}),
                    "themes": metrics.get("themes", {}),
                    "blockers": metrics.get("blockers", {}),
                    "productivity": metrics.get("productivity", {}),
                },
                "insights": insights,
            }

            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, "w") as f:
                json.dump(export_data, f, indent=2, default=str)

            logger.info(f"Exported JSON to {output_file}")
            return output_file

        except Exception as e:
            logger.error(f"JSON export failed: {e}")
            return None

    def export_predictive_data(
        self, forecast_data: Dict, burnout_data: Dict, anomalies_data: Dict, output_file: Path
    ) -> Optional[Path]:
        """
        Export comprehensive predictive data including anomaly timeline to JSON

        Args:
            forecast_data: Mood forecast result
            burnout_data: Burnout assessment result
            anomalies_data: Anomalies detection result
            output_file: Output file path

        Returns:
            Path to created file or None
        """
        try:
            # Build anomaly timeline
            anomalies = anomalies_data.get('anomalies', [])
            anomaly_timeline = []
            for anomaly in sorted(anomalies, key=lambda x: x.get('date', ''), reverse=True):
                anomaly_timeline.append({
                    "date": anomaly.get('date'),
                    "type": anomaly.get('type'),
                    "severity": anomaly.get('severity'),
                    "z_score": round(anomaly.get('z_score', 0), 2),
                    "context": anomaly.get('context'),
                })

            export_data = {
                "generated_at": datetime.now().isoformat(),
                "forecast": {
                    "trend_direction": forecast_data.get('trend_direction'),
                    "confidence_r2": round(forecast_data.get('confidence_r2', 0), 2),
                    "slope": round(forecast_data.get('slope', 0), 3),
                    "forecast_7day": [round(x, 2) for x in forecast_data.get('forecast_7day', [])],
                    "forecast_30day": [round(x, 2) for x in forecast_data.get('forecast_30day', [])],
                    "has_sufficient_data": forecast_data.get('has_sufficient_data', False),
                },
                "burnout_assessment": {
                    "burnout_risk_score": round(burnout_data.get('burnout_risk_score', 0), 1),
                    "risk_level": burnout_data.get('risk_level'),
                    "confidence": round(burnout_data.get('confidence', 0), 2),
                    "contributing_factors": burnout_data.get('contributing_factors', []),
                    "factor_scores": {
                        k: round(v, 1)
                        for k, v in burnout_data.get('factor_scores', {}).items()
                    },
                },
                "anomaly_timeline": anomaly_timeline,
                "anomaly_summary": {
                    "total_detected": len(anomalies),
                    "critical_count": sum(1 for a in anomalies if a.get('severity') == 'high'),
                    "medium_count": sum(1 for a in anomalies if a.get('severity') == 'medium'),
                    "low_count": sum(1 for a in anomalies if a.get('severity') == 'low'),
                },
            }

            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, "w") as f:
                json.dump(export_data, f, indent=2, default=str)

            logger.info(f"Exported predictive data to {output_file}")
            return output_file

        except Exception as e:
            logger.error(f"Predictive data export failed: {e}")
            return None


class MinutesVaultExporter:
    """Export insights to shareable Vault markdown format"""

    def export_to_vault(
        self, insights: Dict, vault_path: Path
    ) -> Optional[Path]:
        """
        Export insights to vault format

        Args:
            insights: Generated insights
            vault_path: Vault directory

        Returns:
            Path to created file or None
        """
        try:
            week_str = datetime.now().strftime("%Y-W%U")
            output_file = vault_path / "05-Insights" / f"{week_str}.md"

            content = f"""# Weekly Insights — {week_str}

**Generated:** {datetime.now().strftime('%B %d, %Y')}

## Summary

{insights.get('summary', 'No summary available')}

## Key Patterns

{chr(10).join([f"- {p}" for p in insights.get('patterns', [])])}

## Actions

{chr(10).join([f"- [ ] {a}" for a in insights.get('actions', [])])}

## Reflection

{insights.get('reflection', 'Reflect on the week')}

---

*Auto-generated from journaling data*
"""

            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, "w") as f:
                f.write(content)

            logger.info(f"Exported to vault: {output_file}")
            return output_file

        except Exception as e:
            logger.error(f"Vault export failed: {e}")
            return None
