"""
NOVA System Monitor Module
Provides system information like CPU, RAM, battery, and disk usage.
"""

import psutil
import platform
import socket
import datetime


class SystemMonitor:
    """Monitors system resources and information."""

    def get_all_info(self) -> dict:
        """Get comprehensive system information."""
        try:
            info = {
                "cpu": self._get_cpu_info(),
                "memory": self._get_memory_info(),
                "disk": self._get_disk_info(),
                "battery": self._get_battery_info(),
                "network": self._get_network_info(),
                "system": self._get_system_info(),
            }
            return {"status": "success", "data": info}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _get_cpu_info(self) -> dict:
        """Get CPU usage and info."""
        return {
            "usage_percent": psutil.cpu_percent(interval=1),
            "cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "frequency_mhz": (
                round(psutil.cpu_freq().current)
                if psutil.cpu_freq()
                else "N/A"
            ),
        }

    def _get_memory_info(self) -> dict:
        """Get RAM usage."""
        mem = psutil.virtual_memory()
        return {
            "total_gb": round(mem.total / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "available_gb": round(mem.available / (1024**3), 2),
            "usage_percent": mem.percent,
        }

    def _get_disk_info(self) -> dict:
        """Get disk usage."""
        disk = psutil.disk_usage("/")
        return {
            "total_gb": round(disk.total / (1024**3), 2),
            "used_gb": round(disk.used / (1024**3), 2),
            "free_gb": round(disk.free / (1024**3), 2),
            "usage_percent": round(disk.percent, 1),
        }

    def _get_battery_info(self) -> dict:
        """Get battery status."""
        battery = psutil.sensors_battery()
        if battery:
            return {
                "percent": round(battery.percent),
                "plugged_in": battery.power_plugged,
                "time_left": (
                    str(datetime.timedelta(seconds=battery.secsleft))
                    if battery.secsleft > 0
                    else "Charging" if battery.power_plugged else "N/A"
                ),
            }
        return {"percent": "N/A", "plugged_in": "N/A", "time_left": "N/A"}

    def _get_network_info(self) -> dict:
        """Get network information."""
        try:
            hostname = socket.gethostname()
            ip_address = socket.gethostbyname(hostname)
            return {"hostname": hostname, "ip_address": ip_address}
        except Exception:
            return {"hostname": "N/A", "ip_address": "N/A"}

    def _get_system_info(self) -> dict:
        """Get OS and system details."""
        return {
            "os": platform.system(),
            "os_version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "uptime": self._get_uptime(),
        }

    def _get_uptime(self) -> str:
        """Get system uptime."""
        try:
            boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.datetime.now() - boot_time
            hours, remainder = divmod(int(uptime.total_seconds()), 3600)
            minutes, _ = divmod(remainder, 60)
            return f"{hours}h {minutes}m"
        except Exception:
            return "N/A"
