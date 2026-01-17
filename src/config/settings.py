"""
Configuration settings for the Google Meet bot.
Centralized place for all constants, timeouts, and selectors.
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class BrowserSettings:
    """Browser-related configuration."""
    
    # Browser type
    BROWSER_TYPE: str = "chromium"
    
    # Browser launch options
    HEADLESS: bool = False  # False = show browser (useful for debugging)
    
    # Window size
    VIEWPORT_WIDTH: int = 1280
    VIEWPORT_HEIGHT: int = 720
    
    # Browser arguments (disables notifications, fakes media devices)
    BROWSER_ARGS: List[str] = None
    
    def __post_init__(self):
        """Set default browser arguments."""
        if self.BROWSER_ARGS is None:
            self.BROWSER_ARGS = [
                '--use-fake-ui-for-media-stream',  # Auto-allow camera/mic
                '--use-fake-device-for-media-stream',  # Use fake devices
                '--disable-notifications',  # No notification popups
                '--disable-blink-features=AutomationControlled',  # Hide automation
                '--no-sandbox',  # Required for some systems
                '--disable-dev-shm-usage',  # Overcome limited resource problems
            ]


@dataclass
class MeetingSettings:
    """Meeting-related configuration."""
    
    # How long to stay in the meeting (seconds)
    MEETING_DURATION: int = 60  # 60 seconds = 1 minute (for demo)
    
    # Meeting URL validation
    MEET_URL_PATTERN: str = "https://meet.google.com/"
    
    # Name to use when joining (optional)
    BOT_NAME: str = "Meeting Assistant Bot"


@dataclass
class TimeoutSettings:
    """Timeout values for various operations."""
    
    # Page navigation timeout (ms)
    NAVIGATION_TIMEOUT: int = 30000  # 30 seconds
    
    # Element wait timeout (ms)
    ELEMENT_TIMEOUT: int = 15000  # 10 seconds
    
    # Time to wait for page to load (seconds)
    PAGE_LOAD_WAIT: int = 5
    
    # Time to wait after clicking buttons (seconds)
    CLICK_DELAY: int = 2
    
    # Time to wait for meeting UI to stabilize (seconds)
    UI_STABILIZE_WAIT: int = 3


@dataclass
class SelectorSettings:
    """CSS/XPath selectors for Google Meet UI elements."""
    
    # Microphone button selectors (multiple fallbacks)
    MIC_BUTTON_SELECTORS: List[str] = None
    
    # Camera button selectors
    CAMERA_BUTTON_SELECTORS: List[str] = None
    
    # Join button selectors
    JOIN_BUTTON_SELECTORS: List[str] = None
    
    # Name input field
    NAME_INPUT_SELECTORS: List[str] = None
    
    def __post_init__(self):
        """Set default selectors."""
        
        # Microphone button (multiple ways to find it)
        if self.MIC_BUTTON_SELECTORS is None:
            self.MIC_BUTTON_SELECTORS = [
                'button[aria-label*="microphone" i]',  # Case-insensitive
                'button[aria-label*="Turn off microphone" i]',
                'div[data-is-muted="false"]',
                'button[jsname="BOHaEe"]',  # Google's internal identifier
            ]
        
        # Camera button
        if self.CAMERA_BUTTON_SELECTORS is None:
            self.CAMERA_BUTTON_SELECTORS = [
                'button[aria-label*="camera" i]',
                'button[aria-label*="Turn off camera" i]',
                'div[data-is-muted="false"]',
                'button[jsname="R3wRkc"]',
            ]
        
        # Join button
        if self.JOIN_BUTTON_SELECTORS is None:
            self.JOIN_BUTTON_SELECTORS = [
                'button:has-text("Ask to join")',
                'button:has-text("Join now")',
                'button[jsname="Qx7uuf"]',
                'button span:has-text("Join")',
            ]
        
        # Name input field
        if self.NAME_INPUT_SELECTORS is None:
            self.NAME_INPUT_SELECTORS = [
                'input[placeholder*="name" i]',
                'input[aria-label*="name" i]',
                'input[type="text"]',
            ]


@dataclass
class LogSettings:
    """Logging configuration."""
    
    # Enable debug logs
    DEBUG_MODE: bool = True
    
    # Log file path (optional, for future use)
    LOG_FILE_PATH: str = "logs/meet_bot.log"


class Settings:
    """Main settings class combining all configurations."""
    
    def __init__(self):
        self.browser = BrowserSettings()
        self.meeting = MeetingSettings()
        self.timeouts = TimeoutSettings()
        self.selectors = SelectorSettings()
        self.logging = LogSettings()
    
    def __repr__(self):
        return (
            f"Settings(\n"
            f"  Browser: {self.browser.BROWSER_TYPE}, "
            f"Headless={self.browser.HEADLESS}\n"
            f"  Meeting Duration: {self.meeting.MEETING_DURATION}s\n"
            f"  Debug Mode: {self.logging.DEBUG_MODE}\n"
            f")"
        )


# Create singleton instance
SETTINGS = Settings()