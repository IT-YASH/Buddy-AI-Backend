"""
Browser configuration for Playwright.
Handles browser launch with proper settings and arguments.
"""

from playwright.sync_api import Browser, BrowserContext, Page, Playwright
from typing import Tuple, Optional

from src.config.settings import SETTINGS
from src.utils.logger import logger


class BrowserConfig:
    """Handles browser configuration and launch."""
    
    def __init__(self):
        self.settings = SETTINGS
    
    def get_launch_options(self) -> dict:
        """
        Get browser launch options.
        
        Returns:
            dict: Browser launch configuration
        """
        launch_options = {
            'headless': self.settings.browser.HEADLESS,
            'args': self.settings.browser.BROWSER_ARGS,
        }
        
        logger.debug(f"Browser launch options: headless={launch_options['headless']}")
        return launch_options
    
    def get_context_options(self) -> dict:
        """
        Get browser context options.
        
        Returns:
            dict: Context configuration (viewport, permissions, etc.)
        """
        context_options = {
            'viewport': {
                'width': self.settings.browser.VIEWPORT_WIDTH,
                'height': self.settings.browser.VIEWPORT_HEIGHT,
            },
            'permissions': ['camera', 'microphone'],  # Grant permissions
            'ignore_https_errors': True,  # Ignore SSL errors (for some corporate networks)
        }
        
        logger.debug(
            f"Context options: viewport={context_options['viewport']}, "
            f"permissions={context_options['permissions']}"
        )
        return context_options
    
    def launch_browser(self, playwright: Playwright) -> Tuple[Browser, BrowserContext, Page]:
        """
        Launch browser with configured settings.
        
        Args:
            playwright: Playwright instance
            
        Returns:
            Tuple[Browser, BrowserContext, Page]: Browser, context, and page objects
            
        Raises:
            Exception: If browser launch fails
        """
        try:
            logger.info("Launching browser...")
            
            # Launch browser
            browser = playwright.chromium.launch(**self.get_launch_options())
            logger.success("Browser launched successfully")
            
            # Create context (like an incognito window)
            logger.info("Creating browser context...")
            context = browser.new_context(**self.get_context_options())
            logger.success("Browser context created")
            
            # Create page (like a new tab)
            logger.info("Creating new page...")
            page = context.new_page()
            logger.success("Page created")
            
            # Set default timeout
            page.set_default_timeout(self.settings.timeouts.NAVIGATION_TIMEOUT)
            logger.debug(f"Default timeout set to {self.settings.timeouts.NAVIGATION_TIMEOUT}ms")
            
            return browser, context, page
            
        except Exception as e:
            logger.error(f"Failed to launch browser: {str(e)}", exc_info=True)
            raise
    
    def close_browser(
        self, 
        browser: Optional[Browser] = None,
        context: Optional[BrowserContext] = None,
        page: Optional[Page] = None
    ):
        """
        Safely close browser, context, and page.
        
        Args:
            browser: Browser instance to close
            context: Context instance to close
            page: Page instance to close
        """
        try:
            if page:
                logger.debug("Closing page...")
                page.close()
                logger.success("Page closed")
            
            if context:
                logger.debug("Closing context...")
                context.close()
                logger.success("Context closed")
            
            if browser:
                logger.debug("Closing browser...")
                browser.close()
                logger.success("Browser closed")
                
        except Exception as e:
            logger.warning(f"Error while closing browser: {str(e)}")


# Create singleton instance
browser_config = BrowserConfig()