"""
NOVA App Controller Module
Opens and closes Windows applications.
"""

import subprocess
import os


class AppController:
    """Controls opening and closing of Windows applications."""

    # Registry of common apps and their executable paths/names
    APP_REGISTRY = {
        "chrome": "chrome",
        "google chrome": "chrome",
        "browser": "chrome",
        "firefox": "firefox",
        "notepad": "notepad",
        "calculator": "calc",
        "calc": "calc",
        "paint": "mspaint",
        "word": "winword",
        "excel": "excel",
        "powerpoint": "powerpnt",
        "code": "code",
        "vs code": "code",
        "vscode": "code",
        "visual studio code": "code",
        "cmd": "cmd",
        "command prompt": "cmd",
        "terminal": "wt",
        "windows terminal": "wt",
        "powershell": "powershell",
        "explorer": "explorer",
        "file explorer": "explorer",
        "files": "explorer",
        "task manager": "taskmgr",
        "settings": "ms-settings:",
        "control panel": "control",
        "spotify": "spotify",
        "discord": "discord",
        "telegram": "telegram",
        "whatsapp": "whatsapp",
        "slack": "slack",
        "zoom": "zoom",
        "teams": "teams",
        "microsoft teams": "teams",
        "edge": "msedge",
        "microsoft edge": "msedge",
        "snipping tool": "snippingtool",
        "camera": "microsoft.windows.camera:",
        "photos": "microsoft.photos:",
        "mail": "outlook",
        "outlook": "outlook",
        "vlc": "vlc",
        "media player": "wmplayer",
        "wordpad": "wordpad",
    }

    def open_app(self, app_name: str) -> dict:
        """Open a Windows application by name."""
        app_name_lower = app_name.lower().strip()
        executable = self.APP_REGISTRY.get(app_name_lower, app_name_lower)

        try:
            if executable.endswith(":"):
                # UWP / Microsoft Store apps
                os.system(f"start {executable}")
            else:
                subprocess.Popen(
                    executable,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            return {
                "status": "success",
                "data": {"app": app_name, "action": "opened"},
            }
        except Exception as e:
            return {"status": "error", "error": f"Could not open {app_name}: {str(e)}"}

    def close_app(self, app_name: str) -> dict:
        """Close a Windows application by name."""
        app_name_lower = app_name.lower().strip()
        executable = self.APP_REGISTRY.get(app_name_lower, app_name_lower)

        # Map to process names for taskkill
        process_map = {
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "notepad": "notepad.exe",
            "calc": "Calculator.exe",
            "mspaint": "mspaint.exe",
            "code": "Code.exe",
            "msedge": "msedge.exe",
            "explorer": "explorer.exe",
            "cmd": "cmd.exe",
            "powershell": "powershell.exe",
            "spotify": "Spotify.exe",
            "discord": "Discord.exe",
            "vlc": "vlc.exe",
            "wmplayer": "wmplayer.exe",
        }

        process_name = process_map.get(executable, f"{executable}.exe")

        try:
            subprocess.run(
                ["taskkill", "/F", "/IM", process_name],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return {
                "status": "success",
                "data": {"app": app_name, "action": "closed"},
            }
        except Exception as e:
            return {
                "status": "error",
                "error": f"Could not close {app_name}: {str(e)}",
            }

    def list_running_apps(self) -> dict:
        """List currently running applications."""
        try:
            result = subprocess.run(
                ["tasklist", "/FO", "CSV", "/NH"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            lines = result.stdout.strip().split("\n")
            apps = set()
            for line in lines[:50]:  # Limit to 50
                parts = line.strip().strip('"').split('","')
                if parts:
                    name = parts[0].replace(".exe", "").replace('"', "")
                    if name and not name.startswith("svc") and len(name) > 2:
                        apps.add(name)

            return {
                "status": "success",
                "data": {"apps": sorted(list(apps))[:30]},
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
