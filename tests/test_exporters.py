"""Tests for Export Formatters

Tests for: DocxExporter, EmailExporter, JsonExporter, MinutesVaultExporter
"""

import pytest
import json
from pathlib import Path
from src.exporters import (
    DocxExporter,
    EmailExporter,
    JsonExporter,
    MinutesVaultExporter,
)


class TestDocxExporter:
    """Test DOCX export"""

    def test_docx_export_available(self):
        """Test DOCX exporter initialization"""
        exporter = DocxExporter()
        assert exporter is not None

    def test_export_weekly_report(self, tmp_path):
        """Test exporting weekly report to DOCX"""
        exporter = DocxExporter()
        
        if not exporter.available:
            pytest.skip("python-docx not installed")
        
        output_file = tmp_path / "weekly_report.docx"
        metrics = {
            "mood": {
                "average_mood": 7.5,
                "trend": "stable"
            },
            "themes": {
                "dominant_themes": ["Career", "Health"]
            }
        }
        
        result = exporter.export_weekly_report(
            "Great week ahead!",
            metrics,
            output_file
        )
        
        if exporter.available:
            assert result == output_file
            assert output_file.exists()

    def test_export_monthly_report(self, tmp_path):
        """Test exporting monthly report to DOCX"""
        exporter = DocxExporter()
        
        if not exporter.available:
            pytest.skip("python-docx not installed")
        
        output_file = tmp_path / "monthly_report.docx"
        insights = {
            "summary": "Good month overall",
            "weeks": [
                {"title": "Week 1", "content": "Week 1 summary"}
            ],
            "goals_summary": "2/3 goals completed",
            "learnings": ["Learned something", "Improved productivity"]
        }
        
        result = exporter.export_monthly_report(insights, output_file)
        
        if exporter.available:
            assert result == output_file


class TestEmailExporter:
    """Test email export"""

    def test_export_weekly_email(self):
        """Test exporting weekly insight as HTML email"""
        exporter = EmailExporter()
        metrics = {
            "mood": {
                "average_mood": 7.5,
                "trend": "improving"
            },
            "themes": {
                "dominant_themes": ["Career", "Learning"]
            }
        }
        
        html = exporter.export_weekly_email(
            "This week was productive",
            metrics
        )
        
        assert "<html>" in html
        assert "Weekly Insight Report" in html
        assert "7.5" in html
        assert "Career" in html
        assert "Learning" in html

    def test_email_contains_metrics(self):
        """Test email contains mood and theme data"""
        exporter = EmailExporter()
        metrics = {
            "mood": {
                "average_mood": 8,
                "trend": "stable"
            },
            "themes": {
                "dominant_themes": ["Health", "Wellness"]
            }
        }
        
        html = exporter.export_weekly_email("Good week", metrics)
        
        assert "8/10" in html or "8" in html
        assert "stable" in html
        assert "Health" in html


class TestJsonExporter:
    """Test JSON export"""

    def test_export_to_json(self, tmp_path):
        """Test exporting insights to JSON"""
        exporter = JsonExporter()
        output_file = tmp_path / "insights.json"
        
        insights = {
            "summary": "Great week",
            "patterns": ["Pattern 1", "Pattern 2"]
        }
        metrics = {
            "mood": {"average_mood": 7.5},
            "themes": {"dominant_themes": ["Career"]},
            "blockers": {"blockers": {}},
            "productivity": {"total_entries": 5}
        }
        
        result = exporter.export_to_json(insights, metrics, output_file)
        
        assert result == output_file
        assert output_file.exists()
        
        # Verify JSON is valid
        with open(output_file) as f:
            data = json.load(f)
        
        assert "generated_at" in data
        assert "metrics" in data
        assert "insights" in data

    def test_json_contains_all_data(self, tmp_path):
        """Test JSON contains all exported data"""
        exporter = JsonExporter()
        output_file = tmp_path / "test.json"
        
        insights = {"test": "value"}
        metrics = {
            "mood": {"average_mood": 7},
            "themes": {"dominant_themes": []},
            "blockers": {"blockers": {}},
            "productivity": {}
        }
        
        exporter.export_to_json(insights, metrics, output_file)
        
        with open(output_file) as f:
            data = json.load(f)
        
        assert data["insights"]["test"] == "value"
        assert data["metrics"]["mood"]["average_mood"] == 7


class TestMinutesVaultExporter:
    """Test vault markdown export"""

    def test_export_to_vault(self, tmp_path):
        """Test exporting to vault format"""
        exporter = MinutesVaultExporter()
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        
        insights = {
            "summary": "Great week",
            "patterns": ["Pattern 1"],
            "actions": ["Action 1"],
            "reflection": "Good reflection"
        }
        
        result = exporter.export_to_vault(insights, vault_path)
        
        assert result is not None
        assert result.exists()
        assert result.suffix == ".md"

    def test_vault_markdown_format(self, tmp_path):
        """Test vault export markdown format"""
        exporter = MinutesVaultExporter()
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        
        insights = {
            "summary": "Test summary",
            "patterns": ["Pattern 1", "Pattern 2"],
            "actions": ["Action A", "Action B"],
            "reflection": "Test reflection"
        }
        
        result = exporter.export_to_vault(insights, vault_path)
        content = result.read_text()
        
        assert "Weekly Insights" in content
        assert "Test summary" in content
        assert "Pattern 1" in content
        assert "Action A" in content
        assert "Auto-generated" in content

    def test_vault_export_creates_directory(self, tmp_path):
        """Test vault export creates necessary directories"""
        exporter = MinutesVaultExporter()
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        
        insights = {"summary": "Test"}
        
        result = exporter.export_to_vault(insights, vault_path)
        
        assert result.parent.exists()
        assert result.parent.name == "05-Insights"


class TestIntegration:
    """Integration tests for exporters"""

    def test_all_exporters_with_same_data(self, tmp_path):
        """Test exporting same data to multiple formats"""
        vault_path = tmp_path / "vault"
        vault_path.mkdir()
        
        insights = {
            "summary": "Integration test",
            "patterns": ["Pattern"],
            "actions": ["Action"],
            "reflection": "Reflection"
        }
        metrics = {
            "mood": {"average_mood": 7.5},
            "themes": {"dominant_themes": []},
            "blockers": {"blockers": {}},
            "productivity": {}
        }
        
        # JSON
        json_exporter = JsonExporter()
        json_file = tmp_path / "export.json"
        json_result = json_exporter.export_to_json(insights, metrics, json_file)
        assert json_result.exists()
        
        # Email
        email_exporter = EmailExporter()
        html = email_exporter.export_weekly_email("Test", metrics)
        assert "<html>" in html
        
        # Vault
        vault_exporter = MinutesVaultExporter()
        vault_result = vault_exporter.export_to_vault(insights, vault_path)
        assert vault_result.exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
