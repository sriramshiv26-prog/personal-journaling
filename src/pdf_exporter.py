"""Export reports to PDF format using weasyprint

HTML→PDF conversion for professional monthly and quarterly reports.
Extends exporter pattern from exporters.py with CSS rendering support.
"""

import logging
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime
import base64
import io

logger = logging.getLogger(__name__)


class PdfExporter:
    """Export reports to professional PDF format via HTML→PDF conversion"""

    def __init__(self):
        """Initialize PDF exporter with weasyprint"""
        try:
            from weasyprint import HTML, CSS
            self.HTML = HTML
            self.CSS = CSS
            self.available = True
        except ImportError:
            logger.warning("weasyprint not installed. Install: pip install weasyprint")
            self.available = False

    def monthly_report(
        self,
        summary_data: Dict,
        analytics_data: Dict,
        month: datetime,
        output_file: Optional[Path] = None,
    ) -> Optional[bytes]:
        """
        Generate professional monthly PDF report

        Args:
            summary_data: Dict with summary, key_themes, growth_areas, mood_arc from SummaryGenerator
            analytics_data: Dict with mood data, blockers, consistency from dashboard_api
            month: datetime object for report month
            output_file: Optional file path to save PDF (if None, returns bytes)

        Returns:
            PDF bytes or Path if output_file provided, None on error
        """
        if not self.available:
            logger.error("PDF export not available - weasyprint not installed")
            return None

        try:
            html_string = self._render_monthly_template(summary_data, analytics_data, month)
            pdf_bytes = self._html_to_pdf(html_string)

            if output_file:
                output_file.parent.mkdir(parents=True, exist_ok=True)
                with open(output_file, "wb") as f:
                    f.write(pdf_bytes)
                logger.info(f"Exported monthly report to {output_file}")
                return output_file
            else:
                return pdf_bytes

        except Exception as e:
            logger.error(f"Monthly PDF export failed: {e}")
            return None

    def quarterly_report(
        self,
        quarterly_data: Dict,
        quarter: str,
        year: int,
        output_file: Optional[Path] = None,
    ) -> Optional[bytes]:
        """
        Generate quarterly PDF report aggregating 3 months

        Args:
            quarterly_data: Dict with aggregated monthly reports and trends
            quarter: Quarter identifier (Q1, Q2, Q3, Q4)
            year: Year for the quarter
            output_file: Optional file path to save PDF

        Returns:
            PDF bytes or Path if output_file provided, None on error
        """
        if not self.available:
            logger.error("PDF export not available - weasyprint not installed")
            return None

        try:
            html_string = self._render_quarterly_template(quarterly_data, quarter, year)
            pdf_bytes = self._html_to_pdf(html_string)

            if output_file:
                output_file.parent.mkdir(parents=True, exist_ok=True)
                with open(output_file, "wb") as f:
                    f.write(pdf_bytes)
                logger.info(f"Exported quarterly report to {output_file}")
                return output_file
            else:
                return pdf_bytes

        except Exception as e:
            logger.error(f"Quarterly PDF export failed: {e}")
            return None

    def html_report(
        self,
        summary_data: Dict,
        analytics_data: Dict,
        month: datetime,
    ) -> Optional[str]:
        """
        Generate HTML version of monthly report (for email or web display)

        Args:
            summary_data: Dict with summary, key_themes, growth_areas, mood_arc
            analytics_data: Dict with mood data, blockers, consistency
            month: datetime object for report month

        Returns:
            HTML string or None on error
        """
        try:
            return self._render_monthly_template(summary_data, analytics_data, month)
        except Exception as e:
            logger.error(f"HTML report rendering failed: {e}")
            return None

    def _render_monthly_template(
        self, summary_data: Dict, analytics_data: Dict, month: datetime
    ) -> str:
        """Render Jinja2 template for monthly report with all sections"""
        month_name = month.strftime("%B")
        year = month.year

        mood_data = analytics_data.get("mood", {})
        blocker_data = analytics_data.get("blockers", {})
        consistency_data = analytics_data.get("consistency", {})

        summary = summary_data.get("summary", "No summary available")
        key_themes = summary_data.get("key_themes", [])
        growth_areas = summary_data.get("growth_areas", [])
        mood_arc = summary_data.get("mood_arc", "Unknown")

        mood_avg = mood_data.get("average_mood", 0)
        mood_min = mood_data.get("min_mood", 0)
        mood_max = mood_data.get("max_mood", 0)

        top_blockers = blocker_data.get("top_blockers", [])[:5]
        consistency_pct = consistency_data.get("consistency_percentage", 0)
        entries_count = consistency_data.get("entries_count", 0)

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                {self._format_report_styles()}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Monthly Report</h1>
                    <p class="month-title">{month_name} {year}</p>
                    <p class="generated-date">Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
                </div>

                <div class="executive-summary">
                    <h2>Executive Summary</h2>
                    <p>{summary}</p>
                </div>

                <div class="metrics-grid">
                    <h2>Key Metrics</h2>
                    <div class="metrics-row">
                        <div class="metric-box">
                            <div class="metric-label">Mood Trend</div>
                            <div class="metric-value">{mood_arc}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">Average Mood</div>
                            <div class="metric-value">{mood_avg:.1f}/10</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">Consistency</div>
                            <div class="metric-value">{consistency_pct:.0f}%</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">Entries</div>
                            <div class="metric-value">{entries_count}</div>
                        </div>
                    </div>
                    <div class="metrics-detail">
                        <p>Mood Range: {mood_min:.1f} - {mood_max:.1f}</p>
                    </div>
                </div>

                <div class="section">
                    <h2>Key Themes</h2>
                    <ul class="theme-list">
        """

        for theme in key_themes:
            html += f'<li>{theme}</li>\n'

        html += """
                    </ul>
                </div>

                <div class="section">
                    <h2>Growth Areas</h2>
                    <ul class="growth-list">
        """

        for area in growth_areas:
            html += f'<li>{area}</li>\n'

        html += """
                    </ul>
                </div>

                <div class="section">
                    <h2>Top Blockers</h2>
                    <ul class="blocker-list">
        """

        for blocker in top_blockers:
            if isinstance(blocker, dict):
                name = blocker.get("name", "Unknown")
                count = blocker.get("count", 0)
                html += f'<li>{name} ({count} occurrences)</li>\n'
            else:
                html += f'<li>{blocker}</li>\n'

        html += """
                    </ul>
                </div>

                <div class="footer">
                    <p>Generated by Personal Journaling System</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def _render_quarterly_template(
        self, quarterly_data: Dict, quarter: str, year: int
    ) -> str:
        """Render HTML template for quarterly report with trend analysis"""
        summary = quarterly_data.get("summary", "No quarterly summary available")
        monthly_summaries = quarterly_data.get("monthly_summaries", [])
        trends = quarterly_data.get("trends", {})

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                {self._format_report_styles()}
                .monthly-section {{ page-break-inside: avoid; margin-bottom: 30px; border-top: 2px solid #3498db; padding-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Quarterly Report</h1>
                    <p class="month-title">{quarter} {year}</p>
                    <p class="generated-date">Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}</p>
                </div>

                <div class="executive-summary">
                    <h2>Executive Summary</h2>
                    <p>{summary}</p>
                </div>

                <div class="section">
                    <h2>Quarterly Trends</h2>
                    <p><strong>Mood Trajectory:</strong> {trends.get('mood_trajectory', 'Unknown')}</p>
                    <p><strong>Key Patterns:</strong> {trends.get('key_patterns', 'None detected')}</p>
                </div>

                <div class="section">
                    <h2>Monthly Breakdown</h2>
        """

        for i, month_summary in enumerate(monthly_summaries, 1):
            month_name = month_summary.get("month", f"Month {i}")
            month_text = month_summary.get("summary", "No summary")

            html += f"""
                    <div class="monthly-section">
                        <h3>{month_name}</h3>
                        <p>{month_text}</p>
                    </div>
            """

        html += """
                </div>

                <div class="footer">
                    <p>Generated by Personal Journaling System</p>
                </div>
            </div>
        </body>
        </html>
        """

        return html

    def _html_to_pdf(self, html_string: str) -> bytes:
        """Convert HTML string to PDF bytes using weasyprint"""
        try:
            pdf_bytes = self.HTML(string=html_string).write_pdf()
            return pdf_bytes
        except Exception as e:
            logger.error(f"HTML to PDF conversion failed: {e}")
            raise

    def _format_report_styles(self) -> str:
        """Return CSS stylesheet for professional report rendering"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
            color: #333;
            line-height: 1.6;
            background-color: #fff;
        }

        .container {
            max-width: 850px;
            margin: 0 auto;
            padding: 40px;
        }

        .header {
            border-bottom: 3px solid #3498db;
            padding-bottom: 20px;
            margin-bottom: 40px;
            text-align: center;
        }

        .header h1 {
            color: #2c3e50;
            font-size: 32px;
            margin-bottom: 10px;
        }

        .month-title {
            color: #34495e;
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 5px;
        }

        .generated-date {
            color: #7f8c8d;
            font-size: 12px;
            font-style: italic;
        }

        .executive-summary {
            background-color: #ecf0f1;
            padding: 20px;
            border-left: 4px solid #3498db;
            margin-bottom: 30px;
            border-radius: 4px;
        }

        .executive-summary h2 {
            color: #2c3e50;
            margin-bottom: 15px;
            font-size: 18px;
        }

        .executive-summary p {
            color: #34495e;
            line-height: 1.7;
        }

        .metrics-grid {
            margin-bottom: 40px;
        }

        .metrics-grid h2 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 18px;
        }

        .metrics-row {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr 1fr;
            gap: 15px;
            margin-bottom: 15px;
        }

        .metric-box {
            border: 1px solid #bdc3c7;
            padding: 15px;
            border-radius: 4px;
            background-color: #f8f9fa;
            text-align: center;
        }

        .metric-label {
            font-size: 12px;
            color: #7f8c8d;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
        }

        .metric-value {
            font-size: 20px;
            font-weight: bold;
            color: #3498db;
        }

        .metrics-detail {
            font-size: 13px;
            color: #7f8c8d;
            padding: 10px 0;
        }

        .section {
            margin-bottom: 30px;
            page-break-inside: avoid;
        }

        .section h2 {
            color: #2c3e50;
            margin-bottom: 15px;
            font-size: 18px;
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 10px;
        }

        .theme-list,
        .growth-list,
        .blocker-list {
            list-style-position: inside;
            color: #34495e;
        }

        .theme-list li,
        .growth-list li,
        .blocker-list li {
            margin-bottom: 8px;
            padding-left: 10px;
        }

        .footer {
            border-top: 1px solid #ecf0f1;
            margin-top: 40px;
            padding-top: 20px;
            text-align: center;
            color: #95a5a6;
            font-size: 12px;
        }

        @media print {
            body {
                background-color: white;
            }
            .container {
                max-width: 100%;
            }
        }
        """
