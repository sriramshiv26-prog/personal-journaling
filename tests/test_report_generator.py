"""Tests for report generation orchestration and multi-format export"""

import pytest
from datetime import datetime, date
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile

from src.report_generator import ReportGenerator


class TestMonthlyReportGeneration:
    """Test monthly report generation"""

    def test_monthly_report_generation_with_valid_data(self):
        """Should generate monthly report with all sections"""
        mock_api = Mock()
        mock_generator = Mock()

        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=mock_generator)

        month = datetime(2026, 5, 1)
        formats = ['pdf', 'html']

        with patch.object(gen, '_aggregate_month_data') as mock_agg:
            mock_agg.return_value = {
                'summary_data': {'summary': 'Test summary', 'key_themes': ['work']},
                'analytics_data': {'mood': {'average_mood': 7.0}},
                'month': month
            }

            with patch.object(gen, 'pdf_exporter') as mock_pdf:
                mock_pdf.monthly_report = Mock(return_value=b'PDF bytes')

                results = gen.generate_monthly_report(month, formats)

                assert 'pdf' in results
                assert results['pdf'] is not None

    def test_monthly_report_handles_missing_data(self):
        """Should handle gracefully when data is missing"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)

        with patch.object(gen, '_aggregate_month_data') as mock_agg:
            mock_agg.return_value = {
                'summary_data': {},
                'analytics_data': {},
                'month': month
            }

            # Should not raise exception
            results = gen.generate_monthly_report(month, ['pdf'])
            assert isinstance(results, dict)


class TestQuarterlyReportGeneration:
    """Test quarterly report generation"""

    def test_quarterly_report_aggregates_three_months(self):
        """Should aggregate data from 3 months for quarterly report"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        with patch.object(gen, '_aggregate_month_data') as mock_agg:
            mock_agg.return_value = {
                'summary_data': {'summary': 'Month summary'},
                'analytics_data': {},
                'month': date.today()
            }

            with patch.object(gen, 'pdf_exporter') as mock_pdf:
                mock_pdf.quarterly_report = Mock(return_value=b'PDF')

                result = gen.generate_quarterly_report('Q2', 2026)

                assert result is not None
                assert mock_agg.call_count == 3  # Called for 3 months

    def test_quarterly_report_invalid_quarter(self):
        """Should reject invalid quarter identifiers"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        result = gen.generate_quarterly_report('Q5', 2026)  # Invalid

        assert result is None


class TestMultiFormatExport:
    """Test multi-format export capabilities"""

    def test_generates_pdf_format(self):
        """Should generate PDF format when requested"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)

        with patch.object(gen, '_aggregate_month_data'):
            with patch.object(gen, 'pdf_exporter') as mock_pdf:
                mock_pdf.monthly_report = Mock(return_value=b'PDF bytes')

                results = gen.generate_monthly_report(month, ['pdf'])

                assert 'pdf' in results
                assert isinstance(results['pdf'], bytes)

    def test_generates_html_format(self):
        """Should generate HTML format when requested"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)

        with patch.object(gen, '_aggregate_month_data'):
            with patch.object(gen, 'pdf_exporter') as mock_pdf:
                mock_pdf.html_report = Mock(return_value='<html>Report</html>')

                results = gen.generate_monthly_report(month, ['html'])

                assert 'html' in results
                assert isinstance(results['html'], str)

    def test_generates_json_format(self):
        """Should generate JSON format with aggregated data"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)

        with patch.object(gen, '_aggregate_month_data') as mock_agg:
            mock_agg.return_value = {
                'summary_data': {'summary': 'Test'},
                'analytics_data': {'mood': {}},
                'month': month
            }

            results = gen.generate_monthly_report(month, ['json'])

            assert 'json' in results
            assert isinstance(results['json'], str)
            assert 'summary' in results['json']


class TestDataAggregation:
    """Test data aggregation from multiple sources"""

    def test_aggregates_summary_and_analytics_data(self):
        """Should combine summary_generator and dashboard_api data"""
        mock_api = Mock()
        mock_summary_gen = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=mock_summary_gen)

        month = datetime(2026, 5, 1)

        result = gen._aggregate_month_data(month)

        assert 'summary_data' in result
        assert 'analytics_data' in result
        assert 'month' in result

    def test_data_aggregation_handles_missing_sources(self):
        """Should handle gracefully when data sources are unavailable"""
        gen = ReportGenerator(dashboard_api=None, summary_generator=None)

        month = datetime(2026, 5, 1)

        result = gen._aggregate_month_data(month)

        assert result['summary_data'] == {}
        assert result['analytics_data'] == {}


class TestReportDelivery:
    """Test report delivery and scheduling"""

    def test_schedule_report_delivery_with_email(self):
        """Should deliver report via email when configured"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)
        formats = ['pdf']
        recipients = {'email': 'test@example.com'}

        with patch.object(gen, 'generate_monthly_report') as mock_gen:
            mock_gen.return_value = {'pdf': b'PDF bytes'}

            with patch.object(gen, '_send_report_email') as mock_email:
                mock_email.return_value = True

                result = gen.schedule_report_delivery(month, formats, recipients)

                assert result is True
                mock_email.assert_called_once()

    def test_schedule_report_delivery_handles_missing_pdf(self):
        """Should fail gracefully if PDF generation fails"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)
        formats = ['pdf']
        recipients = {'email': 'test@example.com'}

        with patch.object(gen, 'generate_monthly_report') as mock_gen:
            mock_gen.return_value = {'pdf': None}

            result = gen.schedule_report_delivery(month, formats, recipients)

            assert result is False


class TestErrorHandling:
    """Test error handling in report generation"""

    def test_monthly_report_catches_exceptions(self):
        """Should catch and log exceptions during generation"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        month = datetime(2026, 5, 1)

        with patch.object(gen, '_aggregate_month_data', side_effect=Exception("Data error")):
            results = gen.generate_monthly_report(month, ['pdf'])

            # Should return dict with None values on error
            assert isinstance(results, dict)
            assert all(v is None for v in results.values())

    def test_quarterly_report_catches_exceptions(self):
        """Should catch and log exceptions during quarterly report"""
        mock_api = Mock()
        gen = ReportGenerator(dashboard_api=mock_api, summary_generator=None)

        with patch.object(gen, '_aggregate_month_data', side_effect=Exception("Error")):
            result = gen.generate_quarterly_report('Q2', 2026)

            assert result is None
