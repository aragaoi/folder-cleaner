import sys
import os
from typing import List, Dict
from pathlib import Path
from .colors import Colors
from .scanner import FileScanner

# Import Unix-specific modules only on Unix systems
if os.name == 'posix':
    import tty
    import termios


class InteractiveSelector:
    """Interactive file selector with keyboard navigation"""
    
    def __init__(self, scanner: FileScanner):
        self.scanner = scanner
        self.selected_indices: set = set()
        self.cursor_position = 0
        self.files: List[Path] = []
        
    def _get_key(self) -> str:
        """Get a single keypress from stdin"""
        if os.name != 'posix':
            # Fallback for non-Unix systems
            return input("Press a key: ").strip() or ' '
        
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
            return ch
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    def _clear_screen(self):
        """Clear the terminal screen"""
        print("\033[2J\033[H", end="")
    
    def _move_cursor_up(self, lines: int = 1):
        """Move cursor up by specified number of lines"""
        print(f"\033[{lines}A", end="")
    
    def _move_cursor_down(self, lines: int = 1):
        """Move cursor down by specified number of lines"""
        print(f"\033[{lines}B", end="")
    
    def _display_header(self):
        """Display the selection header"""
        print(Colors.colored("Folder Cleaner - File Selection", Colors.HEADER))
        print(Colors.colored("=" * 80, Colors.OKBLUE))
        print(Colors.colored("Use ↑/↓ arrows to navigate, SPACE to select/deselect, ENTER to confirm", Colors.OKBLUE))
        print(Colors.colored("Press 'a' to select all, 'n' to select none, 'q' to quit", Colors.OKBLUE))
        print()
    
    def _display_file(self, index: int, file_path: Path, is_cursor: bool = False, is_selected: bool = False):
        """Display a single file with selection status"""
        info = self.scanner.get_file_info(file_path)
        
        # Cursor indicator
        cursor_indicator = "▶" if is_cursor else " "
        
        # Selection indicator
        if is_selected:
            selection_indicator = Colors.colored("☑", Colors.OKGREEN)
        else:
            selection_indicator = Colors.colored("☐", Colors.WARNING)
        
        # File information
        if 'error' in info:
            file_display = f"{Colors.colored(info['name'], Colors.FAIL)} {Colors.colored(f'(Error: {info['error']})', Colors.FAIL)}"
        else:
            size_str = self.scanner.format_file_size(info['size'])
            modified_str = info['modified'].strftime("%Y-%m-%d %H:%M")
            hidden_marker = f" {Colors.colored('[HIDDEN]', Colors.WARNING)}" if info['is_hidden'] else ""
            size_color = self.scanner.get_size_color(info['size'])
            
            # Show folder path for multi-folder mode
            folder_info = f" [{Colors.colored(str(file_path.parent), Colors.OKBLUE)}]" if len(self.files) > 1 else ""
            
            file_display = f"{Colors.colored(info['name'], Colors.BOLD)}{folder_info} {Colors.colored(f'({size_str})', size_color)}, {Colors.colored(modified_str, Colors.OKBLUE)}{hidden_marker}"
        
        # Highlight cursor line
        if is_cursor:
            print(f"{Colors.colored(f'{cursor_indicator}', Colors.OKCYAN)} {selection_indicator} {Colors.colored(f'{index+1:2d}.', Colors.OKCYAN)} {file_display}")
        else:
            print(f"{cursor_indicator} {selection_indicator} {Colors.colored(f'{index+1:2d}.', Colors.OKBLUE)} {file_display}")
    
    def _display_summary(self):
        """Display selection summary"""
        selected_count = len(self.selected_indices)
        total_count = len(self.files)
        
        print()
        print(Colors.colored("=" * 80, Colors.OKBLUE))
        print(f"{Colors.colored('Selected:', Colors.HEADER)} {Colors.colored(f'{selected_count}/{total_count}', Colors.OKGREEN)} files")
        
        if selected_count > 0:
            total_size = 0
            for idx in self.selected_indices:
                try:
                    total_size += self.files[idx].stat().st_size
                except OSError:
                    pass
            
            size_str = self.scanner.format_file_size(total_size)
            print(f"{Colors.colored('Total size:', Colors.HEADER)} {Colors.colored(size_str, Colors.OKGREEN)}")
    
    def _redraw_screen(self):
        """Redraw the entire selection screen"""
        self._clear_screen()
        self._display_header()
        
        # Display all files
        for i, file_path in enumerate(self.files):
            is_cursor = (i == self.cursor_position)
            is_selected = (i in self.selected_indices)
            self._display_file(i, file_path, is_cursor, is_selected)
        
        self._display_summary()
    
    def select_files(self, files: List[Path]) -> List[int]:
        """Interactive file selection"""
        if not files:
            return []
        
        self.files = files
        self.selected_indices = set()
        self.cursor_position = 0
        
        # Hide cursor
        print("\033[?25l", end="")
        
        try:
            self._redraw_screen()
            
            while True:
                key = self._get_key()
                
                if key == '\x1b':  # Escape sequence
                    next_key = self._get_key()
                    if next_key == '[':
                        arrow_key = self._get_key()
                        if arrow_key == 'A':  # Up arrow
                            if self.cursor_position > 0:
                                self.cursor_position -= 1
                                self._redraw_screen()
                        elif arrow_key == 'B':  # Down arrow
                            if self.cursor_position < len(self.files) - 1:
                                self.cursor_position += 1
                                self._redraw_screen()
                
                elif key == ' ':  # Spacebar
                    if self.cursor_position in self.selected_indices:
                        self.selected_indices.remove(self.cursor_position)
                    else:
                        self.selected_indices.add(self.cursor_position)
                    self._redraw_screen()
                
                elif key == 'a':  # Select all
                    self.selected_indices = set(range(len(self.files)))
                    self._redraw_screen()
                
                elif key == 'n':  # Select none
                    self.selected_indices = set()
                    self._redraw_screen()
                
                elif key == '\r' or key == '\n':  # Enter
                    break
                
                elif key == 'q':  # Quit
                    self.selected_indices = set()
                    break
        
        finally:
            # Show cursor
            print("\033[?25h", end="")
        
        return sorted(list(self.selected_indices))
