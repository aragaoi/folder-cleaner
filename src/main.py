#!/usr/bin/env python3
"""
Folder Cleaner - Sensitive File Detection and Cleanup

This script monitors folders for potentially sensitive files
and allows selective deletion with user confirmation.
"""

import sys
import argparse
from downloads_cleaner import FolderCleaner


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
