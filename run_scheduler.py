#!/usr/bin/env python3
"""
Personal Journaling System - Scheduler
Automates weekly reviews and monthly OKR generation
"""

import logging
import sys
from pathlib import Path

from src.main import PersonalJournalingSystem
from src.automations import SchedulerManager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    """Start the automation scheduler"""
    try:
        logger.info("Initializing Personal Journaling System...")
        system = PersonalJournalingSystem()

        logger.info("Initializing scheduler...")
        scheduler = SchedulerManager(system)

        if not scheduler.initialize():
            logger.error("Failed to initialize APScheduler")
            return False

        # Schedule weekly review: Sunday 8 PM
        scheduler.schedule_weekly_review(day_of_week=6, hour=20, minute=0)
        logger.info("Scheduled weekly review: Sunday 8 PM")

        # Schedule monthly OKR: 1st of month 9 AM
        scheduler.schedule_monthly_okr(day_of_month=1, hour=9, minute=0)
        logger.info("Scheduled monthly OKR: 1st of month 9 AM")

        logger.info("=" * 50)
        logger.info("Starting automation scheduler...")
        logger.info("  - Weekly review: Sunday 8 PM")
        logger.info("  - Monthly OKR: 1st of month 9 AM")
        logger.info("=" * 50)

        # Start the scheduler (blocking)
        scheduler.start()

        return True
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
        return True
    except Exception as e:
        logger.error(f"Scheduler failed: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
