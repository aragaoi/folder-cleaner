import os
from pathlib import Path
from typing import List
from .config import Config
from .scanner import FileScanner
from .ui import UI
from .colors import Colors
from .setup import Setup


class FolderCleaner:
    """Main Folder Cleaner application"""
    
    def __init__(self, folder_path: str = None, config_path: str = None):
        self.single_folder = folder_path
        self.config = Config(config_path)
        self.scanner = FileScanner(self.config)
        self.ui = UI(self.scanner)
        self.setup = Setup(self.config)

    def scan_folders(self) -> List[Path]:
        """Scan all configured folders for sensitive files"""
        all_files = []
        
        if self.single_folder:
            # Single folder mode
            folder_path = Path(self.single_folder)
            if not folder_path.exists():
                self.ui.display_error(f"Folder not found: {folder_path}")
                return []
            
            self.ui.display_scan_progress(folder_path)
            files = self.scanner.scan_directory(folder_path)
            all_files.extend(files)
        else:
            # Multi-folder mode
            folders = self.config.get_folders()
            for folder_path_str in folders:
                folder_path = Path(folder_path_str)
                if folder_path.exists():
                    try:
                        self.ui.display_scan_progress(folder_path)
                        files = self.scanner.scan_directory(folder_path)
                        all_files.extend(files)
                    except PermissionError:
                        self.ui.display_error(f"Permission denied accessing: {folder_path}")
                    except Exception as e:
                        self.ui.display_error(f"Error scanning {folder_path}: {e}")
                else:
                    self.ui.display_error(f"Folder not found: {folder_path}")
        
        return all_files

    def run_interactive(self) -> None:
        """Run the cleaner in interactive mode"""
        print(Colors.colored("Folder Cleaner - Sensitive File Detection", Colors.HEADER))
        print(Colors.colored("=" * 50, Colors.OKBLUE))
        
        # Check if this is first run
        if not self.config.config_path.exists():
            print(Colors.colored("First time setup detected!", Colors.WARNING))
            self.setup.run_initial_setup()
        
        # Show current categories
        self.setup.show_current_categories()
        
        files = self.scan_folders()
        self.ui.display_files(files)
        
        if files:
            indices = self.ui.get_user_selection(files)
            if indices:
                self.ui.display_deletion_summary(files, indices)
                if self.ui.get_deletion_confirmation():
                    self.ui.display_deletion_progress(files, indices)
                else:
                    print(Colors.colored("Deletion cancelled.", Colors.OKGREEN))
        else:
            print(Colors.colored("No sensitive files found to clean up.", Colors.OKGREEN))

    def run_dry_run(self) -> None:
        """Run the cleaner in dry-run mode - show files without deleting"""
        # Check if this is first run
        if not self.config.config_path.exists():
            print(Colors.colored("First time setup detected!", Colors.WARNING))
            self.setup.run_initial_setup()
        
        # Show current categories
        self.setup.show_current_categories()
        
        files = self.scan_folders()
        
        if files:
            print(f"{Colors.colored(f'Found {len(files)} sensitive files', Colors.HEADER)} {Colors.colored('(DRY RUN - no files will be deleted):', Colors.WARNING)}")
            for file_path in files:
                info = self.scanner.get_file_info(file_path)
                if 'error' in info:
                    print(f"  {Colors.colored('-', Colors.OKCYAN)} {Colors.colored(file_path.name, Colors.FAIL)} {Colors.colored(f'(Error: {info['error']})', Colors.FAIL)}")
                else:
                    size_str = self.scanner.format_file_size(info['size'])
                    modified_str = info['modified'].strftime("%Y-%m-%d %H:%M")
                    hidden_marker = f" {Colors.colored('[HIDDEN]', Colors.WARNING)}" if info['is_hidden'] else ""
                    size_color = self.scanner.get_size_color(info['size'])
                    
                    print(f"  {Colors.colored('-', Colors.OKCYAN)} {Colors.colored(file_path.name, Colors.BOLD)} {Colors.colored(f'({size_str})', size_color)}, {Colors.colored(modified_str, Colors.OKBLUE)}{hidden_marker}")
            print(f"\n{Colors.colored('Run without --dry-run to interactively select files for deletion', Colors.OKBLUE)}")
        else:
            print(Colors.colored("No sensitive files found.", Colors.OKGREEN))

    def run_auto_delete(self) -> None:
        """Run the cleaner in auto-delete mode - delete all found files"""
        # Check if this is first run
        if not self.config.config_path.exists():
            print(Colors.colored("First time setup detected!", Colors.WARNING))
            self.setup.run_initial_setup()
        
        # Show current categories
        self.setup.show_current_categories()
        
        files = self.scan_folders()
        
        if files:
            print(f"{Colors.colored(f'Found {len(files)} sensitive files:', Colors.HEADER)}")
            for file_path in files:
                info = self.scanner.get_file_info(file_path)
                if 'error' in info:
                    print(f"  {Colors.colored('-', Colors.OKCYAN)} {Colors.colored(file_path.name, Colors.FAIL)} {Colors.colored(f'(Error: {info['error']})', Colors.FAIL)}")
                else:
                    size_str = self.scanner.format_file_size(info['size'])
                    modified_str = info['modified'].strftime("%Y-%m-%d %H:%M")
                    hidden_marker = f" {Colors.colored('[HIDDEN]', Colors.WARNING)}" if info['is_hidden'] else ""
                    size_color = self.scanner.get_size_color(info['size'])
                    
                    print(f"  {Colors.colored('-', Colors.OKCYAN)} {Colors.colored(file_path.name, Colors.BOLD)} {Colors.colored(f'({size_str})', size_color)}, {Colors.colored(modified_str, Colors.OKBLUE)}{hidden_marker}")
            
            print(f"\n{Colors.colored('Auto-delete mode: All files will be deleted', Colors.WARNING)}")
            self.ui.display_deletion_progress(files, list(range(1, len(files) + 1)))
        else:
            print(Colors.colored("No sensitive files found.", Colors.OKGREEN))
