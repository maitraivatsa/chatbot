"""
NOVA Gemini AI Engine
Handles all communication with Google Gemini API.
"""

import json
import re
from google import genai
from config import Config


class GeminiEngine:
    """Core AI engine powered by Google Gemini."""

    def __init__(self):
        self.client = genai.Client(api_key=Config.GEMINI_API_KEY)
        self.model = Config.GEMINI_MODEL
        self.chat = None
        self._init_chat()

    def _init_chat(self):
        """Initialize a new chat session with system prompt."""
        self.chat = self.client.chats.create(
            model=self.model,
            config=genai.types.GenerateContentConfig(
                system_instruction=Config.SYSTEM_PROMPT,
                temperature=0.7,
                max_output_tokens=2048,
            ),
        )

    def process_message(self, user_message: str) -> dict:
        """
        Send a message to Gemini and parse the structured response.
        Returns a dict with 'action', 'params', and 'response'.
        """
        try:
            response = self.chat.send_message(user_message)
            raw_text = response.text.strip()

            # Parse JSON from the response
            parsed = self._parse_response(raw_text)
            return parsed

        except Exception as e:
            return {
                "action": "CHAT",
                "params": {},
                "response": f"I encountered an error: {str(e)}. Let me try again!",
                "error": True,
            }

    def _parse_response(self, raw_text: str) -> dict:
        """Parse the JSON response from Gemini, handling edge cases."""
        try:
            # Try direct JSON parse first
            # Remove markdown code fences if present
            cleaned = raw_text
            if cleaned.startswith("```"):
                cleaned = re.sub(r"^```(?:json)?\s*\n?", "", cleaned)
                cleaned = re.sub(r"\n?```\s*$", "", cleaned)

            parsed = json.loads(cleaned)

            # Validate required fields
            if "action" not in parsed:
                parsed["action"] = "CHAT"
            if "params" not in parsed:
                parsed["params"] = {}
            if "response" not in parsed:
                parsed["response"] = raw_text

            return parsed

        except json.JSONDecodeError:
            # If JSON parsing fails, treat as plain chat response
            return {
                "action": "CHAT",
                "params": {},
                "response": raw_text,
            }

    def reset_chat(self):
        """Reset the chat session (clear history)."""
        self._init_chat()

    def get_quick_response(self, prompt: str) -> str:
        """Get a quick one-off response without affecting chat history."""
        try:
            response = self.client.models.generate_content(
                model=self.model, contents=prompt
            )
            return response.text
        except Exception as e:
            return f"Error: {str(e)}"
