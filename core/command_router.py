"""
NOVA Command Router
Routes parsed AI intents to the correct feature module.
"""

import datetime
from modules.app_controller import AppController
from modules.email_sender import EmailSender
from modules.music_player import MusicPlayer
from modules.alarm_manager import AlarmManager
from modules.web_search import WebSearch
from modules.system_monitor import SystemMonitor
from modules.screenshot import ScreenshotTaker
from modules.file_manager import FileManager


class CommandRouter:
    """Routes commands from Gemini AI to appropriate feature modules."""

    def __init__(self):
        self.app_controller = AppController()
        self.email_sender = EmailSender()
        self.music_player = MusicPlayer()
        self.alarm_manager = AlarmManager()
        self.web_search = WebSearch()
        self.system_monitor = SystemMonitor()
        self.screenshot_taker = ScreenshotTaker()
        self.file_manager = FileManager()

    def execute(self, action: str, params: dict) -> dict:
        """
        Execute a command based on the action type.
        Returns a result dict with status and optional data.
        """
        action = action.upper().strip()

        try:
            if action == "CHAT":
                return {"status": "success", "data": None}

            elif action == "OPEN_APP":
                app_name = params.get("app_name", "")
                result = self.app_controller.open_app(app_name)
                return result

            elif action == "CLOSE_APP":
                app_name = params.get("app_name", "")
                result = self.app_controller.close_app(app_name)
                return result

            elif action == "LIST_APPS":
                result = self.app_controller.list_running_apps()
                return result

            elif action == "PLAY_MUSIC":
                query = params.get("query", "")
                result = self.music_player.play(query)
                return result

            elif action == "SEND_EMAIL":
                to = params.get("to", "")
                subject = params.get("subject", "")
                body = params.get("body", "")
                result = self.email_sender.send(to, subject, body)
                return result

            elif action == "SET_ALARM":
                time_str = params.get("time", "")
                label = params.get("label", "Alarm")
                result = self.alarm_manager.set_alarm(time_str, label)
                return result

            elif action == "SET_TIMER":
                duration = params.get("duration_minutes", 5)
                label = params.get("label", "Timer")
                result = self.alarm_manager.set_timer(int(duration), label)
                return result

            elif action == "WEB_SEARCH":
                query = params.get("query", "")
                result = self.web_search.search(query)
                return result

            elif action == "OPEN_WEBSITE":
                url = params.get("url", "")
                result = self.web_search.open_website(url)
                return result

            elif action == "SYSTEM_INFO":
                result = self.system_monitor.get_all_info()
                return result

            elif action == "SCREENSHOT":
                result = self.screenshot_taker.take()
                return result

            elif action == "CREATE_FILE":
                filename = params.get("filename", "untitled.txt")
                content = params.get("content", "")
                result = self.file_manager.create_file(filename, content)
                return result

            elif action == "DATE_TIME":
                now = datetime.datetime.now()
                return {
                    "status": "success",
                    "data": {
                        "date": now.strftime("%A, %B %d, %Y"),
                        "time": now.strftime("%I:%M %p"),
                    },
                }

            else:
                return {"status": "success", "data": None}

        except Exception as e:
            return {"status": "error", "error": str(e)}

    def get_active_alarms(self) -> list:
        """Get list of active alarms."""
        return self.alarm_manager.get_active_alarms()

    def cancel_alarm(self, alarm_id: str) -> dict:
        """Cancel an alarm by ID."""
        return self.alarm_manager.cancel_alarm(alarm_id)
