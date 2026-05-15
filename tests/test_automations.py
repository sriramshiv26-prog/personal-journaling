"""Tests for Automation Workflows

Tests for: WeeklyAutoAggregator, MonthlyOKRAutomation
"""

import pytest
from pathlib import Path
from datetime import datetime, timedelta
from src.automations import WeeklyAutoAggregator, MonthlyOKRAutomation


@pytest.fixture
def temp_vault(tmp_path):
    """Create a temporary vault structure for testing"""
    vault = tmp_path / "test_vault"
    vault.mkdir()
    
    daily_notes = vault / "00-Daily Notes"
    daily_notes.mkdir()
    
    planning = vault / "03-Planning" / "Weekly"
    planning.mkdir(parents=True)
    
    goals_file = vault / "Goals.md"
    goals_file.write_text("""# Goals

## Q2 2026

- [ ] Complete project X
- [ ] Learn new skill
- [x] Finish training
""")
    
    return vault


class TestWeeklyAutoAggregator:
    """Test weekly review auto-generation"""

    def test_auto_generate_weekly_review(self, temp_vault):
        """Test generating weekly review from daily notes"""
        daily_notes = temp_vault / "00-Daily Notes"
        
        today = datetime.now()
        for i in range(7):
            date = (today - timedelta(days=6-i)).strftime("%Y-%m-%d")
            note = daily_notes / f"{date}.md"
            note.write_text(f"""# {date}

## Highlights
- Completed task A
- Finished meeting with team

## Blockers
- Too many interruptions
- Need more focus time

## Action Items
- [ ] Follow up on task
- [x] Send email
""")
        
        aggregator = WeeklyAutoAggregator()
        review = aggregator.auto_generate_weekly_review(temp_vault)
        
        assert "What Went Well" in review
        assert "Key Challenges" in review
        assert "Action Items" in review
        assert len(review) > 0

    def test_aggregate_highlights(self, temp_vault):
        """Test highlight aggregation"""
        daily_notes = temp_vault / "00-Daily Notes"
        daily_notes.mkdir(exist_ok=True)
        
        note = daily_notes / "2026-05-13.md"
        note.write_text("""# Daily Note

## Highlights
- Great meeting with team
- Finished project ahead of schedule
- Positive feedback from boss
""")
        
        aggregator = WeeklyAutoAggregator()
        highlights = aggregator._aggregate_daily_highlights([{
            "text": note.read_text(),
            "date": "2026-05-13"
        }])
        
        assert len(highlights) > 0

    def test_aggregate_blockers(self, temp_vault):
        """Test blocker aggregation"""
        daily_notes = temp_vault / "00-Daily Notes"
        daily_notes.mkdir(exist_ok=True)

        note = daily_notes / "2026-05-13.md"
        note.write_text("""# Daily Note

## Blockers
- Blocker: Too many meetings today
- Challenge: Couldn't focus on deep work
""")

        aggregator = WeeklyAutoAggregator()
        blockers = aggregator._aggregate_daily_blockers([{
            "text": note.read_text(),
            "date": "2026-05-13"
        }])

        assert len(blockers) > 0

    def test_extract_action_items(self, temp_vault):
        """Test action item extraction"""
        entry_text = """# Daily Note

- [ ] Task 1
- [x] Task 2
- [ ] Task 3
"""
        
        aggregator = WeeklyAutoAggregator()
        items = aggregator._get_action_items([{
            "text": entry_text,
            "date": "2026-05-13"
        }])
        
        assert len(items) >= 3
        assert any(not item["done"] for item in items)
        assert any(item["done"] for item in items)

    def test_no_entries(self, temp_vault):
        """Test handling when no entries exist"""
        aggregator = WeeklyAutoAggregator()
        review = aggregator.auto_generate_weekly_review(temp_vault)
        
        assert isinstance(review, str)


class TestMonthlyOKRAutomation:
    """Test monthly OKR auto-generation"""

    def test_auto_generate_monthly_okr(self, temp_vault):
        """Test generating monthly OKR review"""
        automation = MonthlyOKRAutomation()
        okr = automation.auto_generate_monthly_okr(temp_vault)
        
        assert "Goal Status" in okr or "goals" in okr.lower()
        assert len(okr) > 0

    def test_get_monthly_goals(self, temp_vault):
        """Test extracting active goals"""
        automation = MonthlyOKRAutomation()
        goals = automation._get_monthly_goals(temp_vault)
        
        assert len(goals) > 0
        assert any("project" in goal.lower() for goal in goals)

    def test_get_completed_goals(self, temp_vault):
        """Test extracting completed goals"""
        automation = MonthlyOKRAutomation()
        completed = automation._get_completed_goals(temp_vault)
        
        assert len(completed) > 0
        assert any("training" in goal.lower() for goal in completed)

    def test_get_total_goals(self, temp_vault):
        """Test counting total goals"""
        automation = MonthlyOKRAutomation()
        total = automation._get_total_goals(temp_vault)
        
        assert total >= 3

    def test_format_monthly_okr(self):
        """Test OKR formatting"""
        automation = MonthlyOKRAutomation()
        formatted = automation._format_monthly_okr(
            datetime.now(),
            active_goals=["Goal 1", "Goal 2"],
            completed_goals=["Goal 3"],
            total_goals=3,
            weekly_reviews=["Summary 1", "Summary 2", "Summary 3", "Summary 4"]
        )
        
        assert "Monthly OKR Review" in formatted
        assert "Goal Status" in formatted


class TestIntegration:
    """Integration tests for automation workflows"""

    def test_weekly_then_monthly(self, temp_vault):
        """Test combined weekly and monthly workflow"""
        daily_notes = temp_vault / "00-Daily Notes"
        
        today = datetime.now()
        for i in range(7):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            note = daily_notes / f"{date}.md"
            note.write_text(f"# {date}\nDaily entry with content\n\nHighlight: Good work\nBlocker: Meetings")
        
        aggregator = WeeklyAutoAggregator()
        weekly = aggregator.auto_generate_weekly_review(temp_vault)
        
        okr_automation = MonthlyOKRAutomation()
        monthly = okr_automation.auto_generate_monthly_okr(temp_vault)
        
        assert len(weekly) > 0
        assert len(monthly) > 0
        assert "Weekly" in weekly or "week" in weekly.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
