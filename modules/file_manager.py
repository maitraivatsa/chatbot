"""
NOVA File Manager Module
Handles basic file operations.
"""

import os
from config import Config


class FileManager:
    """Manages file creation, reading, and listing."""

    def __init__(self):
        self.base_dir = os.path.join(Config.BASE_DIR, "nova_files")
        os.makedirs(self.base_dir, exist_ok=True)

    def create_file(self, filename: str, content: str = "") -> dict:
        """Create a new text file."""
        try:
            # Sanitize filename
            safe_name = "".join(
                c for c in filename if c.isalnum() or c in "._- "
            ).strip()
            if not safe_name:
                safe_name = "untitled.txt"
            if "." not in safe_name:
                safe_name += ".txt"

            filepath = os.path.join(self.base_dir, safe_name)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

            return {
                "status": "success",
                "data": {
                    "filename": safe_name,
                    "path": filepath,
                    "size": len(content),
                },
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def read_file(self, filename: str) -> dict:
        """Read a file's contents."""
        try:
            filepath = os.path.join(self.base_dir, filename)
            if not os.path.exists(filepath):
                return {"status": "error", "error": f"File not found: {filename}"}

            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            return {
                "status": "success",
                "data": {"filename": filename, "content": content},
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def list_files(self, directory: str = None) -> dict:
        """List files in the nova_files directory."""
        try:
            target_dir = directory or self.base_dir
            if not os.path.exists(target_dir):
                return {"status": "error", "error": f"Directory not found: {target_dir}"}

            files = []
            for item in os.listdir(target_dir):
                item_path = os.path.join(target_dir, item)
                files.append(
                    {
                        "name": item,
                        "is_dir": os.path.isdir(item_path),
                        "size": (
                            os.path.getsize(item_path)
                            if os.path.isfile(item_path)
                            else None
                        ),
                    }
                )

            return {"status": "success", "data": {"files": files}}
        except Exception as e:
            return {"status": "error", "error": str(e)}
