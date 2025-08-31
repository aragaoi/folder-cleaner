import json
import os
from pathlib import Path
from typing import Set, List, Dict
from datetime import datetime


class Config:
    """Configuration management for Folder Cleaner"""
    
    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path or os.path.expanduser("~/.folder_cleaner_config.json"))
        self.folders: List[str] = [
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Desktop"),
            os.path.expanduser("~/Documents")
        ]
        self.sensitive_extensions: Set[str] = {
            # Security and authentication files
            '.key', '.pem', '.p12', '.pfx', '.crt', '.cer', '.der', '.p7b', '.p7c',
            '.keystore', '.jks', '.p8', '.mobileprovision', '.pem',
            
            # Configuration files with sensitive data
            '.env', '.env.local', '.env.production', '.env.staging',
            '.config', '.conf', '.ini', '.cfg', '.properties',
            '.secret', '.credentials', '.auth', '.token',
            
            # Log files (can contain sensitive info)
            '.log', '.logs',
            
            # Temporary and cache files
            '.tmp', '.temp', '.cache', '.bak', '.backup',
            
            # Database files
            '.sql', '.db', '.sqlite', '.sqlite3', '.mdb', '.accdb',
            
            # Data files that might contain sensitive info
            '.csv', '.xlsx', '.xls', '.ods',
            
            # Document files (only if they contain sensitive patterns)
            '.doc', '.docx', '.pdf', '.txt',
            
            # Archive files (only if they contain sensitive patterns)
            '.zip', '.rar', '.7z', '.tar', '.gz', '.bz2',
            
            # Executable files
            '.exe', '.dmg', '.pkg', '.deb', '.rpm', '.msi',
            '.sh', '.bat', '.cmd', '.ps1',
            
            # Configuration files
            '.json', '.xml', '.yaml', '.yml', '.toml'
        }
        
        self.sensitive_patterns: List[str] = [
            # Security and authentication
            'password', 'secret', 'private', 'key', 'token', 'credential',
            'auth', 'authentication', 'login', 'signin', 'signup',
            
            # Configuration and settings
            'config', 'setting', 'conf', 'ini', 'cfg',
            'backup', 'dump', 'export', 'import',
            
            # Logging and debugging
            'log', 'debug', 'error', 'trace', 'temp', 'cache',
            
            # Database and data
            'database', 'db_', 'sql_', 'data_', 'user_', 'admin_',
            
            # Environment and deployment
            'test_', 'dev_', 'staging_', 'production_', 'prod_',
            'env', 'environment', 'local', 'dev', 'prod',
            
            # Sensitive document patterns
            'resume', 'cv', 'contract', 'agreement', 'invoice',
            'receipt', 'statement', 'report', 'audit', 'tax',
            'bank', 'credit', 'debit', 'account', 'payment',
            'social', 'security', 'ssn', 'passport', 'license',
            'medical', 'health', 'insurance', 'policy'
        ]
        
        self.ignored_patterns: List[str] = [
            'node_modules', '.git', '.DS_Store', 'Thumbs.db',
            'desktop.ini', '.Spotlight-V100', '.Trashes'
        ]
        
        self.category_patterns: Dict[str, List[str]] = {}
        
        # Scheduling configuration
        self.schedule_enabled: bool = False
        self.schedule_type: str = "daily"  # daily, weekly, hourly, custom
        self.schedule_time: str = "09:00"  # HH:MM format
        self.schedule_interval: int = 60   # minutes for custom interval
        self.schedule_auto_delete: bool = False
        
        self.load_config()

    def load_config(self) -> None:
        """Load configuration from JSON file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    self.folders = config.get('folders', self.folders)
                    # Replace extensions and patterns instead of adding to defaults
                    if 'sensitive_extensions' in config:
                        self.sensitive_extensions = set(config['sensitive_extensions'])
                    if 'sensitive_patterns' in config:
                        self.sensitive_patterns = config['sensitive_patterns']
                    if 'ignored_patterns' in config:
                        self.ignored_patterns = config['ignored_patterns']
                    if 'category_patterns' in config:
                        self.category_patterns = config['category_patterns']
                    if 'schedule_enabled' in config:
                        self.schedule_enabled = config['schedule_enabled']
                    if 'schedule_type' in config:
                        self.schedule_type = config['schedule_type']
                    if 'schedule_time' in config:
                        self.schedule_time = config['schedule_time']
                    if 'schedule_interval' in config:
                        self.schedule_interval = config['schedule_interval']
                    if 'schedule_auto_delete' in config:
                        self.schedule_auto_delete = config['schedule_auto_delete']
            except Exception as e:
                print(f"Warning: Could not load config file: {e}")

    def save_config(self) -> None:
        """Save current configuration to JSON file"""
        config = {
            'folders': self.folders,
            'sensitive_extensions': list(self.sensitive_extensions),
            'sensitive_patterns': self.sensitive_patterns,
            'ignored_patterns': self.ignored_patterns,
            'category_patterns': self.category_patterns,
            'schedule_enabled': self.schedule_enabled,
            'schedule_type': self.schedule_type,
            'schedule_time': self.schedule_time,
            'schedule_interval': self.schedule_interval,
            'schedule_auto_delete': self.schedule_auto_delete,
            'last_updated': datetime.now().isoformat()
        }
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save config file: {e}")

    def add_sensitive_extension(self, extension: str) -> None:
        """Add a new sensitive file extension"""
        self.sensitive_extensions.add(extension.lower())
        self.save_config()

    def add_sensitive_pattern(self, pattern: str) -> None:
        """Add a new sensitive filename pattern"""
        if pattern not in self.sensitive_patterns:
            self.sensitive_patterns.append(pattern)
            self.save_config()

    def add_ignored_pattern(self, pattern: str) -> None:
        """Add a new ignored filename pattern"""
        if pattern not in self.ignored_patterns:
            self.ignored_patterns.append(pattern)
            self.save_config()

    def add_folder(self, folder_path: str) -> None:
        """Add a new folder to monitor"""
        expanded_path = os.path.expanduser(folder_path)
        if expanded_path not in self.folders:
            self.folders.append(expanded_path)
            self.save_config()

    def remove_folder(self, folder_path: str) -> None:
        """Remove a folder from monitoring"""
        expanded_path = os.path.expanduser(folder_path)
        if expanded_path in self.folders:
            self.folders.remove(expanded_path)
            self.save_config()

    def get_folders(self) -> List[str]:
        """Get list of monitored folders"""
        return self.folders.copy()

    def get_category_patterns(self) -> Dict[str, List[str]]:
        """Get category patterns configuration"""
        return self.category_patterns

    def set_category_patterns(self, category_patterns: Dict[str, List[str]]) -> None:
        """Set category patterns configuration"""
        self.category_patterns = category_patterns
        self.save_config()

    def update_category_pattern(self, category: str, patterns: List[str]) -> None:
        """Update patterns for a specific category"""
        self.category_patterns[category] = patterns
        self.save_config()

    def add_category_pattern(self, category: str, pattern: str) -> None:
        """Add a pattern to a specific category"""
        if category not in self.category_patterns:
            self.category_patterns[category] = []
        if pattern not in self.category_patterns[category]:
            self.category_patterns[category].append(pattern)
            self.save_config()

    def remove_category_pattern(self, category: str, pattern: str) -> None:
        """Remove a pattern from a specific category"""
        if category in self.category_patterns and pattern in self.category_patterns[category]:
            self.category_patterns[category].remove(pattern)
            self.save_config()
    
    def configure_schedule(self, schedule_type: str, time: str = "09:00", 
                          interval: int = 60, auto_delete: bool = False) -> None:
        """Configure the cleaning schedule"""
        self.schedule_type = schedule_type
        self.schedule_time = time
        self.schedule_interval = interval
        self.schedule_auto_delete = auto_delete
        self.schedule_enabled = True
        self.save_config()
    
    def enable_schedule(self, enabled: bool = True) -> None:
        """Enable or disable the cleaning schedule"""
        self.schedule_enabled = enabled
        self.save_config()
    
    def get_schedule_config(self) -> Dict:
        """Get the current schedule configuration"""
        return {
            'enabled': self.schedule_enabled,
            'type': self.schedule_type,
            'time': self.schedule_time,
            'interval': self.schedule_interval,
            'auto_delete': self.schedule_auto_delete
        }
