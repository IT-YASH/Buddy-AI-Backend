"""
Logger utility for the Google Meet bot.
Provides formatted console output with timestamps and colors.
"""

import logging
from datetime import datetime
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels."""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[37m',     # White
        'SUCCESS': '\033[92m',  # Green
        'WARNING': '\033[93m',  # Yellow
        'ERROR': '\033[91m',    # Red
        'CRITICAL': '\033[95m', # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        # Add color to the level name
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"
        return super().format(record)


class BotLogger:
    """Logger class for the Meet bot."""
    
    def __init__(self, name: str = "MeetBot"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.DEBUG)
            
            # Format: [2025-01-17 10:30:45] INFO: Message here
            formatter = ColoredFormatter(
                fmt='[%(asctime)s] %(levelname)s: %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(console_handler)
    
    def debug(self, message: str):
        """Log debug message (detailed info for developers)."""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log general information."""
        self.logger.info(message)
    
    def success(self, message: str):
        """Log success message (custom level)."""
        # We'll use INFO level but with SUCCESS label
        self.logger.info(f"✓ {message}")
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
    
    def error(self, message: str, exc_info: bool = False):
        """Log error message."""
        self.logger.error(message, exc_info=exc_info)
    
    def critical(self, message: str):
        """Log critical error."""
        self.logger.critical(message)


# Create a singleton instance
logger = BotLogger()