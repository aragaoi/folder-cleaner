#!/usr/bin/env python3
"""
Folder Cleaner Scheduler Service

This script runs the folder cleaner scheduler as a systemd service.
It reads configuration and runs scheduled cleaning operations.
"""

import sys
import os
import signal
import logging
from pathlib import Path
from folder_cleaner.scheduler import FolderCleanerScheduler
from folder_cleaner.config import Config

# Setup logging
log_file = os.path.expanduser('~/Library/Logs/folder-cleaner-scheduler.log')
os.makedirs(os.path.dirname(log_file), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class FolderCleanerService:
    """Systemd service for folder cleaner scheduler."""
    
    def __init__(self):
        self.scheduler = None
        self.running = False
        
    def setup_scheduler(self):
        """Initialize the scheduler with configuration."""
        try:
            # Try to find config in standard locations
            config_paths = [
                os.environ.get('FOLDER_CLEANER_CONFIG'),
                str(Path.home() / '.folder_cleaner_config.json'),
                '/etc/folder-cleaner/config.json'
            ]
            
            config_path = None
            for path in config_paths:
                if path and Path(path).exists():
                    config_path = path
                    break
            
            if not config_path:
                logger.error("No configuration file found. Please set up folder-cleaner first.")
                sys.exit(1)
            
            logger.info(f"Using configuration: {config_path}")
            self.scheduler = FolderCleanerScheduler(config_path)
            
            # Load schedule configuration
            config = Config(config_path)
            schedule_config = config.get_schedule_config()
            
            if schedule_config['enabled']:
                # Set up schedule based on configuration
                if schedule_config['type'] == 'daily':
                    self.scheduler.schedule_daily(schedule_config['time'], schedule_config['auto_delete'])
                    logger.info(f"Scheduler initialized with daily cleaning at {schedule_config['time']}")
                elif schedule_config['type'] == 'weekly':
                    self.scheduler.schedule_weekly("monday", schedule_config['time'], schedule_config['auto_delete'])
                    logger.info(f"Scheduler initialized with weekly cleaning every Monday at {schedule_config['time']}")
                elif schedule_config['type'] == 'hourly':
                    self.scheduler.schedule_hourly(schedule_config['auto_delete'])
                    logger.info("Scheduler initialized with hourly cleaning")
                elif schedule_config['type'] == 'custom':
                    self.scheduler.schedule_custom(schedule_config['interval'], schedule_config['auto_delete'])
                    logger.info(f"Scheduler initialized with custom interval every {schedule_config['interval']} minutes")
            else:
                # Default schedule if none configured
                self.scheduler.schedule_daily("09:00", auto_delete=False)
                logger.info("Scheduler initialized with default daily cleaning at 09:00")
            
        except Exception as e:
            logger.error(f"Failed to initialize scheduler: {e}")
            sys.exit(1)
    
    def start(self):
        """Start the service."""
        logger.info("Starting Folder Cleaner Scheduler Service")
        self.setup_scheduler()
        
        if self.scheduler:
            self.scheduler.start()
            self.running = True
            logger.info("Service started successfully")
            
            # Keep the service running
            try:
                while self.running:
                    import time
                    time.sleep(1)
            except KeyboardInterrupt:
                self.stop()
    
    def stop(self):
        """Stop the service."""
        logger.info("Stopping Folder Cleaner Scheduler Service")
        self.running = False
        
        if self.scheduler:
            self.scheduler.stop()
        
        logger.info("Service stopped")
        sys.exit(0)
    
    def reload(self):
        """Reload configuration."""
        logger.info("Reloading configuration")
        if self.scheduler:
            self.scheduler.stop()
        self.setup_scheduler()
        if self.scheduler:
            self.scheduler.start()

def signal_handler(signum, frame):
    """Handle system signals."""
    if signum == signal.SIGTERM:
        logger.info("Received SIGTERM, shutting down gracefully")
        service.stop()
    elif signum == signal.SIGHUP:
        logger.info("Received SIGHUP, reloading configuration")
        service.reload()

def main():
    """Main entry point for the service."""
    service = FolderCleanerService()
    
    # Register signal handlers
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGHUP, signal_handler)
    
    try:
        service.start()
    except Exception as e:
        logger.error(f"Service failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
