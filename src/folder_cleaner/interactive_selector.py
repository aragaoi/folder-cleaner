"""
Simple Unix-native interactive selector
"""

import sys
import tty
import termios
from typing import List, Dict, Optional
from .colors import Colors


class InteractiveSelector:
    """Simple Unix-native interactive selector"""
    
    def select_items(self, items: List[Dict], multi_select: bool = True, title: str = "Select items") -> List[int]:
        """
        Interactive selection of items using native Unix terminal
        
        Args:
            items: List of dictionaries with 'name', 'description', and 'key' fields
            multi_select: Whether to allow multiple selections
            title: Title for the selection interface
            
        Returns:
            List of selected indices
        """
        if not items:
            return []
        
        selected_indices = set()
        cursor_position = 0
        
        def _get_key() -> str:
            """Get a single keypress from stdin"""
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                ch = sys.stdin.read(1)
                return ch
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        def _clear_screen():
            """Clear the terminal screen"""
            print("\033[2J\033[H", end="")
        
        def _display_items():
            """Display all items with selection status"""
            _clear_screen()
            print(Colors.colored(title, Colors.HEADER))
            print(Colors.colored("=" * 80, Colors.OKBLUE))
            
            if multi_select:
                print(Colors.colored("Use ↑/↓ arrows to navigate, SPACE to select/deselect, ENTER to confirm", Colors.OKBLUE))
                print(Colors.colored("Press 'a' to select all, 'n' to select none, 'q' to quit", Colors.OKBLUE))
            else:
                print(Colors.colored("Use ↑/↓ arrows to navigate, ENTER to select, 'q' to quit", Colors.OKBLUE))
            print()
            
            for i, item in enumerate(items):
                is_cursor = (i == cursor_position)
                is_selected = (i in selected_indices)
                
                cursor_indicator = "▶" if is_cursor else " "
                if multi_select:
                    selection_indicator = Colors.colored("☐", Colors.WARNING) if not is_selected else Colors.colored("☑", Colors.OKGREEN)
                else:
                    selection_indicator = Colors.colored("○", Colors.WARNING) if not is_selected else Colors.colored("●", Colors.OKGREEN)
                
                if is_cursor:
                    print(f"{Colors.colored(cursor_indicator, Colors.OKCYAN)} {selection_indicator} {Colors.colored(f'{i+1:2d}.', Colors.OKCYAN)} {Colors.colored(item['name'], Colors.BOLD)}")
                    print(f"    {Colors.colored(item['description'], Colors.OKBLUE)}")
                else:
                    print(f"{cursor_indicator} {selection_indicator} {Colors.colored(f'{i+1:2d}.', Colors.OKBLUE)} {Colors.colored(item['name'], Colors.BOLD)}")
                    print(f"    {Colors.colored(item['description'], Colors.OKBLUE)}")
                print()
            
            print(Colors.colored("=" * 80, Colors.OKBLUE))
            if multi_select:
                print(f"{Colors.colored('Selected:', Colors.HEADER)} {Colors.colored(f'{len(selected_indices)}/{len(items)}', Colors.OKGREEN)} items")
            else:
                if selected_indices:
                    selected_item = items[list(selected_indices)[0]]
                    print(f"{Colors.colored('Selected:', Colors.HEADER)} {Colors.colored(selected_item['name'], Colors.OKGREEN)}")
                else:
                    print(f"{Colors.colored('Selected:', Colors.HEADER)} {Colors.colored('None', Colors.WARNING)}")
        
        # Hide cursor
        print("\033[?25l", end="")
        
        try:
            _display_items()
            
            while True:
                key = _get_key()
                
                if key == '\x1b':  # Escape sequence
                    next_key = _get_key()
                    if next_key == '[':
                        arrow_key = _get_key()
                        if arrow_key == 'A':  # Up arrow
                            if cursor_position > 0:
                                cursor_position -= 1
                                _display_items()
                        elif arrow_key == 'B':  # Down arrow
                            if cursor_position < len(items) - 1:
                                cursor_position += 1
                                _display_items()
                
                elif key == ' ':  # Spacebar (multi-select only)
                    if multi_select:
                        if cursor_position in selected_indices:
                            selected_indices.remove(cursor_position)
                        else:
                            selected_indices.add(cursor_position)
                        _display_items()
                
                elif key == 'a':  # Select all (multi-select only)
                    if multi_select:
                        selected_indices = set(range(len(items)))
                        _display_items()
                
                elif key == 'n':  # Select none (multi-select only)
                    if multi_select:
                        selected_indices = set()
                        _display_items()
                
                elif key == '\r' or key == '\n':  # Enter
                    if not multi_select and not selected_indices:
                        # For single-select, select the current item if nothing is selected
                        selected_indices.add(cursor_position)
                    break
                
                elif key == 'q':  # Quit
                    selected_indices = set()
                    break
        
        finally:
            # Show cursor
            print("\033[?25h", end="")
        
        return sorted(list(selected_indices))
    
    def _text_fallback(self, items: List[Dict], multi_select: bool) -> List[int]:
        """Text-based fallback for selection"""
        print(f"\n{Colors.colored('Available options:', Colors.HEADER)}")
        for i, item in enumerate(items, 1):
            print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(item['name'], Colors.BOLD)}")
            print(f"   {Colors.colored(item['description'], Colors.OKBLUE)}")
        
        if multi_select:
            print(f"\n{Colors.colored('Enter numbers separated by commas (e.g., 1,3,5):', Colors.HEADER)}")
            try:
                selection = input(f"{Colors.colored('Selection: ', Colors.BOLD)}").strip()
                if not selection:
                    return []
                
                indices = [int(x.strip()) - 1 for x in selection.split(',')]
                return [i for i in indices if 0 <= i < len(items)]
            except (ValueError, IndexError):
                print(Colors.colored("Invalid selection", Colors.FAIL))
                return []
        else:
            print(f"\n{Colors.colored('Enter the number of your choice:', Colors.HEADER)}")
            try:
                choice = int(input(f"{Colors.colored('Choice: ', Colors.BOLD)}")) - 1
                if 0 <= choice < len(items):
                    return [choice]
                else:
                    print(Colors.colored("Invalid choice", Colors.FAIL))
                    return []
            except ValueError:
                print(Colors.colored("Invalid choice", Colors.FAIL))
                return []
    
    def select_files(self, files: List[Dict]) -> List[int]:
        """
        Alias for select_items to maintain compatibility with existing code
        """
        return self.select_items(files, multi_select=True, title="Select files")


class SimpleSelector:
    """Simplified Unix-native selector for basic use cases"""
    
    def __init__(self):
        self.selector = InteractiveSelector()
    
    def select_files(self, items: List[Dict], multi_select: bool = True) -> List[int]:
        """
        Simple selection interface
        
        Args:
            items: List of dictionaries with 'name', 'description', and 'key' fields
            multi_select: Whether to allow multiple selections
            
        Returns:
            List of selected indices
        """
        try:
            return self.selector.select_items(items, multi_select=multi_select)
        except Exception as e:
            # Fallback to simple text input if interactive selection fails
            print(f"Interactive selection failed: {e}")
            print("Falling back to text input...")
            return self.selector._text_fallback(items, multi_select)
