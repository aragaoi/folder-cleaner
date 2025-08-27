"""
File selector for UI compatibility
"""

from typing import List
from pathlib import Path
from .interactive_selector import InteractiveSelector
from .scanner import FileScanner


class FileSelector:
    """File selector that's compatible with the UI class"""
    
    def __init__(self, scanner: FileScanner):
        self.scanner = scanner
        self.selector = InteractiveSelector()
    
    def select_files(self, files: List[Path]) -> List[int]:
        """
        Select files using interactive interface
        
        Args:
            files: List of file paths to select from
            
        Returns:
            List of selected indices (0-based)
        """
        if not files:
            return []
        
        # Convert files to items for the selector
        items = []
        for i, file_path in enumerate(files):
            info = self.scanner.get_file_info(file_path)
            
            if 'error' in info:
                name = f"{file_path.name} (Error: {info['error']})"
                description = f"File with error: {info['error']}"
            else:
                size_str = self.scanner.format_file_size(info['size'])
                modified_str = info['modified'].strftime("%Y-%m-%d %H:%M")
                hidden_marker = " [HIDDEN]" if info['is_hidden'] else ""
                
                # Show folder path for multi-folder mode
                folder_info = f" [{file_path.parent}]" if len(files) > 1 else ""
                
                name = f"{file_path.name}{folder_info} ({size_str}), {modified_str}{hidden_marker}"
                description = f"File in {file_path.parent}"
            
            items.append({
                'name': name,
                'description': description,
                'key': str(file_path)
            })
        
        try:
            return self.selector.select_items(items, multi_select=True, title="Select files to delete")
        except Exception as e:
            # Fallback to text input
            print(f"Interactive selection failed: {e}")
            return self._text_fallback(files)
    
    def _text_fallback(self, files: List[Path]) -> List[int]:
        """Text-based fallback for file selection"""
        print("\nSelect files to delete:")
        print("Enter numbers separated by commas (e.g., 1,3,5):")
        
        try:
            selection = input("Selection: ").strip()
            if not selection:
                return []
            
            indices = [int(x.strip()) - 1 for x in selection.split(',')]
            return [i for i in indices if 0 <= i < len(files)]
        except (ValueError, IndexError):
            print("Invalid selection")
            return []
