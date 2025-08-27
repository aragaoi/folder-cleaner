import os
from pathlib import Path
from typing import List, Dict
from datetime import datetime
from .config import Config


class FileScanner:
    """File scanning and analysis functionality"""
    
    def __init__(self, config: Config):
        self.config = config

    def is_sensitive_file(self, file_path: Path) -> bool:
        """Check if a file is potentially sensitive"""
        if not file_path.is_file():
            return False
            
        filename = file_path.name.lower()
        extension = file_path.suffix.lower()
        
        # Check ignored patterns
        for pattern in self.config.ignored_patterns:
            if pattern.lower() in filename:
                return False
        
        # Check if extension is in configured sensitive extensions
        if extension in self.config.sensitive_extensions:
            return True
        
        # Check filename patterns (more important than extension)
        for pattern in self.config.sensitive_patterns:
            if pattern.lower() in filename:
                return True
        
        # Check category patterns
        for category_patterns in self.config.category_patterns.values():
            for pattern in category_patterns:
                if pattern.lower() in filename:
                    return True
        
        # Check file size (very large files might be sensitive)
        try:
            if file_path.stat().st_size > 100 * 1024 * 1024:  # 100MB
                return True
        except OSError:
            pass
        
        return False

    def scan_directory(self, directory_path: Path) -> List[Path]:
        """Scan directory for sensitive files"""
        sensitive_files = []
        
        if not directory_path.exists():
            return sensitive_files
        
        for item in directory_path.iterdir():
            if self.is_sensitive_file(item):
                sensitive_files.append(item)
        
        return sensitive_files

    def get_file_info(self, file_path: Path) -> Dict:
        """Get detailed information about a file"""
        try:
            stat = file_path.stat()
            return {
                'name': file_path.name,
                'size': stat.st_size,
                'modified': datetime.fromtimestamp(stat.st_mtime),
                'path': str(file_path),
                'extension': file_path.suffix,
                'is_hidden': file_path.name.startswith('.')
            }
        except OSError as e:
            return {
                'name': file_path.name,
                'error': str(e),
                'path': str(file_path)
            }

    def format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f}{size_names[i]}"

    def get_size_color(self, size_bytes: int) -> str:
        """Get color code based on file size"""
        from .colors import Colors
        
        if size_bytes > 100 * 1024 * 1024:  # > 100MB
            return Colors.FAIL
        elif size_bytes > 10 * 1024 * 1024:  # > 10MB
            return Colors.WARNING
        else:
            return Colors.OKGREEN
