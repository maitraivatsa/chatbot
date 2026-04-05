"""
NOVA Screenshot Module
Takes and saves screenshots.
"""

import os
import datetime
from config import Config

try:
    from PIL import ImageGrab
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


class ScreenshotTaker:
    """Takes screenshots and saves them to the screenshots directory."""

    def __init__(self):
        self.save_dir = Config.SCREENSHOTS_DIR
        os.makedirs(self.save_dir, exist_ok=True)

    def take(self) -> dict:
        """Take a screenshot and save it."""
        if not PIL_AVAILABLE:
            return {
                "status": "error",
                "error": "Pillow library not installed. Run: pip install Pillow",
            }

        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            filepath = os.path.join(self.save_dir, filename)

            screenshot = ImageGrab.grab()
            screenshot.save(filepath)

            return {
                "status": "success",
                "data": {
                    "filename": filename,
                    "path": filepath,
                    "size": os.path.getsize(filepath),
                },
            }
        except Exception as e:
            return {"status": "error", "error": f"Screenshot failed: {str(e)}"}
