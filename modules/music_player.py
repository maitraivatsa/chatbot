"""
NOVA Music Player Module
Plays music via YouTube or local files.
"""

import webbrowser
import urllib.parse


class MusicPlayer:
    """Plays music by searching YouTube or opening local files."""

    def play(self, query: str) -> dict:
        """Search and play music on YouTube."""
        if not query:
            return {"status": "error", "error": "No song or query provided."}

        try:
            # URL-encode the search query
            encoded_query = urllib.parse.quote(query)
            url = f"https://www.youtube.com/results?search_query={encoded_query}"
            webbrowser.open(url)

            return {
                "status": "success",
                "data": {"query": query, "platform": "YouTube", "action": "playing"},
            }
        except Exception as e:
            return {"status": "error", "error": f"Could not play music: {str(e)}"}

    def play_local(self, file_path: str) -> dict:
        """Play a local audio file."""
        import os

        if not os.path.exists(file_path):
            return {"status": "error", "error": f"File not found: {file_path}"}

        try:
            os.startfile(file_path)
            return {
                "status": "success",
                "data": {
                    "file": file_path,
                    "platform": "Local",
                    "action": "playing",
                },
            }
        except Exception as e:
            return {
                "status": "error",
                "error": f"Could not play local file: {str(e)}",
            }
