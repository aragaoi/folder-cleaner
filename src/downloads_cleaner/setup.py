import os
import sys
import tty
import termios
from pathlib import Path
from typing import Dict, List, Set
from .colors import Colors
from .config import Config


class Setup:
    """Interactive setup and configuration management"""
    
    # Predefined categories of sensitive files
    SENSITIVE_CATEGORIES = {
        "security": {
            "name": "Security & Authentication Files",
            "description": "Private keys, certificates, tokens, and authentication files",
            "extensions": {'.key', '.pem', '.p12', '.pfx', '.crt', '.cer', '.der', '.p7b', '.p7c', '.keystore', '.jks', '.p8', '.mobileprovision'},
            "patterns": ['password', 'secret', 'private', 'key', 'token', 'credential', 'auth', 'authentication', 'login', 'signin', 'signup', 'private_', 'secret_', 'password_']
        },
        "environment": {
            "name": "Environment & Configuration Files",
            "description": "Environment variables, config files, and settings",
            "extensions": {'.env', '.env.local', '.env.production', '.env.staging', '.config', '.conf', '.ini', '.cfg', '.properties', '.secret', '.credentials', '.auth', '.token'},
            "patterns": ['config', 'setting', 'conf', 'ini', 'cfg', 'env', 'environment', 'local', 'dev_', 'prod_', 'staging_', 'test_']
        },
        "logs": {
            "name": "Log Files",
            "description": "Log files that might contain sensitive information",
            "extensions": {'.log', '.logs'},
            "patterns": ['log', 'debug', 'error', 'trace', 'temp', 'cache']
        },
        "databases": {
            "name": "Database Files",
            "description": "Database files and data exports",
            "extensions": {'.sql', '.db', '.sqlite', '.sqlite3', '.mdb', '.accdb'},
            "patterns": ['database', 'db_', 'sql_', 'data_', 'backup', 'dump', 'export', 'import']
        },
        "documents": {
            "name": "Sensitive Documents",
            "description": "terns sinig s, contracts, agreements, and personal documents",
            "extensions": {'.doc', '.docx', '.pdf', '.txt'},
            "patterns": ['resume', 'cv', 'contract', 'agreement', 'invoice', 'receipt', 'statement', 'report', 'audit', 'tax']
        },
        "financial": {
            "name": "Financial Documents",
            "description": "Bank statements, payment info, and financial records",
            "extensions": {'.csv', '.xlsx', '.xls', '.ods'},
            "patterns": ['bank', 'credit', 'debit', 'account', 'payment', 'social', 'security', 'ssn', 'passport', 'license']
        },
        "archives": {
            "name": "Archive Files",
            "description": "Compressed files that might contain sensitive data",
            "extensions": {'.zip', '.rar', '.7z', '.tar', '.gz', '.bz2'},
            "patterns": ['backup', 'dump', 'export', 'import']
        },
        "executables": {
            "name": "Executable Files",
            "description": "Installers and executable files",
            "extensions": {'.exe', '.dmg', '.pkg', '.deb', '.rpm', '.msi', '.sh', '.bat', '.cmd', '.ps1'},
            "patterns": ['installer', 'setup', 'update']
        },
        "config_files": {
            "name": "Configuration Files",
            "description": "JSON, XML, YAML configuration files",
            "extensions": {'.json', '.xml', '.yaml', '.yml', '.toml'},
            "patterns": ['config', 'setting', 'conf', 'ini', 'cfg']
        }
    }

    def __init__(self, config: Config):
        self.config = config

    def run_initial_setup(self) -> None:
        """Run initial setup to configure sensitive file categories"""
        print(Colors.colored("Folder Cleaner - Initial Setup", Colors.HEADER))
        print(Colors.colored("=" * 50, Colors.OKBLUE))
        print("This setup will help you configure which types of files should be considered sensitive.")
        print("You can change these settings later by editing the config file.\n")

        # Show available categories
        print(Colors.colored("Available Categories:", Colors.HEADER))
        for i, (key, category) in enumerate(self.SENSITIVE_CATEGORIES.items(), 1):
            print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(category['name'], Colors.BOLD)}")
            print(f"   {Colors.colored(category['description'], Colors.OKBLUE)}")
            print()

        # Get user selections
        selected_categories = self._get_category_selections()
        
        # Apply selected categories
        self._apply_categories(selected_categories)
        
        # Configure folders
        self._configure_folders()
        
        print(Colors.colored("\nSetup complete!", Colors.OKGREEN))
        print(f"Configuration saved to: {Colors.colored(str(self.config.config_path), Colors.OKBLUE)}")
        print("You can run the cleaner now or modify the config file later.")

    def _get_category_selections(self) -> List[str]:
        """Get user selections for sensitive file categories using interactive selector"""
        print(Colors.colored("Select categories to monitor:", Colors.HEADER))
        print(Colors.colored("Use arrow keys to navigate, SPACE to select/deselect, ENTER to confirm", Colors.OKBLUE))
        
        # Prepare items for interactive selection
        items = []
        category_keys = list(self.SENSITIVE_CATEGORIES.keys())
        
        for key in category_keys:
            category = self.SENSITIVE_CATEGORIES[key]
            items.append({
                'name': category['name'],
                'description': category['description'],
                'key': key
            })
        
        try:
            selected_indices = self._interactive_select(items)
            selected_categories = [category_keys[i] for i in selected_indices]
            
            if selected_categories:
                print(f"\n{Colors.colored('Selected categories:', Colors.OKGREEN)}")
                for cat_key in selected_categories:
                    cat = self.SENSITIVE_CATEGORIES[cat_key]
                    print(f"  • {Colors.colored(cat['name'], Colors.OKBLUE)}")
            else:
                print(Colors.colored("No categories selected.", Colors.WARNING))
            
            return selected_categories
            
        except Exception as e:
            print(Colors.colored(f"Interactive selection failed: {e}", Colors.FAIL))
            print(Colors.colored("Falling back to text-based selection...", Colors.WARNING))
            return self._get_category_selections_fallback()

    def _interactive_select(self, items: List[Dict], multi_select: bool = True) -> List[int]:
        """Simple interactive selection for setup items"""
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
            print(Colors.colored("Select items:", Colors.HEADER))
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
                    selection_indicator = Colors.colored("☑", Colors.OKGREEN) if is_selected else Colors.colored("☐", Colors.WARNING)
                else:
                    selection_indicator = Colors.colored("●", Colors.OKGREEN) if is_selected else Colors.colored("○", Colors.WARNING)
                
                if is_cursor:
                    print(f"{Colors.colored(cursor_indicator, Colors.OKCYAN)} {selection_indicator} {Colors.colored(f'{i+1:2d}.', Colors.OKCYAN)} {Colors.colored(item['name'], Colors.BOLD)}")
                    print(f"    {Colors.colored(item['description'], Colors.OKBLUE)}")
                else:
                    print(f"{cursor_indicator} {selection_indicator} {Colors.colored(f'{i+1:2d}.', Colors.OKBLUE)} {Colors.colored(item['name'], Colors.BOLD)}")
                    print(f"    {Colors.colored(item['description'], Colors.OKBLUE)}")
                print()
            
            print(Colors.colored("=" * 80, Colors.OKBLUE))
            print(f"{Colors.colored('Selected:', Colors.HEADER)} {Colors.colored(f'{len(selected_indices)}/{len(items)}', Colors.OKGREEN)} items")
        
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

    def _get_category_selections_fallback(self) -> List[str]:
        """Fallback method for category selection using text input"""
        print(Colors.colored("Select categories to monitor (comma-separated numbers, 'all', or 'none'):", Colors.HEADER))
        print(Colors.colored("Examples: 1,3,5  or  all  or  none", Colors.OKBLUE))
        
        while True:
            try:
                selection = input(f"\n{Colors.colored('Selection: ', Colors.BOLD)}").strip().lower()
                
                if selection == 'none':
                    return []
                elif selection == 'all':
                    return list(self.SENSITIVE_CATEGORIES.keys())
                else:
                    # Parse comma-separated numbers
                    indices = [int(x.strip()) for x in selection.split(',')]
                    category_keys = list(self.SENSITIVE_CATEGORIES.keys())
                    
                    # Validate indices
                    for idx in indices:
                        if idx < 1 or idx > len(category_keys):
                            raise ValueError(f"Invalid index: {idx}")
                    
                    selected = [category_keys[i-1] for i in indices]
                    
                    # Show selected categories
                    print(f"\n{Colors.colored('Selected categories:', Colors.OKGREEN)}")
                    for cat_key in selected:
                        cat = self.SENSITIVE_CATEGORIES[cat_key]
                        print(f"  • {Colors.colored(cat['name'], Colors.OKBLUE)}")
                    
                    return selected
                    
            except ValueError as e:
                print(Colors.colored(f"Invalid selection: {e}", Colors.FAIL))
                print(Colors.colored("Please try again.", Colors.WARNING))
                continue

    def _apply_categories(self, selected_categories: List[str]) -> None:
        """Apply selected categories to configuration"""
        print(f"\n{Colors.colored('Applying selected categories...', Colors.OKBLUE)}")
        
        # Clear existing patterns
        self.config.sensitive_extensions.clear()
        self.config.sensitive_patterns.clear()
        self.config.category_patterns.clear()
        
        # Add selected categories
        for cat_key in selected_categories:
            category = self.SENSITIVE_CATEGORIES[cat_key]
            self.config.sensitive_extensions.update(category['extensions'])
            self.config.sensitive_patterns.extend(category['patterns'])
            # Store category patterns for future customization
            self.config.category_patterns[cat_key] = category['patterns'].copy()
        
        # Remove duplicates
        self.config.sensitive_patterns = list(set(self.config.sensitive_patterns))
        
        # Save configuration
        self.config.save_config()

    def _configure_folders(self) -> None:
        """Configure which folders to monitor using interactive selection"""
        print(f"\n{Colors.colored('Configure folders to monitor:', Colors.HEADER)}")
        print(Colors.colored("Use arrow keys to navigate, ENTER to select", Colors.OKBLUE))
        
        # Prepare folder options for selection
        folder_options = [
            {
                'name': 'Use default folders',
                'description': 'Downloads, Desktop, Documents',
                'key': 'default'
            },
            {
                'name': 'Custom folder configuration',
                'description': 'Select specific folders to monitor',
                'key': 'custom'
            }
        ]
        
        try:
            selected_indices = self._interactive_select(folder_options, multi_select=False)
            if not selected_indices:
                print(Colors.colored("No option selected, using default folders.", Colors.WARNING))
                self.config.folders = [
                    os.path.expanduser("~/Downloads"),
                    os.path.expanduser("~/Desktop"),
                    os.path.expanduser("~/Documents")
                ]
                return
            
            choice = folder_options[selected_indices[0]]['key']
            
            if choice == 'default':
                # Use default folders
                self.config.folders = [
                    os.path.expanduser("~/Downloads"),
                    os.path.expanduser("~/Desktop"),
                    os.path.expanduser("~/Documents")
                ]
                print(Colors.colored("Using default folders: Downloads, Desktop, Documents", Colors.OKGREEN))
            elif choice == 'custom':
                # Custom folder configuration
                self._configure_custom_folders()
                
        except Exception as e:
            print(Colors.colored(f"Interactive selection failed: {e}", Colors.FAIL))
            print(Colors.colored("Falling back to text-based selection...", Colors.WARNING))
            self._configure_folders_fallback()

    def _configure_folders_fallback(self) -> None:
        """Fallback method for folder configuration using text input"""
        print(f"\n{Colors.colored('Configure folders to monitor:', Colors.HEADER)}")
        print("Default folders: Downloads, Desktop, Documents")
        
        while True:
            choice = input(f"\n{Colors.colored('Use default folders? (y/n): ', Colors.BOLD)}").strip().lower()
            
            if choice in ['y', 'yes']:
                # Use default folders
                self.config.folders = [
                    os.path.expanduser("~/Downloads"),
                    os.path.expanduser("~/Desktop"),
                    os.path.expanduser("~/Documents")
                ]
                break
            elif choice in ['n', 'no']:
                # Custom folder configuration
                self._configure_custom_folders()
                break
            else:
                print(Colors.colored("Please enter 'y' or 'n'.", Colors.WARNING))

    def _configure_custom_folders(self) -> None:
        """Configure custom folders to monitor"""
        print(f"\n{Colors.colored('Enter folder paths (one per line, empty line to finish):', Colors.HEADER)}")
        print(Colors.colored("Examples: ~/Downloads, ~/Desktop, /path/to/folder", Colors.OKBLUE))
        
        folders = []
        while True:
            folder = input(f"{Colors.colored('Folder: ', Colors.BOLD)}").strip()
            if not folder:
                break
            
            expanded_folder = os.path.expanduser(folder)
            if os.path.exists(expanded_folder):
                folders.append(expanded_folder)
                print(Colors.colored(f"Added: {expanded_folder}", Colors.OKGREEN))
            else:
                print(Colors.colored(f"Warning: Folder does not exist: {expanded_folder}", Colors.WARNING))
                add_anyway = input(Colors.colored("Add anyway? (y/n): ", Colors.BOLD)).strip().lower()
                if add_anyway in ['y', 'yes']:
                    folders.append(expanded_folder)
        
        if folders:
            self.config.folders = folders
        else:
            print(Colors.colored("No folders specified, using Downloads only.", Colors.WARNING))
            self.config.folders = [os.path.expanduser("~/Downloads")]

    def show_current_categories(self) -> None:
        """Show which categories are currently being monitored"""
        print(f"\n{Colors.colored('Currently monitored categories:', Colors.HEADER)}")
        
        # Check which categories are active
        active_categories = []
        for cat_key, category in self.SENSITIVE_CATEGORIES.items():
            # Check if any extensions or patterns from this category are in config
            extensions_match = bool(category['extensions'] & self.config.sensitive_extensions)
            patterns_match = any(pattern in self.config.sensitive_patterns for pattern in category['patterns'])
            
            if extensions_match or patterns_match:
                active_categories.append(category['name'])
        
        if active_categories:
            for i, name in enumerate(active_categories, 1):
                print(f"  {Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(name, Colors.OKBLUE)}")
        else:
            print(Colors.colored("  No categories configured.", Colors.WARNING))
        
        print(f"\n{Colors.colored('Monitored folders:', Colors.HEADER)}")
        for folder in self.config.get_folders():
            print(f"  {Colors.colored('•', Colors.OKCYAN)} {Colors.colored(folder, Colors.OKBLUE)}")

    def show_category_patterns(self) -> None:
        """Show all category patterns"""
        print(f"\n{Colors.colored('Category Patterns Configuration:', Colors.HEADER)}")
        
        category_patterns = self.config.get_category_patterns()
        if not category_patterns:
            print(Colors.colored("No category patterns configured.", Colors.WARNING))
            return
        
        for category_key, patterns in category_patterns.items():
            category_name = self.SENSITIVE_CATEGORIES.get(category_key, {}).get('name', category_key)
            print(f"\n{Colors.colored(category_name, Colors.BOLD)}:")
            for i, pattern in enumerate(patterns, 1):
                print(f"  {Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(pattern, Colors.OKBLUE)}")

    def edit_category_patterns(self) -> None:
        """Edit category patterns interactively"""
        print(Colors.colored("Category Patterns Editor", Colors.HEADER))
        print(Colors.colored("=" * 50, Colors.OKBLUE))
        
        category_patterns = self.config.get_category_patterns()
        if not category_patterns:
            print(Colors.colored("No category patterns configured. Run setup first.", Colors.WARNING))
            return
        
        while True:
            print(f"\n{Colors.colored('Options:', Colors.HEADER)}")
            print(Colors.colored("Use arrow keys to navigate, ENTER to select", Colors.OKBLUE))
            
            # Prepare menu items for selection
            menu_items = [
                {
                    'name': 'Add pattern to category',
                    'description': 'Add a new pattern to an existing category',
                    'key': 'add'
                },
                {
                    'name': 'Remove pattern from category',
                    'description': 'Remove patterns from a category',
                    'key': 'remove'
                },
                {
                    'name': 'Edit category patterns',
                    'description': 'Edit all patterns in a category',
                    'key': 'edit'
                },
                {
                    'name': 'Quit',
                    'description': 'Exit pattern editor',
                    'key': 'quit'
                }
            ]
            
            try:
                selected_indices = self._interactive_select(menu_items, multi_select=False)
                if not selected_indices:
                    continue
                
                choice = menu_items[selected_indices[0]]['key']
                
                if choice == 'quit':
                    break
                elif choice == 'add':
                    self._add_pattern_to_category()
                elif choice == 'remove':
                    self._remove_pattern_from_category()
                elif choice == 'edit':
                    self._edit_category_patterns()
                    
            except Exception as e:
                print(Colors.colored(f"Interactive selection failed: {e}", Colors.FAIL))
                print(Colors.colored("Falling back to text-based menu...", Colors.WARNING))
                self._edit_category_patterns_text_menu()

    def _edit_category_patterns_text_menu(self) -> None:
        """Fallback text-based menu for pattern editing"""
        category_patterns = self.config.get_category_patterns()
        
        while True:
            print(f"\n{Colors.colored('Available categories:', Colors.HEADER)}")
            for i, (category_key, patterns) in enumerate(category_patterns.items(), 1):
                category_name = self.SENSITIVE_CATEGORIES.get(category_key, {}).get('name', category_key)
                print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(category_name, Colors.BOLD)} ({len(patterns)} patterns)")
            
            print(f"\n{Colors.colored('Options:', Colors.HEADER)}")
            print(f"{Colors.colored('a.', Colors.OKCYAN)} {Colors.colored('Add pattern to category', Colors.OKBLUE)}")
            print(f"{Colors.colored('r.', Colors.OKCYAN)} {Colors.colored('Remove pattern from category', Colors.OKBLUE)}")
            print(f"{Colors.colored('e.', Colors.OKCYAN)} {Colors.colored('Edit category patterns', Colors.OKBLUE)}")
            print(f"{Colors.colored('q.', Colors.OKCYAN)} {Colors.colored('Quit', Colors.OKBLUE)}")
            
            choice = input(f"\n{Colors.colored('Choice: ', Colors.BOLD)}").strip().lower()
            
            if choice == 'q':
                break
            elif choice == 'a':
                self._add_pattern_to_category_fallback()
            elif choice == 'r':
                self._remove_pattern_from_category_fallback()
            elif choice == 'e':
                self._edit_category_patterns_fallback()
            else:
                print(Colors.colored("Invalid choice. Please try again.", Colors.WARNING))

    def _add_pattern_to_category(self) -> None:
        """Add a pattern to a specific category using interactive selection"""
        category_patterns = self.config.get_category_patterns()
        
        print(f"\n{Colors.colored('Select category:', Colors.HEADER)}")
        print(Colors.colored("Use arrow keys to navigate, ENTER to select", Colors.OKBLUE))
        
        # Prepare category items for selection
        category_items = []
        category_keys = list(category_patterns.keys())
        
        for key in category_keys:
            category_name = self.SENSITIVE_CATEGORIES.get(key, {}).get('name', key)
            category_items.append({
                'name': category_name,
                'description': f"Add pattern to {category_name}",
                'key': key
            })
        
        try:
            selected_indices = self._interactive_select(category_items, multi_select=False)
            if not selected_indices:
                print(Colors.colored("No category selected.", Colors.WARNING))
                return
            
            category_key = category_keys[selected_indices[0]]
            pattern = input(f"{Colors.colored('Enter pattern: ', Colors.BOLD)}").strip()
            if pattern:
                self.config.add_category_pattern(category_key, pattern)
                print(Colors.colored(f"Pattern '{pattern}' added to category.", Colors.OKGREEN))
            else:
                print(Colors.colored("Pattern cannot be empty.", Colors.WARNING))
                
        except Exception as e:
            print(Colors.colored(f"Interactive selection failed: {e}", Colors.FAIL))
            print(Colors.colored("Falling back to text-based selection...", Colors.WARNING))
            self._add_pattern_to_category_fallback()

    def _add_pattern_to_category_fallback(self) -> None:
        """Fallback method for adding patterns using text input"""
        category_patterns = self.config.get_category_patterns()
        
        print(f"\n{Colors.colored('Select category:', Colors.HEADER)}")
        category_keys = list(category_patterns.keys())
        for i, category_key in enumerate(category_keys, 1):
            category_name = self.SENSITIVE_CATEGORIES.get(category_key, {}).get('name', category_key)
            print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(category_name, Colors.BOLD)}")
        
        try:
            choice = int(input(f"\n{Colors.colored('Category number: ', Colors.BOLD)}")) - 1
            if 0 <= choice < len(category_keys):
                category_key = category_keys[choice]
                pattern = input(f"{Colors.colored('Enter pattern: ', Colors.BOLD)}").strip()
                if pattern:
                    self.config.add_category_pattern(category_key, pattern)
                    print(Colors.colored(f"Pattern '{pattern}' added to category.", Colors.OKGREEN))
                else:
                    print(Colors.colored("Pattern cannot be empty.", Colors.WARNING))
            else:
                print(Colors.colored("Invalid category number.", Colors.WARNING))
        except ValueError:
            print(Colors.colored("Invalid input. Please enter a number.", Colors.WARNING))

    def _remove_pattern_from_category(self) -> None:
        """Remove a pattern from a specific category using interactive selection"""
        category_patterns = self.config.get_category_patterns()
        
        print(f"\n{Colors.colored('Select category:', Colors.HEADER)}")
        print(Colors.colored("Use arrow keys to navigate, ENTER to select", Colors.OKBLUE))
        
        # Prepare category items for selection
        category_items = []
        category_keys = list(category_patterns.keys())
        
        for key in category_keys:
            category_name = self.SENSITIVE_CATEGORIES.get(key, {}).get('name', key)
            patterns = category_patterns[key]
            category_items.append({
                'name': f"{category_name} ({len(patterns)} patterns)",
                'description': f"Contains {len(patterns)} patterns",
                'key': key
            })
        
        try:
            selected_indices = self._interactive_select(category_items, multi_select=False)
            if not selected_indices:
                print(Colors.colored("No category selected.", Colors.WARNING))
                return
            
            category_key = category_keys[selected_indices[0]]
            patterns = category_patterns[category_key]
            
            if not patterns:
                print(Colors.colored("This category has no patterns to remove.", Colors.WARNING))
                return
            
            # Now select patterns to remove
            print(f"\n{Colors.colored('Select patterns to remove:', Colors.HEADER)}")
            print(Colors.colored("Use arrow keys to navigate, SPACE to select/deselect, ENTER to confirm", Colors.OKBLUE))
            
            pattern_items = []
            for pattern in patterns:
                pattern_items.append({
                    'name': pattern,
                    'description': f"Pattern in {self.SENSITIVE_CATEGORIES.get(category_key, {}).get('name', category_key)}",
                    'key': pattern
                })
            
            selected_pattern_indices = self._interactive_select(pattern_items)
            if not selected_pattern_indices:
                print(Colors.colored("No patterns selected for removal.", Colors.WARNING))
                return
            
            # Remove selected patterns
            removed_count = 0
            for idx in selected_pattern_indices:
                pattern = patterns[idx]
                self.config.remove_category_pattern(category_key, pattern)
                print(Colors.colored(f"Pattern '{pattern}' removed from category.", Colors.OKGREEN))
                removed_count += 1
            
            print(Colors.colored(f"Removed {removed_count} patterns from category.", Colors.OKGREEN))
            
        except Exception as e:
            print(Colors.colored(f"Interactive selection failed: {e}", Colors.FAIL))
            print(Colors.colored("Falling back to text-based selection...", Colors.WARNING))
            self._remove_pattern_from_category_fallback()

    def _remove_pattern_from_category_fallback(self) -> None:
        """Fallback method for pattern removal using text input"""
        category_patterns = self.config.get_category_patterns()
        
        print(f"\n{Colors.colored('Select category:', Colors.HEADER)}")
        category_keys = list(category_patterns.keys())
        for i, category_key in enumerate(category_keys, 1):
            category_name = self.SENSITIVE_CATEGORIES.get(category_key, {}).get('name', category_key)
            patterns = category_patterns[category_key]
            print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(category_name, Colors.BOLD)} ({len(patterns)} patterns)")
        
        try:
            choice = int(input(f"\n{Colors.colored('Category number: ', Colors.BOLD)}")) - 1
            if 0 <= choice < len(category_keys):
                category_key = category_keys[choice]
                patterns = category_patterns[category_key]
                
                if not patterns:
                    print(Colors.colored("This category has no patterns to remove.", Colors.WARNING))
                    return
                
                print(f"\n{Colors.colored('Current patterns:', Colors.HEADER)}")
                for i, pattern in enumerate(patterns, 1):
                    print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(pattern, Colors.OKBLUE)}")
                
                pattern_choice = int(input(f"\n{Colors.colored('Pattern number to remove: ', Colors.BOLD)}")) - 1
                if 0 <= pattern_choice < len(patterns):
                    pattern = patterns[pattern_choice]
                    self.config.remove_category_pattern(category_key, pattern)
                    print(Colors.colored(f"Pattern '{pattern}' removed from category.", Colors.OKGREEN))
                else:
                    print(Colors.colored("Invalid pattern number.", Colors.WARNING))
            else:
                print(Colors.colored("Invalid category number.", Colors.WARNING))
        except ValueError:
            print(Colors.colored("Invalid input. Please enter a number.", Colors.WARNING))

    def _edit_category_patterns(self) -> None:
        """Edit patterns for a specific category using interactive selection"""
        category_patterns = self.config.get_category_patterns()
        
        print(f"\n{Colors.colored('Select category to edit:', Colors.HEADER)}")
        print(Colors.colored("Use arrow keys to navigate, ENTER to select", Colors.OKBLUE))
        
        # Prepare category items for selection
        category_items = []
        category_keys = list(category_patterns.keys())
        
        for key in category_keys:
            category_name = self.SENSITIVE_CATEGORIES.get(key, {}).get('name', key)
            patterns = category_patterns[key]
            category_items.append({
                'name': f"{category_name} ({len(patterns)} patterns)",
                'description': f"Edit patterns in {category_name}",
                'key': key
            })
        
        try:
            selected_indices = self._interactive_select(category_items, multi_select=False)
            if not selected_indices:
                print(Colors.colored("No category selected.", Colors.WARNING))
                return
            
            category_key = category_keys[selected_indices[0]]
            current_patterns = category_patterns[category_key]
            
            print(f"\n{Colors.colored('Current patterns (comma-separated):', Colors.HEADER)}")
            print(Colors.colored(', '.join(current_patterns), Colors.OKBLUE))
            
            new_patterns_input = input(f"\n{Colors.colored('New patterns (comma-separated): ', Colors.BOLD)}").strip()
            if new_patterns_input:
                new_patterns = [p.strip() for p in new_patterns_input.split(',') if p.strip()]
                self.config.update_category_pattern(category_key, new_patterns)
                print(Colors.colored(f"Patterns updated for category.", Colors.OKGREEN))
            else:
                print(Colors.colored("No patterns provided.", Colors.WARNING))
                
        except Exception as e:
            print(Colors.colored(f"Interactive selection failed: {e}", Colors.FAIL))
            print(Colors.colored("Falling back to text-based selection...", Colors.WARNING))
            self._edit_category_patterns_fallback()

    def _edit_category_patterns_fallback(self) -> None:
        """Fallback method for editing patterns using text input"""
        category_patterns = self.config.get_category_patterns()
        
        print(f"\n{Colors.colored('Select category to edit:', Colors.HEADER)}")
        category_keys = list(category_patterns.keys())
        for i, category_key in enumerate(category_keys, 1):
            category_name = self.SENSITIVE_CATEGORIES.get(category_key, {}).get('name', category_key)
            patterns = category_patterns[category_key]
            print(f"{Colors.colored(f'{i}.', Colors.OKCYAN)} {Colors.colored(category_name, Colors.BOLD)} ({len(patterns)} patterns)")
        
        try:
            choice = int(input(f"\n{Colors.colored('Category number: ', Colors.BOLD)}")) - 1
            if 0 <= choice < len(category_keys):
                category_key = category_keys[choice]
                current_patterns = category_patterns[category_key]
                
                print(f"\n{Colors.colored('Current patterns (comma-separated):', Colors.HEADER)}")
                print(Colors.colored(', '.join(current_patterns), Colors.OKBLUE))
                
                new_patterns_input = input(f"\n{Colors.colored('New patterns (comma-separated): ', Colors.BOLD)}").strip()
                if new_patterns_input:
                    new_patterns = [p.strip() for p in new_patterns_input.split(',') if p.strip()]
                    self.config.update_category_pattern(category_key, new_patterns)
                    print(Colors.colored(f"Patterns updated for category.", Colors.OKGREEN))
                else:
                    print(Colors.colored("No patterns provided.", Colors.WARNING))
            else:
                print(Colors.colored("Invalid category number.", Colors.WARNING))
        except ValueError:
            print(Colors.colored("Invalid input. Please enter a number.", Colors.WARNING))
