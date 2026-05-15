"""Tests for PDF export functionality"""

import pytest
from datetime import datetime, date
from unittest.mock import Mock, patch, MagicMock
import tempfile
from pathlib import Path

from src.pdf_exporter import PdfExporter


class TestMonthlyPdfGeneration:
    """Test monthly PDF report generation"""

    def test_monthly_pdf_renders_with_all_sections(self):
        """Should render PDF with all report sections"""
        exporter = PdfExporter()

        summary_data = {
            'summary': 'Test monthly summary',
            'key_themes': ['productivity', 'growth'],
            'growth_areas': ['delegation'],
            'mood_arc': 'Improving'
        }

        analytics_data = {
            'mood': {
                'average_mood': 7.5,
                'min_mood': 6.0,
                'max_mood': 8.5
            },
            'blockers': {
                'top_blockers': [
                    {'name': 'Time management', 'count': 3}
                ]
            },
            'consistency': {
                'consistency_percentage': 85,
                'entries_count': 25
            }
        }

        month = datetime(2026, 5, 1)

        html = exporter._render_monthly_template(summary_data, analytics_data, month)

        assert 'Test monthly summary' in html
        assert 'productivity' in html
        assert '7.5' in html or '7.5' in str(html)
        assert 'May' in html or '2026' in html

    def test_monthly_pdf_handles_empty_data(self):
        """Should handle empty or missing data gracefully"""
        exporter = PdfExporter()

        summary_data = {}
        analytics_data = {}
        month = datetime(2026, 5, 1)

        html = exporter._render_monthly_template(summary_data, analytics_data, month)

        assert isinstance(html, str)
        assert len(html) > 0
        assert 'html' in html.lower()

    def test_monthly_pdf_includes_metrics_grid(self):
        """Should include metrics grid in HTML"""
        exporter = PdfExporter()

        summary_data = {
            'summary': 'Summary',
            'key_themes': [],
            'growth_areas': [],
            'mood_arc': 'Stable'
        }

        analytics_data = {
            'mood': {'average_mood': 7.0, 'min_mood': 5.0, 'max_mood': 9.0},
            'blockers': {'top_blockers': []},
            'consistency': {'consistency_percentage': 75, 'entries_count': 20}
        }

        month = datetime(2026, 5, 1)

        html = exporter._render_monthly_template(summary_data, analytics_data, month)

        assert 'Mood Trend' in html
        assert 'Consistency' in html
        assert 'Entries' in html


class TestQuarterlyPdfGeneration:
    """Test quarterly PDF report generation"""

    def test_quarterly_pdf_aggregates_monthly_data(self):
        """Should render quarterly report with 3 months aggregated"""
        exporter = PdfExporter()

        quarterly_data = {
            'summary': 'Q2 2026 review',
            'monthly_summaries': [
                {'month': 'April', 'summary': 'April summary'},
                {'month': 'May', 'summary': 'May summary'},
                {'month': 'June', 'summary': 'June summary'}
            ],
            'trends': {
                'mood_trajectory': 'Improving',
                'key_patterns': 'Consistent progress'
            }
        }

        html = exporter._render_quarterly_template(quarterly_data, 'Q2', 2026)

        assert 'Q2' in html
        assert '2026' in html
        assert 'April' in html
        assert 'May' in html
        assert 'June' in html
        assert 'Improving' in html

    def test_quarterly_pdf_handles_empty_monthly_summaries(self):
        """Should handle missing monthly summaries"""
        exporter = PdfExporter()

        quarterly_data = {
            'summary': 'Quarterly review',
            'monthly_summaries': [],
            'trends': {}
        }

        html = exporter._render_quarterly_template(quarterly_data, 'Q3', 2026)

        assert isinstance(html, str)
        assert 'Q3' in html
        assert '2026' in html


class TestCssAndStyling:
    """Test CSS styling application"""

    def test_format_report_styles_returns_valid_css(self):
        """Should return valid CSS for PDF rendering"""
        exporter = PdfExporter()

        css = exporter._format_report_styles()

        assert isinstance(css, str)
        assert 'font-family' in css
        assert 'color' in css
        assert 'border' in css
        assert 'grid' in css

    def test_css_includes_professional_formatting(self):
        """Should include professional styling elements"""
        exporter = PdfExporter()

        css = exporter._format_report_styles()

        assert '#2c3e50' in css or '#' in css  # Color definitions
        assert 'border-radius' in css  # Rounded corners
        assert 'padding' in css  # Spacing
        assert 'max-width' in css  # Layout constraint


class TestHtmlToProxyConversion:
    """Test HTML to PDF conversion process"""

    def test_html_to_pdf_conversion_succeeds(self):
        """Should convert HTML to PDF bytes without errors"""
        exporter = PdfExporter()
        exporter.available = True

        # Mock weasyprint
        mock_html_class = MagicMock()
        mock_html_instance = MagicMock()
        mock_html_class.return_value = mock_html_instance
        mock_html_instance.write_pdf.return_value = b'PDF bytes'

        exporter.HTML = mock_html_class

        html = '<html><body>Test</body></html>'
        result = exporter._html_to_pdf(html)

        assert isinstance(result, bytes)
        assert len(result) > 0

    def test_html_to_pdf_handles_conversion_errors(self):
        """Should handle conversion errors gracefully"""
        exporter = PdfExporter()
        exporter.available = True

        mock_html_class = MagicMock()
        mock_html_class.side_effect = Exception("Conversion error")
        exporter.HTML = mock_html_class

        html = '<html>Malformed</html'

        with pytest.raises(Exception):
            exporter._html_to_pdf(html)


class TestHtmlReportGeneration:
    """Test HTML report generation for email"""

    def test_html_report_generates_valid_html(self):
        """Should generate valid HTML for email embedding"""
        exporter = PdfExporter()

        summary_data = {
            'summary': 'Test summary',
            'key_themes': ['work'],
            'growth_areas': [],
            'mood_arc': 'Stable'
        }

        analytics_data = {
            'mood': {'average_mood': 7.0, 'min_mood': 6.0, 'max_mood': 8.0},
            'blockers': {'top_blockers': []},
            'consistency': {'consistency_percentage': 80, 'entries_count': 22}
        }

        month = datetime(2026, 5, 1)

        html = exporter.html_report(summary_data, analytics_data, month)

        assert html is not None
        assert isinstance(html, str)
        assert '<html' in html.lower()
        assert '</html>' in html.lower()


class TestPdfExporterErrorHandling:
    """Test error handling in PDF exporter"""

    def test_monthly_report_handles_weasyprint_unavailable(self):
        """Should handle gracefully when weasyprint is not installed"""
        exporter = PdfExporter()
        exporter.available = False

        result = exporter.monthly_report(
            {'summary': 'Test'},
            {'mood': {}},
            datetime(2026, 5, 1)
        )

        assert result is None

    def test_html_report_handles_exceptions(self):
        """Should catch and handle exceptions in HTML generation"""
        exporter = PdfExporter()

        with patch.object(exporter, '_render_monthly_template', side_effect=Exception("Error")):
            result = exporter.html_report({}, {}, datetime(2026, 5, 1))

            assert result is None
