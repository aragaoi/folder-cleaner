import sys
from pathlib import Path
from typing import List
from .colors import Colors
from .scanner import FileScanner
from .interactive_selector import InteractiveSelector


class UI:
    """User interface and display functionality"""
    
    def __init__(self, scanner: FileScanner):
        self.scanner = scanner
        self.interactive_selector = InteractiveSelector(scanner)

    def display_files(self, files: List[Path]) -> None:
        """Display list of sensitive files with details"""
        if not files:
            print(Colors.colored("No sensitive files found.", Colors.OKGREEN))
            return
        
        print(f"\n{Colors.colored(f'Found {len(files)} potentially sensitive files:', Colors.HEADER)}")
        print(Colors.colored("=" * 80, Colors.OKBLUE))
        
        for i, file_path in enumerate(files, 1):
            info = self.scanner.get_file_info(file_path)
            
            if 'error' in info:
                print(f"{Colors.colored(f'{i:2d}.', Colors.WARNING)} {Colors.colored(info['name'], Colors.FAIL)} {Colors.colored(f'(Error: {info['error']})', Colors.FAIL)}")
            else:
                size_str = self.scanner.format_file_size(info['size'])
                modified_str = info['modified'].strftime("%Y-%m-%d %H:%M")
                hidden_marker = f" {Colors.colored('[HIDDEN]', Colors.WARNING)}" if info['is_hidden'] else ""
                size_color = self.scanner.get_size_color(info['size'])
                
                # Show folder path for multi-folder mode
                folder_info = f" [{Colors.colored(str(file_path.parent), Colors.OKBLUE)}]" if len(files) > 1 else ""
                
                print(f"{Colors.colored(f'{i:2d}.', Colors.OKCYAN)} {Colors.colored(info['name'], Colors.BOLD)}{folder_info} {Colors.colored(f'({size_str})', size_color)}, {Colors.colored(modified_str, Colors.OKBLUE)}{hidden_marker}")

    def get_user_selection(self, files: List[Path]) -> List[int]:
        """Get user selection for files to delete using interactive interface"""
        if not files:
            return []
        
        try:
            # Use interactive selector
            selected_indices = self.interactive_selector.select_files(files)
            
            # Convert to 1-based indexing for compatibility
            return [i + 1 for i in selected_indices]
            
        except KeyboardInterrupt:
            print(f"\n{Colors.colored('Operation cancelled by user.', Colors.WARNING)}")
            sys.exit(0)
        except Exception as e:
            print(f"\n{Colors.colored(f'Error with interactive selection: {e}', Colors.FAIL)}")
            print(Colors.colored('Falling back to text-based selection...', Colors.WARNING))
            return self._get_text_selection(files)

    def _get_text_selection(self, files: List[Path]) -> List[int]:
        """Fallback text-based selection method"""
        print(f"\n{Colors.colored('Select files to delete:', Colors.HEADER)}")
        print(Colors.colored("Options:", Colors.OKBLUE))
        print(f"  {Colors.colored('•', Colors.OKCYAN)} Enter numbers separated by commas: {Colors.colored('1,3,5', Colors.OKGREEN)}")
        print(f"  {Colors.colored('•', Colors.OKCYAN)} Enter {Colors.colored('all', Colors.WARNING)} to select all files")
        print(f"  {Colors.colored('•', Colors.OKCYAN)} Enter {Colors.colored('none', Colors.OKGREEN)} to cancel")
        print(f"  {Colors.colored('•', Colors.OKCYAN)} Press {Colors.colored('Ctrl+C', Colors.FAIL)} to exit")
        
        while True:
            try:
                selection = input(f"\n{Colors.colored('Selection: ', Colors.BOLD)}").strip().lower()
                
                if selection == 'none':
                    print(Colors.colored("No files selected for deletion.", Colors.OKGREEN))
                    return []
                elif selection == 'all':
                    print(Colors.colored(f"Selected all {len(files)} files.", Colors.WARNING))
                    return list(range(1, len(files) + 1))
                elif not selection:
                    print(Colors.colored("Please enter a selection.", Colors.WARNING))
                    continue
                else:
                    indices = self._parse_selection(selection)
                    
                    # Validate indices
                    for idx in indices:
                        if idx < 1 or idx > len(files):
                            raise ValueError(f"Invalid index: {idx}")
                    
                    if indices:
                        print(Colors.colored(f"Selected {len(indices)} files: {', '.join(map(str, indices))}", Colors.OKGREEN))
                    return indices
                    
            except ValueError as e:
                print(Colors.colored(f"Invalid selection: {e}", Colors.FAIL))
                print(Colors.colored("Please try again.", Colors.WARNING))
                continue
            except KeyboardInterrupt:
                print(f"\n{Colors.colored('Operation cancelled by user.', Colors.WARNING)}")
                sys.exit(0)

    def _parse_selection(self, selection: str) -> List[int]:
        """Parse user selection string into list of indices"""
        indices = []
        for part in selection.split(','):
            part = part.strip()
            if '-' in part:
                # Handle ranges like "1-3"
                try:
                    start, end = map(int, part.split('-'))
                    if start > end:
                        start, end = end, start
                    indices.extend(range(start, end + 1))
                except ValueError:
                    raise ValueError(f"Invalid range: {part}")
            else:
                indices.append(int(part))
        
        # Remove duplicates and sort
        return sorted(list(set(indices)))

    def display_deletion_summary(self, files: List[Path], indices: List[int]) -> None:
        """Display summary of files to be deleted"""
        if not indices:
            print(Colors.colored("No files selected for deletion.", Colors.OKGREEN))
            return
        
        selected_files = [files[i-1] for i in indices]
        
        print(f"\n{Colors.colored(f'About to delete {len(selected_files)} files:', Colors.WARNING)}")
        total_size = 0
        for i, file_path in enumerate(selected_files, 1):
            try:
                size = file_path.stat().st_size
                total_size += size
                size_str = self.scanner.format_file_size(size)
                print(f"  {Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(file_path.name, Colors.BOLD)} {Colors.colored(f'({size_str})', Colors.WARNING)}")
            except OSError:
                print(f"  {Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(file_path.name, Colors.BOLD)} {Colors.colored('(size unknown)', Colors.FAIL)}")
        
        total_size_str = self.scanner.format_file_size(total_size)
        print(f"\n{Colors.colored(f'Total size to be freed: {total_size_str}', Colors.HEADER)}")

    def get_deletion_confirmation(self) -> bool:
        """Get user confirmation for deletion"""
        confirmation = input(f"\n{Colors.colored('Are you sure? (yes/no): ', Colors.BOLD)}").strip().lower()
        return confirmation in ['yes', 'y']

    def display_deletion_progress(self, files: List[Path], indices: List[int]) -> None:
        """Display deletion progress and results"""
        selected_files = [files[i-1] for i in indices]
        
        print(f"\n{Colors.colored('Deleting files...', Colors.OKBLUE)}")
        deleted_count = 0
        failed_count = 0
        
        for file_path in selected_files:
            try:
                if file_path.is_file():
                    file_path.unlink()
                elif file_path.is_dir():
                    import shutil
                    shutil.rmtree(file_path)
                print(f"{Colors.colored('✓', Colors.OKGREEN)} Deleted: {Colors.colored(file_path.name, Colors.OKGREEN)}")
                deleted_count += 1
            except Exception as e:
                print(f"{Colors.colored('✗', Colors.FAIL)} Error deleting {Colors.colored(file_path.name, Colors.FAIL)}: {Colors.colored(str(e), Colors.FAIL)}")
                failed_count += 1
        
        if deleted_count > 0:
            print(f"\n{Colors.colored(f'Successfully deleted {deleted_count} files.', Colors.OKGREEN)}")
        if failed_count > 0:
            print(f"{Colors.colored(f'Failed to delete {failed_count} files.', Colors.FAIL)}")

    def display_scan_progress(self, directory_path: Path) -> None:
        """Display scanning progress"""
        print(f"{Colors.colored('Scanning Downloads folder:', Colors.OKBLUE)} {Colors.colored(str(directory_path), Colors.BOLD)}")

    def display_error(self, message: str) -> None:
        """Display error message"""
        print(Colors.colored(message, Colors.FAIL))
