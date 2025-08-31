"""
Scheduler module for periodic folder cleaning operations.
"""

import time
import threading
import schedule
from pathlib import Path
from typing import Optional, Callable
from .cleaner import FolderCleaner
from .config import Config


class FolderCleanerScheduler:
    """Scheduler for periodic folder cleaning operations."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = Config(config_path)
        self.cleaner = FolderCleaner(config_path=config_path)
        self.running = False
        self.thread = None
        
    def schedule_daily(self, time_str: str = "09:00", auto_delete: bool = False):
        """Schedule daily cleaning at specified time."""
        if auto_delete:
            schedule.every().day.at(time_str).do(self._run_auto_clean)
        else:
            schedule.every().day.at(time_str).do(self._run_dry_run)
        print(f"📅 Scheduled daily cleaning at {time_str}")
    
    def schedule_weekly(self, day: str = "monday", time_str: str = "09:00", auto_delete: bool = False):
        """Schedule weekly cleaning on specified day and time."""
        if auto_delete:
            schedule.every().monday.at(time_str).do(self._run_auto_clean)
        else:
            schedule.every().monday.at(time_str).do(self._run_dry_run)
        print(f"📅 Scheduled weekly cleaning every {day} at {time_str}")
    
    def schedule_hourly(self, auto_delete: bool = False):
        """Schedule hourly cleaning."""
        if auto_delete:
            schedule.every().hour.do(self._run_auto_clean)
        else:
            schedule.every().hour.do(self._run_dry_run)
        print("📅 Scheduled hourly cleaning")
    
    def schedule_custom(self, interval_minutes: int, auto_delete: bool = False):
        """Schedule custom interval cleaning in minutes."""
        if auto_delete:
            schedule.every(interval_minutes).minutes.do(self._run_auto_clean)
        else:
            schedule.every(interval_minutes).minutes.do(self._run_dry_run)
        print(f"📅 Scheduled cleaning every {interval_minutes} minutes")
    
    def _run_dry_run(self):
        """Run dry run cleaning."""
        try:
            print(f"\n🕐 [{time.strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled dry run...")
            self.cleaner.run_dry_run()
        except Exception as e:
            print(f"❌ Error in scheduled dry run: {e}")
    
    def _run_auto_clean(self):
        """Run automatic cleaning."""
        try:
            print(f"\n🕐 [{time.strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled auto-clean...")
            self.cleaner.run_auto_delete()
        except Exception as e:
            print(f"❌ Error in scheduled auto-clean: {e}")
    
    def start(self):
        """Start the scheduler in a background thread."""
        if self.running:
            print("⚠️  Scheduler is already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        print("🚀 Scheduler started in background")
    
    def stop(self):
        """Stop the scheduler."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
        print("⏹️  Scheduler stopped")
    
    def _run_scheduler(self):
        """Main scheduler loop."""
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def show_schedule(self):
        """Display current schedule."""
        if not schedule.jobs:
            print("📅 No scheduled jobs")
            return
        
        print("📅 Current schedule:")
        for job in schedule.jobs:
            print(f"  - {job}")
    
    def clear_schedule(self):
        """Clear all scheduled jobs."""
        schedule.clear()
        print("🗑️  All scheduled jobs cleared")


def run_scheduler_daemon(config_path: Optional[str] = None, 
                        schedule_type: str = "daily",
                        time_str: str = "09:00",
                        auto_delete: bool = False):
    """Run the scheduler as a daemon process."""
    scheduler = FolderCleanerScheduler(config_path)
    
    if schedule_type == "daily":
        scheduler.schedule_daily(time_str, auto_delete)
    elif schedule_type == "weekly":
        scheduler.schedule_weekly("monday", time_str, auto_delete)
    elif schedule_type == "hourly":
        scheduler.schedule_hourly(auto_delete)
    elif schedule_type == "custom":
        try:
            interval = int(time_str)
            scheduler.schedule_custom(interval, auto_delete)
        except ValueError:
            print("❌ Invalid interval. Use number of minutes.")
            return
    
    scheduler.start()
    
    try:
        print("🔄 Scheduler running. Press Ctrl+C to stop...")
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        scheduler.stop()
        print("\n👋 Scheduler stopped")
