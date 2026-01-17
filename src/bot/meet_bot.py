"""
Google Meet Bot - Main bot logic.
Handles joining meetings, controlling audio/video, and staying connected.
"""

import time
from typing import Optional
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

from src.config.settings import SETTINGS
from src.utils.logger import logger


class MeetBot:
    """Main bot class for Google Meet automation."""
    
    def __init__(self, page: Page):
        """
        Initialize the bot with a Playwright page.
        
        Args:
            page: Playwright page object
        """
        self.page = page
        self.settings = SETTINGS
        self.is_in_meeting = False
    
    def validate_meet_url(self, url: str) -> bool:
        """
        Validate if the URL is a valid Google Meet link.
        
        Args:
            url: Meeting URL to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        if not url.startswith(self.settings.meeting.MEET_URL_PATTERN):
            logger.error(f"Invalid Meet URL. Must start with {self.settings.meeting.MEET_URL_PATTERN}")
            return False
        
        logger.success(f"Valid Meet URL: {url}")
        return True
    
    def navigate_to_meeting(self, url: str) -> bool:
        """
        Navigate to the Google Meet URL.
        
        Args:
            url: Meeting URL
            
        Returns:
            bool: True if navigation successful, False otherwise
        """
        try:
            logger.info(f"Navigating to meeting: {url}")
            self.page.goto(url, wait_until="domcontentloaded")
            
            # Wait for page to stabilize
            logger.debug(f"Waiting {self.settings.timeouts.PAGE_LOAD_WAIT}s for page to load...")
            time.sleep(self.settings.timeouts.PAGE_LOAD_WAIT)
            
            logger.success("Navigation successful")
            return True
            
        except PlaywrightTimeoutError:
            logger.error("Navigation timeout - page took too long to load")
            return False
        except Exception as e:
            logger.error(f"Navigation failed: {str(e)}", exc_info=True)
            return False
    
    def enter_name(self, name: Optional[str] = None) -> bool:
        """
        Enter name in the name field if present.
        
        Args:
            name: Name to enter. If None, uses settings default.
            
        Returns:
            bool: True if successful or field not found, False on error
        """
        try:
            name = name or self.settings.meeting.BOT_NAME
            logger.info(f"Checking for name input field...")
            
            # Try to find name input field
            for selector in self.settings.selectors.NAME_INPUT_SELECTORS:
                try:
                    logger.debug(f"Trying name input selector: {selector}")
                    
                    name_field = self.page.wait_for_selector(
                        selector,
                        timeout=5000,  # Short timeout
                        state="visible"
                    )
                    
                    if name_field:
                        logger.info(f"Name field found, entering: {name}")
                        name_field.fill(name)
                        time.sleep(0.5)
                        logger.success(f"Name entered: {name}")
                        return True
                        
                except PlaywrightTimeoutError:
                    continue
            
            logger.info("No name field found (probably already signed in)")
            return True  # Not an error, just no field present
            
        except Exception as e:
            logger.warning(f"Error entering name: {str(e)}")
            return True  # Don't fail the whole process for this
    
    def turn_off_camera(self) -> bool:
        """
        Turn off the camera before joining.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("Attempting to turn off camera...")
            
            # Try each selector until one works
            for selector in self.settings.selectors.CAMERA_BUTTON_SELECTORS:
                try:
                    logger.debug(f"Trying selector: {selector}")
                    
                    # Wait for button to appear
                    button = self.page.wait_for_selector(
                        selector,
                        timeout=self.settings.timeouts.ELEMENT_TIMEOUT,
                        state="visible"
                    )
                    
                    if button:
                        # Check if camera is already off
                        aria_label = button.get_attribute("aria-label") or ""
                        
                        if "turn on" in aria_label.lower():
                            logger.success("Camera is already off")
                            return True
                        
                        # Click to turn off
                        button.click()
                        time.sleep(self.settings.timeouts.CLICK_DELAY)
                        logger.success("Camera turned off")
                        return True
                        
                except PlaywrightTimeoutError:
                    logger.debug(f"Selector not found: {selector}")
                    continue
            
            logger.warning("Could not find camera button with any selector")
            return False
            
        except Exception as e:
            logger.error(f"Error turning off camera: {str(e)}", exc_info=True)
            return False
    
    def turn_off_microphone(self) -> bool:
        """
        Turn off the microphone before joining.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("Attempting to turn off microphone...")
            
            # Try each selector until one works
            for selector in self.settings.selectors.MIC_BUTTON_SELECTORS:
                try:
                    logger.debug(f"Trying selector: {selector}")
                    
                    # Wait for button to appear
                    button = self.page.wait_for_selector(
                        selector,
                        timeout=self.settings.timeouts.ELEMENT_TIMEOUT,
                        state="visible"
                    )
                    
                    if button:
                        # Check if microphone is already off
                        aria_label = button.get_attribute("aria-label") or ""
                        
                        if "turn on" in aria_label.lower():
                            logger.success("Microphone is already off")
                            return True
                        
                        # Click to turn off
                        button.click()
                        time.sleep(self.settings.timeouts.CLICK_DELAY)
                        logger.success("Microphone turned off")
                        return True
                        
                except PlaywrightTimeoutError:
                    logger.debug(f"Selector not found: {selector}")
                    continue
            
            logger.warning("Could not find microphone button with any selector")
            return False
            
        except Exception as e:
            logger.error(f"Error turning off microphone: {str(e)}", exc_info=True)
            return False
    
    def click_join_button(self) -> bool:
        """
        Click the 'Join now' or 'Ask to join' button.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info("Attempting to join meeting...")
            
            # Wait extra time for Meet UI to stabilize
            logger.debug("Waiting for Meet UI to fully load...")
            time.sleep(self.settings.timeouts.UI_STABILIZE_WAIT)
            
            # Try each selector until one works
            for selector in self.settings.selectors.JOIN_BUTTON_SELECTORS:
                try:
                    logger.debug(f"Trying join button selector: {selector}")
                    
                    # Wait for button to appear AND be enabled
                    button = self.page.wait_for_selector(
                        selector,
                        timeout=self.settings.timeouts.ELEMENT_TIMEOUT,
                        state="visible"
                    )
                    
                    if button:
                        # Check if button is enabled
                        is_disabled = button.get_attribute("disabled")
                        if is_disabled:
                            logger.debug(f"Button found but disabled, trying next selector...")
                            continue
                        
                        # Wait for button to be stable (not moving/changing)
                        logger.debug("Button found, waiting for it to stabilize...")
                        time.sleep(1)
                        
                        # Use Playwright's click with force option as fallback
                        try:
                            button.click(timeout=5000)
                        except Exception as click_error:
                            logger.debug(f"Standard click failed, trying force click...")
                            button.click(force=True)
                        
                        logger.success("Join button clicked")
                        
                        # Wait longer for meeting to load
                        logger.debug(f"Waiting {self.settings.timeouts.UI_STABILIZE_WAIT * 2}s for meeting to load...")
                        time.sleep(self.settings.timeouts.UI_STABILIZE_WAIT * 2)
                        
                        self.is_in_meeting = True
                        logger.success("Successfully joined the meeting!")
                        return True
                        
                except PlaywrightTimeoutError:
                    logger.debug(f"Selector not found: {selector}")
                    continue
            
            logger.error("Could not find join button with any selector")
            return False
            
        except Exception as e:
            logger.error(f"Error clicking join button: {str(e)}", exc_info=True)
            return False
    
    def stay_in_meeting(self, duration: Optional[int] = None):
        """
        Stay connected in the meeting for a specified duration.
        
        Args:
            duration: Duration in seconds. If None, uses settings default.
        """
        if not self.is_in_meeting:
            logger.warning("Bot is not in a meeting")
            return
        
        duration = duration or self.settings.meeting.MEETING_DURATION
        
        logger.info(f"Staying in meeting for {duration} seconds...")
        
        # Show countdown
        for remaining in range(duration, 0, -10):
            logger.info(f"Time remaining: {remaining} seconds")
            time.sleep(10)
        
        # Sleep the last few seconds
        remaining_time = duration % 10
        if remaining_time > 0:
            time.sleep(remaining_time)
        
        logger.success(f"Meeting duration of {duration} seconds completed")
    
    def join_meeting(self, meet_url: str, duration: Optional[int] = None) -> bool:
        """
        Complete flow: Join a Google Meet and stay connected.
        
        Args:
            meet_url: Google Meet URL
            duration: Duration to stay in meeting (seconds)
            
        Returns:
            bool: True if all steps successful, False otherwise
        """
        logger.info("=" * 50)
        logger.info("Starting Google Meet Bot")
        logger.info("=" * 50)
        
        # Step 1: Validate URL
        if not self.validate_meet_url(meet_url):
            return False
        
        # Step 2: Navigate to meeting
        if not self.navigate_to_meeting(meet_url):
            return False
        
        # Step 2.5: Enter name (if field exists)
        self.enter_name()
        
        # Step 3: Turn off camera
        camera_success = self.turn_off_camera()
        if not camera_success:
            logger.warning("Continuing without turning off camera...")
        
        # Step 4: Turn off microphone
        mic_success = self.turn_off_microphone()
        if not mic_success:
            logger.warning("Continuing without turning off microphone...")
        
        # Step 5: Join meeting
        if not self.click_join_button():
            return False
        
        # Step 6: Stay connected
        self.stay_in_meeting(duration)
        
        logger.info("=" * 50)
        logger.success("Bot session completed successfully!")
        logger.info("=" * 50)
        
        return True