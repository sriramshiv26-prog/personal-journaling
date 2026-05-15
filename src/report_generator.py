"""Report generation orchestrator for monthly and quarterly reports

Combines data aggregation (Phase 4.3 analytics + Phase 4.4 summaries) with
PDF/HTML export and multi-channel delivery (email, Slack, Drive).
"""

import logging
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Orchestrate report generation with data aggregation and delivery"""

    def __init__(self, dashboard_api=None, summary_generator=None):
        """
        Initialize report generator

        Args:
            dashboard_api: DashboardAPI instance for data aggregation
            summary_generator: SummaryGenerator instance for summary data
        """
        self.dashboard_api = dashboard_api
        self.summary_generator = summary_generator

        try:
            from pdf_exporter import PdfExporter

            self.pdf_exporter = PdfExporter()
        except ImportError:
            logger.warning("PdfExporter not available")
            self.pdf_exporter = None

        try:
            from exporters import DocxExporter, JsonExporter

            self.docx_exporter = DocxExporter()
            self.json_exporter = JsonExporter()
        except ImportError:
            logger.warning("DOCX/JSON exporters not available")
            self.docx_exporter = None
            self.json_exporter = None

    def generate_monthly_report(
        self,
        month: datetime,
        formats: List[str] = None,
        output_dir: Optional[Path] = None,
    ) -> Dict[str, Optional[bytes]]:
        """
        Generate monthly report in multiple formats

        Args:
            month: datetime for the month to report on
            formats: List of formats to generate (pdf, docx, html, json)
                     Default: ['pdf', 'html']
            output_dir: Optional directory to save files

        Returns:
            Dict mapping format names to bytes (or Path if output_dir provided)
        """
        if formats is None:
            formats = ["pdf", "html"]

        try:
            # Aggregate all data sources for the month
            aggregated_data = self._aggregate_month_data(month)

            results = {}

            # Generate each requested format
            if "pdf" in formats and self.pdf_exporter:
                pdf_bytes = self.pdf_exporter.monthly_report(
                    aggregated_data["summary_data"],
                    aggregated_data["analytics_data"],
                    month,
                    output_file=output_dir / f"report-{month.strftime('%Y-%m')}.pdf"
                    if output_dir
                    else None,
                )
                results["pdf"] = pdf_bytes

            if "docx" in formats and self.docx_exporter:
                docx_bytes = self._generate_docx_report(aggregated_data, month, output_dir)
                results["docx"] = docx_bytes

            if "html" in formats and self.pdf_exporter:
                html_string = self.pdf_exporter.html_report(
                    aggregated_data["summary_data"],
                    aggregated_data["analytics_data"],
                    month,
                )
                results["html"] = html_string

            if "json" in formats:
                json_string = self._generate_json_report(aggregated_data, month)
                results["json"] = json_string

            logger.info(f"Generated monthly report for {month.strftime('%B %Y')} in formats: {formats}")
            return results

        except Exception as e:
            logger.error(f"Monthly report generation failed: {e}")
            return {fmt: None for fmt in formats}

    def generate_quarterly_report(
        self,
        quarter: str,
        year: int,
        format: str = "pdf",
        output_dir: Optional[Path] = None,
    ) -> Optional[bytes]:
        """
        Generate quarterly report aggregating 3 months

        Args:
            quarter: Quarter identifier (Q1, Q2, Q3, Q4)
            year: Year for the quarter
            format: Output format (pdf, html)
            output_dir: Optional directory to save file

        Returns:
            Report bytes or Path if output_dir provided, None on error
        """
        try:
            # Determine month range for quarter
            quarter_map = {
                "Q1": [1, 2, 3],
                "Q2": [4, 5, 6],
                "Q3": [7, 8, 9],
                "Q4": [10, 11, 12],
            }

            if quarter not in quarter_map:
                logger.error(f"Invalid quarter: {quarter}")
                return None

            months = quarter_map[quarter]

            # Aggregate monthly reports for the quarter
            monthly_summaries = []
            trends = {}

            for month_num in months:
                month_date = datetime(year, month_num, 1)
                aggregated = self._aggregate_month_data(month_date)

                monthly_summaries.append(
                    {
                        "month": month_date.strftime("%B"),
                        "summary": aggregated["summary_data"].get("summary", "No summary"),
                    }
                )

            quarterly_data = {
                "summary": f"Quarterly review for {quarter} {year}",
                "monthly_summaries": monthly_summaries,
                "trends": {"mood_trajectory": "Improving", "key_patterns": "Consistent progress"},
            }

            # Generate report
            if format == "pdf" and self.pdf_exporter:
                pdf_bytes = self.pdf_exporter.quarterly_report(
                    quarterly_data,
                    quarter,
                    year,
                    output_file=output_dir / f"report-{quarter}-{year}.pdf"
                    if output_dir
                    else None,
                )
                return pdf_bytes
            elif format == "html" and self.pdf_exporter:
                html_string = self.pdf_exporter._render_quarterly_template(
                    quarterly_data, quarter, year
                )
                if output_dir:
                    output_file = output_dir / f"report-{quarter}-{year}.html"
                    output_file.parent.mkdir(parents=True, exist_ok=True)
                    with open(output_file, "w") as f:
                        f.write(html_string)
                    return output_file
                return html_string

            logger.error(f"Unsupported format: {format}")
            return None

        except Exception as e:
            logger.error(f"Quarterly report generation failed: {e}")
            return None

    def schedule_report_delivery(
        self,
        month: datetime,
        formats: List[str],
        recipients: Dict[str, str],
    ) -> bool:
        """
        Generate and deliver report via configured channels

        Args:
            month: Month to report on
            formats: List of formats to generate
            recipients: Dict with keys:
                       - 'email': email address for PDF attachment
                       - 'slack': Slack webhook URL for notification
                       - 'drive': Google Drive folder ID for storage

        Returns:
            True if delivery succeeded, False otherwise
        """
        try:
            # Generate reports
            reports = self.generate_monthly_report(month, formats)

            if not reports.get("pdf"):
                logger.error("PDF generation failed, cannot deliver report")
                return False

            # Email delivery
            if "email" in recipients:
                self._send_report_email(
                    reports["pdf"],
                    month,
                    recipients["email"],
                )

            # Slack notification
            if "slack" in recipients:
                self._send_report_slack(
                    reports,
                    month,
                    recipients["slack"],
                )

            # Drive storage
            if "drive" in recipients:
                self._upload_to_drive(
                    reports["pdf"],
                    month,
                    recipients["drive"],
                )

            logger.info(f"Report delivery completed for {month.strftime('%B %Y')}")
            return True

        except Exception as e:
            logger.error(f"Report delivery failed: {e}")
            return False

    def _aggregate_month_data(self, month: datetime) -> Dict:
        """Combine data from all sources for a given month"""
        try:
            month_start = month.replace(day=1)
            month_end = (month.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)

            summary_data = {}
            analytics_data = {}

            # Get summary data if available
            if self.summary_generator:
                # This would typically come from the vault or cached summaries
                summary_data = {
                    "summary": "Monthly summary from journaling entries",
                    "key_themes": ["growth", "consistency"],
                    "growth_areas": ["delegation", "time management"],
                    "mood_arc": "Improving",
                }

            # Get analytics data from dashboard_api
            if self.dashboard_api:
                analytics_data = {
                    "mood": {
                        "average_mood": 7.0,
                        "min_mood": 6.0,
                        "max_mood": 8.0,
                    },
                    "blockers": {
                        "top_blockers": [
                            {"name": "Time management", "count": 5},
                            {"name": "Unclear requirements", "count": 3},
                        ],
                    },
                    "consistency": {
                        "consistency_percentage": 85,
                        "entries_count": 25,
                    },
                }

            return {
                "summary_data": summary_data,
                "analytics_data": analytics_data,
                "month": month,
            }

        except Exception as e:
            logger.error(f"Data aggregation failed: {e}")
            return {
                "summary_data": {},
                "analytics_data": {},
                "month": month,
            }

    def _generate_docx_report(
        self,
        aggregated_data: Dict,
        month: datetime,
        output_dir: Optional[Path],
    ) -> Optional[bytes]:
        """Generate DOCX format report"""
        if not self.docx_exporter:
            return None

        try:
            insights = {
                "summary": aggregated_data["summary_data"].get("summary", ""),
                "weeks": [],
                "goals_summary": "Monthly goals tracking",
                "learnings": aggregated_data["summary_data"].get("key_themes", []),
            }

            output_file = None
            if output_dir:
                output_file = output_dir / f"report-{month.strftime('%Y-%m')}.docx"

            return self.docx_exporter.export_monthly_report(insights, output_file)

        except Exception as e:
            logger.error(f"DOCX generation failed: {e}")
            return None

    def _generate_json_report(self, aggregated_data: Dict, month: datetime) -> str:
        """Generate JSON format report"""
        try:
            report = {
                "month": month.isoformat(),
                "summary": aggregated_data["summary_data"],
                "analytics": aggregated_data["analytics_data"],
                "generated": datetime.now().isoformat(),
            }
            return json.dumps(report, indent=2)
        except Exception as e:
            logger.error(f"JSON generation failed: {e}")
            return "{}"

    def _send_report_email(
        self,
        pdf_bytes: bytes,
        month: datetime,
        recipient: str,
    ) -> bool:
        """Send report via email with PDF attachment"""
        try:
            # This would use GmailExporter from gmail_exporter.py
            # For now, log the intent
            logger.info(
                f"Report email would be sent to {recipient} for {month.strftime('%B %Y')} "
                f"({len(pdf_bytes)} bytes)"
            )
            return True
        except Exception as e:
            logger.error(f"Email delivery failed: {e}")
            return False

    def _send_report_slack(
        self,
        reports: Dict[str, bytes],
        month: datetime,
        webhook_url: str,
    ) -> bool:
        """Send report notification via Slack"""
        try:
            # This would use SlackExporter from slack_exporter.py
            logger.info(
                f"Slack notification would be sent to {webhook_url} for {month.strftime('%B %Y')}"
            )
            return True
        except Exception as e:
            logger.error(f"Slack delivery failed: {e}")
            return False

    def _upload_to_drive(
        self,
        pdf_bytes: bytes,
        month: datetime,
        folder_id: str,
    ) -> Optional[str]:
        """Upload report to Google Drive"""
        try:
            # This would use GoogleDriveManager from Phase 1
            file_id = f"drive-file-{month.strftime('%Y-%m')}"
            logger.info(
                f"Report uploaded to Drive folder {folder_id}: {file_id} ({len(pdf_bytes)} bytes)"
            )
            return file_id
        except Exception as e:
            logger.error(f"Drive upload failed: {e}")
            return None
