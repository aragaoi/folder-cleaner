#!/usr/bin/env python3
"""
Downloads Cleaner - Clean sensitive files from Downloads folder
"""

import os
import json
from pathlib import Path
from datetime import datetime


class DownloadsCleaner:
    def __init__(self):
        self.downloads_path = os.path.expanduser("~/Downloads")
        self.sensitive_extensions = {'.key', '.pem', '.env', '.log', '.sql', '.db'}
        self.sensitive_patterns = ['password', 'secret', 'private']
        self.ignored_patterns = ['node_modules', '.git']
    
    def is_sensitive_file(self, file_path: Path) -> bool:
        """Check if a file is potentially sensitive"""
        if not file_path.is_file():
            return False
            
        filename = file_path.name.lower()
        extension = file_path.suffix.lower()
        
        # Check ignored patterns
        for pattern in self.ignored_patterns:
            if pattern.lower() in filename:
                return False
        
        # Check extensions
        if extension in self.sensitive_extensions:
            return True
        
        # Check filename patterns
        for pattern in self.sensitive_patterns:
            if pattern.lower() in filename:
                return True
        
        return False
    
    def scan_downloads(self):
        """Scan Downloads folder for sensitive files"""
        sensitive_files = []
        
        if not os.path.exists(self.downloads_path):
            return sensitive_files
        
        for item in Path(self.downloads_path).iterdir():
            if self.is_sensitive_file(item):
                sensitive_files.append(item)
        
        return sensitive_files
    
    def display_files(self, files):
        """Display found files"""
        if files:
            print(f"Found {len(files)} sensitive files:")
            for file_path in files:
                try:
                    stat = file_path.stat()
                    size = stat.st_size
                    modified = datetime.fromtimestamp(stat.st_mtime)
                    print(f"  - {file_path.name} ({size} bytes, {modified.strftime('%Y-%m-%d %H:%M')})")
                except OSError:
                    print(f"  - {file_path.name} (Error reading file)")
        else:
            print("No sensitive files found.")
    
    def run(self):
        """Main execution"""
        print("Downloads Cleaner - Sensitive File Detection")
        print("=" * 50)
        
        files = self.scan_downloads()
        self.display_files(files)


if __name__ == "__main__":
    cleaner = DownloadsCleaner()
    cleaner.run()
