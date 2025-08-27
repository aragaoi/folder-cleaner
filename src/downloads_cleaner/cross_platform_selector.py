"""
Cross-platform interactive selector using simple-term-menu
"""

from typing import List, Dict, Optional
from simple_term_menu import TerminalMenu
from .colors import Colors


class CrossPlatformSelector:
    """Cross-platform interactive selector using simple-term-menu"""
    
    def select_items(self, items: List[Dict], multi_select: bool = True, title: str = "Select items") -> List[int]:
        """
        Interactive selection of items using simple-term-menu
        
        Args:
            items: List of dictionaries with 'name', 'description', and 'key' fields
            multi_select: Whether to allow multiple selections
            title: Title for the selection interface
            
        Returns:
            List of selected indices
        """
        if not items:
            return []
        
        # Prepare menu options (shorter for better display)
        menu_options = []
        for item in items:
            # Use just the name for cleaner display
            menu_options.append(item['name'])
        
        try:
            if multi_select:
                # Multi-selection menu
                terminal_menu = TerminalMenu(
                    menu_options,
                    title=title,
                    multi_select=True,
                    show_multi_select_hint=True,
                )
                
                menu_indices = terminal_menu.show()
                if menu_indices is None:
                    return []
                return sorted(menu_indices)
            else:
                # Single-selection menu
                terminal_menu = TerminalMenu(
                    menu_options,
                    title=title,
                    multi_select=False,
                )
                
                menu_index = terminal_menu.show()
                if menu_index is None:
                    return []
                return [menu_index]
                
        except Exception as e:
            # Fallback to text input if menu fails
            print(f"Menu failed: {e}")
            return self._text_fallback(items, multi_select)
    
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
    """Simplified cross-platform selector for basic use cases"""
    
    def __init__(self):
        self.selector = CrossPlatformSelector()
    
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
            # Fallback to simple text input if prompt_toolkit fails
            print(f"Interactive selection failed: {e}")
            print("Falling back to text input...")
            return self.selector._text_fallback(items, multi_select)
