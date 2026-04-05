"""
NOVA Alarm Manager Module
Handles alarms, timers, and reminders using background threads.
"""

import threading
import uuid
import time
import datetime


class AlarmManager:
    """Manages alarms and timers with background threading."""

    def __init__(self):
        self.alarms = {}  # id -> alarm_info
        self.triggered_alarms = []  # List of triggered alarm IDs

    def set_alarm(self, time_str: str, label: str = "Alarm") -> dict:
        """Set an alarm for a specific time (HH:MM format)."""
        try:
            # Parse the time string
            alarm_time = None
            for fmt in ["%H:%M", "%I:%M %p", "%I:%M%p", "%H:%M:%S"]:
                try:
                    parsed = datetime.datetime.strptime(time_str.strip(), fmt)
                    now = datetime.datetime.now()
                    alarm_time = now.replace(
                        hour=parsed.hour,
                        minute=parsed.minute,
                        second=0,
                        microsecond=0,
                    )
                    # If the time already passed today, set for tomorrow
                    if alarm_time <= now:
                        alarm_time += datetime.timedelta(days=1)
                    break
                except ValueError:
                    continue

            if alarm_time is None:
                return {
                    "status": "error",
                    "error": f"Could not parse time: {time_str}. Use HH:MM or HH:MM AM/PM format.",
                }

            alarm_id = str(uuid.uuid4())[:8]
            seconds_until = (alarm_time - datetime.datetime.now()).total_seconds()

            alarm_info = {
                "id": alarm_id,
                "time": alarm_time.strftime("%I:%M %p"),
                "label": label,
                "type": "alarm",
                "active": True,
            }
            self.alarms[alarm_id] = alarm_info

            # Start background thread
            timer = threading.Timer(seconds_until, self._trigger_alarm, args=[alarm_id])
            timer.daemon = True
            timer.start()
            alarm_info["_timer"] = timer

            return {
                "status": "success",
                "data": {
                    "alarm_id": alarm_id,
                    "time": alarm_info["time"],
                    "label": label,
                    "seconds_until": int(seconds_until),
                },
            }

        except Exception as e:
            return {"status": "error", "error": str(e)}

    def set_timer(self, duration_minutes: int, label: str = "Timer") -> dict:
        """Set a countdown timer for specified minutes."""
        try:
            if duration_minutes <= 0:
                return {"status": "error", "error": "Duration must be positive."}

            alarm_id = str(uuid.uuid4())[:8]
            seconds = duration_minutes * 60

            end_time = datetime.datetime.now() + datetime.timedelta(minutes=duration_minutes)

            alarm_info = {
                "id": alarm_id,
                "time": end_time.strftime("%I:%M %p"),
                "label": label,
                "type": "timer",
                "duration_minutes": duration_minutes,
                "active": True,
            }
            self.alarms[alarm_id] = alarm_info

            # Start background thread
            timer = threading.Timer(seconds, self._trigger_alarm, args=[alarm_id])
            timer.daemon = True
            timer.start()
            alarm_info["_timer"] = timer

            return {
                "status": "success",
                "data": {
                    "alarm_id": alarm_id,
                    "duration_minutes": duration_minutes,
                    "end_time": end_time.strftime("%I:%M %p"),
                    "label": label,
                },
            }

        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _trigger_alarm(self, alarm_id: str):
        """Called when an alarm/timer goes off."""
        if alarm_id in self.alarms:
            self.alarms[alarm_id]["active"] = False
            self.triggered_alarms.append(alarm_id)
            print(f"\n🔔 ALARM: {self.alarms[alarm_id]['label']} - {self.alarms[alarm_id]['time']}")

    def get_active_alarms(self) -> list:
        """Get all active alarms."""
        active = []
        for alarm_id, info in self.alarms.items():
            if info.get("active", False):
                active.append(
                    {
                        "id": info["id"],
                        "time": info["time"],
                        "label": info["label"],
                        "type": info["type"],
                    }
                )
        return active

    def get_triggered_alarms(self) -> list:
        """Get and clear triggered alarms (for polling)."""
        triggered = []
        for alarm_id in self.triggered_alarms:
            if alarm_id in self.alarms:
                info = self.alarms[alarm_id]
                triggered.append(
                    {
                        "id": info["id"],
                        "time": info["time"],
                        "label": info["label"],
                        "type": info["type"],
                    }
                )
        self.triggered_alarms.clear()
        return triggered

    def cancel_alarm(self, alarm_id: str) -> dict:
        """Cancel an alarm by ID."""
        if alarm_id in self.alarms:
            alarm_info = self.alarms[alarm_id]
            timer = alarm_info.get("_timer")
            if timer:
                timer.cancel()
            alarm_info["active"] = False
            return {
                "status": "success",
                "data": {"alarm_id": alarm_id, "cancelled": True},
            }
        return {"status": "error", "error": f"Alarm {alarm_id} not found."}
