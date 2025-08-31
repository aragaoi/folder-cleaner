#!/usr/bin/env python3
"""
Folder Cleaner - Sensitive File Detection and Cleanup

This script monitors folders for potentially sensitive files
and allows selective deletion with user confirmation.
"""

import sys
import argparse
import time
from folder_cleaner import FolderCleaner, FolderCleanerScheduler, run_scheduler_daemon


def main():
    parser = argparse.ArgumentParser(description="Clean folders of sensitive files")
    parser.add_argument("--dry-run", action="store_true", help="Show files that would be deleted without actually deleting them")
    parser.add_argument("--auto-delete", action="store_true", help="Automatically delete all detected sensitive files")
    parser.add_argument("--folder", help="Custom folder path (overrides config)")
    parser.add_argument("--config", help="Custom config file path")
    parser.add_argument("--list-folders", action="store_true", help="List configured folders")
    parser.add_argument("--setup", action="store_true", help="Run initial setup to configure categories")
    parser.add_argument("--show-categories", action="store_true", help="Show currently configured categories")
    parser.add_argument("--edit-patterns", action="store_true", help="Edit category patterns interactively")
    parser.add_argument("--show-patterns", action="store_true", help="Show all category patterns")
    parser.add_argument("--schedule", choices=["daily", "weekly", "hourly", "custom"], help="Schedule periodic cleaning")
    parser.add_argument("--time", default="09:00", help="Time for daily/weekly schedules (HH:MM format, default: 09:00)")
    parser.add_argument("--interval", type=int, help="Interval in minutes for custom scheduling (required with --configure-schedule custom)")
    parser.add_argument("--auto-schedule", action="store_true", help="Enable auto-delete for scheduled runs")
    parser.add_argument("--daemon", action="store_true", help="Run scheduler as daemon process")
    parser.add_argument("--configure-schedule", choices=["daily", "weekly", "hourly", "custom"], 
                       help="Configure and save cleaning schedule")
    parser.add_argument("--show-schedule", action="store_true", help="Show current schedule configuration")
    
    args = parser.parse_args()
    
    cleaner = FolderCleaner(
        folder_path=args.folder,
        config_path=args.config
    )
    
    try:
        if args.setup:
            cleaner.setup.run_initial_setup()
        elif args.show_categories:
            cleaner.setup.show_current_categories()
        elif args.edit_patterns:
            cleaner.setup.edit_category_patterns()
        elif args.show_patterns:
            cleaner.setup.show_category_patterns()
        elif args.list_folders:
            folders = cleaner.config.get_folders()
            print("Configured folders:")
            for folder in folders:
                print(f"  - {folder}")
        elif args.configure_schedule:
            if args.configure_schedule == "custom" and not args.interval:
                print("❌ --interval required for custom scheduling")
                sys.exit(1)
            
            # For custom intervals, time is not relevant
            if args.configure_schedule == "custom":
                time_str = "N/A"
                interval = args.interval
            else:
                time_str = args.time
                interval = None
            
            # Configure and save the schedule
            cleaner.config.configure_schedule(
                schedule_type=args.configure_schedule,
                time=time_str,
                interval=interval or 60,
                auto_delete=args.auto_schedule
            )
            
            # Display appropriate message based on schedule type
            if args.configure_schedule == "custom":
                print(f"✅ Schedule configured: every {interval} minutes")
            elif args.configure_schedule == "hourly":
                print(f"✅ Schedule configured: every hour")
            else:
                print(f"✅ Schedule configured: {args.configure_schedule} at {args.time}")
            
            if args.auto_schedule:
                print("   Auto-delete: enabled")
            print("💡 Use --install-service to set up the background service")
        elif args.show_schedule:
            schedule_config = cleaner.config.get_schedule_config()
            print("📅 Current Schedule Configuration:")
            if schedule_config['enabled']:
                print(f"   Type: {schedule_config['type']}")
                if schedule_config['type'] == 'custom':
                    print(f"   Interval: every {schedule_config['interval']} minutes")
                elif schedule_config['type'] == 'hourly':
                    print(f"   Frequency: every hour")
                else:
                    print(f"   Time: {schedule_config['time']}")
                print(f"   Auto-delete: {'enabled' if schedule_config['auto_delete'] else 'disabled'}")
            else:
                print("   No schedule configured (using defaults)")
        elif args.schedule:
            if args.daemon:
                if args.schedule == "custom" and not args.interval:
                    print("❌ --interval required for custom scheduling")
                    sys.exit(1)
                time_str = str(args.interval) if args.schedule == "custom" else args.time
                run_scheduler_daemon(
                    config_path=args.config,
                    schedule_type=args.schedule,
                    time_str=time_str,
                    auto_delete=args.auto_schedule
                )
            else:
                scheduler = FolderCleanerScheduler(args.config)
                if args.schedule == "daily":
                    scheduler.schedule_daily(args.time, args.auto_schedule)
                elif args.schedule == "weekly":
                    scheduler.schedule_weekly("monday", args.time, args.auto_schedule)
                elif args.schedule == "hourly":
                    scheduler.schedule_hourly(args.auto_schedule)
                elif args.schedule == "custom":
                    if not args.interval:
                        print("❌ --interval required for custom scheduling")
                        sys.exit(1)
                    scheduler.schedule_custom(args.interval, args.auto_schedule)
                
                scheduler.show_schedule()
                print("\n🔄 Starting scheduler... Press Ctrl+C to stop")
                try:
                    scheduler.start()
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    scheduler.stop()
        elif args.dry_run:
            cleaner.run_dry_run()
        elif args.auto_delete:
            cleaner.run_auto_delete()
        else:
            cleaner.run_interactive()
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
