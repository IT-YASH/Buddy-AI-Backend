"""
Google Meet Bot - Main Entry Point
Run this file to start the bot: python main.py
"""

import sys
from playwright.sync_api import sync_playwright

from src.bot.browser_config import browser_config
from src.bot.meet_bot import MeetBot
from src.config.settings import SETTINGS
from src.utils.logger import logger


def print_banner():
    """Print welcome banner."""
    banner = """
    ╔════════════════════════════════════════════════════════╗
    ║                                                        ║
    ║          Google Meet Bot - Demo Version               ║
    ║          Automated Meeting Participant                ║
    ║                                                        ║
    ╚════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_instructions():
    """Print usage instructions."""
    print("\n📋 Instructions:")
    print("   1. Make sure you have a Google Meet link ready")
    print("   2. The bot will open a browser window")
    print("   3. It will join as a silent participant")
    print(f"   4. It will stay for {SETTINGS.meeting.MEETING_DURATION} seconds")
    print("   5. Then it will automatically leave")
    print("\n⚠️  Note: This is a DEMO - no audio capture yet\n")


def get_meeting_url() -> str:
    """
    Get Google Meet URL from user input.
    
    Returns:
        str: Meeting URL
    """
    print("=" * 60)
    while True:
        meet_url = input("Enter Google Meet URL: ").strip()
        
        if not meet_url:
            print("❌ URL cannot be empty. Please try again.\n")
            continue
        
        if not meet_url.startswith("https://meet.google.com/"):
            print("❌ Invalid URL. Must start with 'https://meet.google.com/'")
            print("   Example: https://meet.google.com/abc-defg-hij\n")
            continue
        
        return meet_url


def get_meeting_duration() -> int:
    """
    Optionally get custom meeting duration from user.
    
    Returns:
        int: Duration in seconds
    """
    default_duration = SETTINGS.meeting.MEETING_DURATION
    
    print(f"\n⏱️  Default duration: {default_duration} seconds")
    custom = input(f"Press Enter to use default, or enter custom duration (seconds): ").strip()
    
    if not custom:
        return default_duration
    
    try:
        duration = int(custom)
        if duration <= 0:
            print(f"⚠️  Invalid duration. Using default: {default_duration}s")
            return default_duration
        return duration
    except ValueError:
        print(f"⚠️  Invalid input. Using default: {default_duration}s")
        return default_duration


def run_bot():
    """Main function to run the bot."""
    
    # Print welcome banner
    print_banner()
    print_instructions()
    
    # Get meeting details from user
    meet_url = get_meeting_url()
    duration = get_meeting_duration()
    
    print("\n" + "=" * 60)
    print("🚀 Starting bot...")
    print("=" * 60 + "\n")
    
    # Initialize Playwright
    with sync_playwright() as playwright:
        browser = None
        context = None
        page = None
        
        try:
            # Step 1: Launch browser
            logger.info("Initializing browser...")
            browser, context, page = browser_config.launch_browser(playwright)
            
            # Step 2: Create bot instance
            logger.info("Creating bot instance...")
            bot = MeetBot(page)
            
            # Step 3: Join meeting
            success = bot.join_meeting(meet_url, duration)
            
            if success:
                print("\n" + "=" * 60)
                print("✅ Bot completed successfully!")
                print("=" * 60)
            else:
                print("\n" + "=" * 60)
                print("❌ Bot encountered errors. Check logs above.")
                print("=" * 60)
                sys.exit(1)
        
        except KeyboardInterrupt:
            logger.warning("\n\n⚠️  Bot interrupted by user (Ctrl+C)")
            print("\n🛑 Shutting down gracefully...")
        
        except Exception as e:
            logger.error(f"\n❌ Fatal error: {str(e)}", exc_info=True)
            print("\n💥 An unexpected error occurred. Check logs above.")
            sys.exit(1)
        
        finally:
            # Step 4: Always cleanup browser
            if browser or context or page:
                logger.info("\nCleaning up browser resources...")
                browser_config.close_browser(browser, context, page)
                logger.success("Cleanup completed")
            
            print("\n👋 Goodbye!\n")


def main():
    """Entry point."""
    try:
        run_bot()
    except Exception as e:
        logger.critical(f"Critical error in main: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()