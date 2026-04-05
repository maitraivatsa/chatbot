"""
NOVA Local Command Handler
Handles common commands locally without calling Gemini API.
Saves API quota for complex/conversational queries.
"""

import re
import random
import datetime
import platform


class LocalCommandHandler:
    """Intercepts common commands and handles them locally."""

    def __init__(self):
        self.greetings = [
            "Hey there! I'm NOVA, your AI assistant. How can I help you today? 😊",
            "Hello! NOVA here, ready to assist you! What can I do for you?",
            "Hi! Welcome back! I'm NOVA — your personal AI assistant. What do you need?",
            "Hey! Good to see you! I'm NOVA, how can I help?",
            "Hello! I'm NOVA, your virtual assistant. Ask me anything or give me a command!",
        ]

        self.goodbyes = [
            "Goodbye! Have a great day! 👋",
            "See you later! Don't hesitate to call me when you need help!",
            "Bye bye! Take care! 😊",
            "See you soon! NOVA signing off!",
            "Goodbye! It was nice talking to you!",
        ]

        self.thanks_responses = [
            "You're welcome! Happy to help! 😊",
            "No problem at all! That's what I'm here for!",
            "Glad I could help! Anything else you need?",
            "Anytime! Feel free to ask me anything!",
            "You're welcome! Let me know if there's anything else!",
        ]

        self.how_are_you = [
            "I'm doing great, thanks for asking! Ready to help you with anything! 😊",
            "I'm running smoothly! All systems operational. How about you?",
            "Fantastic! I'm always ready and at your service!",
            "I'm doing wonderful! Thanks for checking in. How can I assist you?",
        ]

        self.jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
            "Why did the developer go broke? Because he used up all his cache! 💰",
            "There are only 10 types of people in the world: those who understand binary and those who don't! 🤓",
            "Why do Python programmers have low self-esteem? Because they're constantly comparing themselves to __others__.",
            "A SQL query walks into a bar, sees two tables, and asks: 'Can I join you?' 🍺",
            "Why was the JavaScript developer sad? Because he didn't Node how to Express himself! 😄",
            "What's a computer's favorite snack? Microchips! 🍟",
            "Why did the programmer quit his job? Because he didn't get arrays! (a raise) 💸",
            "How do trees access the internet? They log in! 🌲",
            "What do you call a computer that sings? A-Dell! 🎵",
            "Why do Java developers wear glasses? Because they can't C#! 👓",
            "What is a computer's least favorite food? Spam! 📧",
        ]

        self.fun_facts = [
            "Fun fact: The first computer programmer was Ada Lovelace, who wrote the first algorithm in 1843! 👩‍💻",
            "Fun fact: There are approximately 700 programming languages in the world! 🌍",
            "Fun fact: The first computer virus was created in 1983 and was called 'Elk Cloner'! 🦠",
            "Fun fact: Python is named after Monty Python, not the snake! 🐍",
            "Fun fact: The first 1GB hard drive weighed about 550 pounds and cost $40,000 in 1980! 💾",
            "Fun fact: About 90% of the world's data was generated in just the last 2 years! 📊",
            "Fun fact: The first email was sent by Ray Tomlinson to himself in 1971! 📧",
            "Fun fact: The average person spends about 7 hours a day on the internet! 🌐",
            "Fun fact: Google processes over 8.5 billion searches per day! 🔍",
            "Fun fact: The first website ever created is still online at info.cern.ch! 🖥️",
        ]

        self.motivational = [
            "Believe in yourself! Every expert was once a beginner. Keep coding, keep learning! 💪",
            "The only way to do great work is to love what you do. — Steve Jobs ✨",
            "Code is like humor. When you have to explain it, it's bad. Keep it clean and simple! 🧹",
            "Success is not final, failure is not fatal: it is the courage to continue that counts. — Winston Churchill 🏆",
            "Don't worry about failure; you only have to be right once! — Drew Houston 🎯",
            "The best time to plant a tree was 20 years ago. The second best time is now. Start building! 🌱",
        ]

        # App name patterns for matching
        self.app_patterns = {
            r'\b(chrome|google chrome|browser)\b': 'chrome',
            r'\b(notepad|text editor)\b': 'notepad',
            r'\b(calculator|calc)\b': 'calculator',
            r'\b(paint|mspaint)\b': 'paint',
            r'\b(cmd|command prompt|terminal)\b': 'cmd',
            r'\b(powershell)\b': 'powershell',
            r'\b(explorer|file explorer|files|my computer)\b': 'explorer',
            r'\b(vs\s*code|visual studio code|vscode)\b': 'vs code',
            r'\b(task manager)\b': 'task manager',
            r'\b(settings)\b': 'settings',
            r'\b(control panel)\b': 'control panel',
            r'\b(edge|microsoft edge)\b': 'edge',
            r'\b(firefox)\b': 'firefox',
            r'\b(spotify)\b': 'spotify',
            r'\b(discord)\b': 'discord',
            r'\b(telegram)\b': 'telegram',
            r'\b(vlc)\b': 'vlc',
            r'\b(word|microsoft word)\b': 'word',
            r'\b(excel|microsoft excel)\b': 'excel',
            r'\b(powerpoint)\b': 'powerpoint',
            r'\b(outlook|mail)\b': 'outlook',
            r'\b(zoom)\b': 'zoom',
            r'\b(teams|microsoft teams)\b': 'teams',
            r'\b(snipping tool|snip)\b': 'snipping tool',
            r'\b(camera)\b': 'camera',
            r'\b(whatsapp)\b': 'whatsapp',
            r'\b(slack)\b': 'slack',
        }

    def try_handle(self, message: str) -> dict | None:
        """
        Try to handle the message locally.
        Returns a response dict if handled, None if should be sent to Gemini.
        """
        msg = message.lower().strip()

        # === Greetings ===
        if self._matches_any(msg, [
            r'^(hi|hello|hey|hola|howdy|yo|sup|hii+|helo+|namaste)[\s!.?]*$',
            r'^(good\s*(morning|afternoon|evening|night))[\s!.?]*$',
            r'^hey\s*nova[\s!.?]*$',
            r'^hello\s*nova[\s!.?]*$',
            r'^hi\s*nova[\s!.?]*$',
        ]):
            return self._chat_response(random.choice(self.greetings))

        # === Goodbyes ===
        if self._matches_any(msg, [
            r'^(bye|goodbye|see\s*you|tata|good\s*night|cya|later)[\s!.?]*$',
            r'^(bye\s*bye|bye\s*nova)[\s!.?]*$',
        ]):
            return self._chat_response(random.choice(self.goodbyes))

        # === Thank you ===
        if self._matches_any(msg, [
            r'^(thanks?|thank\s*you|thankyou|thx|ty|thanks?\s*a\s*lot)[\s!.?]*$',
            r'^(thanks?\s*nova)[\s!.?]*$',
        ]):
            return self._chat_response(random.choice(self.thanks_responses))

        # === How are you ===
        if self._matches_any(msg, [
            r'how\s*are\s*you',
            r"how'?s\s*it\s*going",
            r'how\s*do\s*you\s*do',
            r"what'?s\s*up",
            r"how'?s\s*everything",
        ]):
            return self._chat_response(random.choice(self.how_are_you))

        # === Who are you / What's your name ===
        if self._matches_any(msg, [
            r'who\s*are\s*you',
            r"what'?s?\s*your\s*name",
            r'what\s*are\s*you',
            r'introduce\s*yourself',
            r'tell\s*me\s*about\s*yourself',
        ]):
            return self._chat_response(
                "I'm **NOVA** — Neural Operations Voice Assistant! 🚀 "
                "I'm an AI-powered virtual assistant built with Python, Flask, and Google Gemini AI. "
                "I can chat with you, open apps, play music, set alarms, send emails, search the web, "
                "monitor your system, and much more! Just type or use voice commands to get started."
            )

        # === What can you do ===
        if self._matches_any(msg, [
            r'what\s*can\s*you\s*do',
            r'what\s*are\s*your\s*(features|capabilities|abilities)',
            r'help\s*me',
            r'^help$',
            r'show\s*(me\s*)?(your\s*)?commands',
        ]):
            return self._chat_response(
                "Here's what I can do:\n\n"
                "💬 **Chat** — Ask me anything!\n"
                "🖥️ **Open/Close Apps** — \"Open Chrome\", \"Close Notepad\"\n"
                "🎵 **Play Music** — \"Play Shape of You\"\n"
                "🔍 **Web Search** — \"Search for Python tutorials\"\n"
                "⏰ **Alarms & Timers** — \"Set alarm for 7:30 AM\", \"Set timer for 5 minutes\"\n"
                "📧 **Send Email** — \"Send email to user@gmail.com about meeting\"\n"
                "📸 **Screenshot** — \"Take a screenshot\"\n"
                "📊 **System Info** — \"What's my CPU usage?\", \"Battery level\"\n"
                "🌐 **Open Websites** — \"Open youtube.com\"\n"
                "📝 **Create Files** — \"Create a file called notes.txt\"\n"
                "🕐 **Date & Time** — \"What time is it?\"\n"
                "😄 **Jokes & Fun** — \"Tell me a joke\"\n\n"
                "You can also use **voice commands** by clicking the microphone button or pressing **Ctrl+M**!"
            )

        # === Jokes ===
        if self._matches_any(msg, [
            r'tell\s*(me\s*)?(a\s*)?joke',
            r'make\s*me\s*laugh',
            r'say\s*something\s*funny',
            r'joke\s*please',
            r'^joke$',
            r'funny',
        ]):
            return self._chat_response(random.choice(self.jokes))

        # === Fun facts ===
        if self._matches_any(msg, [
            r'(tell|give)\s*(me\s*)?(a\s*)?fact',
            r'fun\s*fact',
            r'random\s*fact',
            r'interesting\s*fact',
            r'did\s*you\s*know',
        ]):
            return self._chat_response(random.choice(self.fun_facts))

        # === Motivation ===
        if self._matches_any(msg, [
            r'motivat',
            r'inspire',
            r'encourage',
            r'feeling\s*(sad|down|low|bad)',
            r'cheer\s*me\s*up',
            r'motivational\s*quote',
        ]):
            return self._chat_response(random.choice(self.motivational))

        # === Date and Time ===
        if self._matches_any(msg, [
            r'what\s*(time|date)',
            r'current\s*(time|date)',
            r"what'?s?\s*the\s*(time|date)",
            r'tell\s*(me\s*)?the\s*(time|date)',
            r'^time$',
            r'^date$',
            r'what\s*day\s*is\s*(it|today)',
            r'today.s\s*date',
        ]):
            now = datetime.datetime.now()
            time_str = now.strftime("%I:%M %p")
            date_str = now.strftime("%A, %B %d, %Y")
            return {
                "action": "DATE_TIME",
                "params": {},
                "response": f"It's **{time_str}** on **{date_str}** 🕐",
            }

        # === Open App ===
        open_match = re.match(r'(?:open|launch|start|run)\s+(.+)', msg)
        if open_match:
            app_input = open_match.group(1).strip().rstrip('.!?')
            app_name = self._resolve_app_name(app_input)
            return {
                "action": "OPEN_APP",
                "params": {"app_name": app_name},
                "response": f"Opening **{app_name}** for you! 🚀",
            }

        # === Close App ===
        close_match = re.match(r'(?:close|quit|exit|stop|kill|end)\s+(.+)', msg)
        if close_match:
            app_input = close_match.group(1).strip().rstrip('.!?')
            app_name = self._resolve_app_name(app_input)
            return {
                "action": "CLOSE_APP",
                "params": {"app_name": app_name},
                "response": f"Closing **{app_name}**! ✅",
            }

        # === Play Music ===
        play_match = re.match(r'(?:play|play\s+me|play\s+the\s+song)\s+(.+)', msg)
        if play_match:
            query = play_match.group(1).strip().rstrip('.!?')
            return {
                "action": "PLAY_MUSIC",
                "params": {"query": query},
                "response": f"Playing **{query}** on YouTube! 🎵",
            }

        # === Web Search ===
        search_match = re.match(r'(?:search|search\s+for|google|look\s+up|find)\s+(.+)', msg)
        if search_match:
            query = search_match.group(1).strip().rstrip('.!?')
            return {
                "action": "WEB_SEARCH",
                "params": {"query": query},
                "response": f"Searching for **{query}** on Google! 🔍",
            }

        # === Open Website ===
        url_match = re.match(r'(?:open|go\s+to|visit|navigate\s+to)\s+((?:https?://)?(?:www\.)?[\w.-]+\.\w{2,}(?:/\S*)?)', msg)
        if url_match:
            url = url_match.group(1).strip()
            return {
                "action": "OPEN_WEBSITE",
                "params": {"url": url},
                "response": f"Opening **{url}** in your browser! 🌐",
            }

        # === Screenshot ===
        if self._matches_any(msg, [
            r'(?:take|capture|grab)\s*(?:a\s*)?screenshot',
            r'screenshot',
            r'screen\s*capture',
            r'screen\s*shot',
            r'snap\s*(?:the\s*)?screen',
            r'print\s*screen',
        ]):
            return {
                "action": "SCREENSHOT",
                "params": {},
                "response": "Taking a screenshot now! 📸",
            }

        # === System Info ===
        if self._matches_any(msg, [
            r'system\s*info',
            r'system\s*status',
            r'cpu\s*(usage|info|status)',
            r'ram\s*(usage|info|status)',
            r'memory\s*(usage|info|status)',
            r'battery\s*(level|status|info|percentage|percent)',
            r'disk\s*(usage|space|info|status)',
            r"how'?s?\s*my\s*(system|computer|pc|laptop)",
            r'device\s*info',
            r"what'?s?\s*my\s*(battery|cpu|ram|memory|disk)",
        ]):
            return {
                "action": "SYSTEM_INFO",
                "params": {},
                "response": "Here's your system information! 📊",
            }

        # === Set Alarm ===
        alarm_match = re.match(
            r'set\s+(?:an?\s+)?alarm\s+(?:for\s+)?(\d{1,2}[:.]\d{2}\s*(?:am|pm)?)',
            msg, re.IGNORECASE
        )
        if alarm_match:
            time_str = alarm_match.group(1).strip().replace('.', ':')
            return {
                "action": "SET_ALARM",
                "params": {"time": time_str, "label": "Alarm"},
                "response": f"Alarm set for **{time_str}**! I'll notify you when it's time! ⏰",
            }

        # === Set Timer ===
        timer_match = re.match(
            r'set\s+(?:a\s+)?timer\s+(?:for\s+)?(\d+)\s*(min|minute|minutes|sec|second|seconds|hour|hours|hr|hrs)',
            msg, re.IGNORECASE
        )
        if timer_match:
            amount = int(timer_match.group(1))
            unit = timer_match.group(2).lower()
            if unit.startswith('sec'):
                minutes = max(1, amount // 60) if amount >= 60 else 1
                label = f"{amount} second timer"
            elif unit.startswith('hour') or unit.startswith('hr'):
                minutes = amount * 60
                label = f"{amount} hour timer"
            else:
                minutes = amount
                label = f"{amount} minute timer"
            return {
                "action": "SET_TIMER",
                "params": {"duration_minutes": minutes, "label": label},
                "response": f"Timer set for **{label}**! ⏱️",
            }

        # === Create File ===
        file_match = re.match(
            r'(?:create|make|new)\s+(?:a\s+)?file\s+(?:called|named|with\s+name)?\s*(.+)',
            msg, re.IGNORECASE
        )
        if file_match:
            filename = file_match.group(1).strip().rstrip('.!?')
            # Check if content is specified
            content = ""
            content_match = re.match(r'(.+?)\s+(?:with\s+(?:content|text)\s+)(.+)', filename)
            if content_match:
                filename = content_match.group(1)
                content = content_match.group(2)
            return {
                "action": "CREATE_FILE",
                "params": {"filename": filename, "content": content},
                "response": f"Creating file **{filename}**! 📝",
            }

        # === List running apps ===
        if self._matches_any(msg, [
            r'list\s*(running\s*)?(apps|applications|programs|processes)',
            r'running\s*(apps|applications|programs)',
            r'what.s\s*running',
            r'show\s*(running\s*)?(apps|applications|programs)',
        ]):
            return {
                "action": "LIST_APPS",
                "params": {},
                "response": "Here are the currently running applications! 📋",
            }

        # === Simple Math ===
        math_match = re.match(
            r"(?:what'?s?|calculate|solve|compute)?\s*(\d+(?:\.\d+)?)\s*([+\-*/x×÷%^])\s*(\d+(?:\.\d+)?)",
            msg
        )
        if math_match:
            a = float(math_match.group(1))
            op = math_match.group(2)
            b = float(math_match.group(3))
            try:
                if op in ('+',):
                    result = a + b
                elif op in ('-',):
                    result = a - b
                elif op in ('*', 'x', '×'):
                    result = a * b
                elif op in ('/', '÷'):
                    result = a / b if b != 0 else "undefined (division by zero)"
                elif op == '%':
                    result = a % b if b != 0 else "undefined"
                elif op == '^':
                    result = a ** b
                else:
                    return None

                # Format nicely
                if isinstance(result, float) and result == int(result):
                    result = int(result)
                return self._chat_response(f"The answer is **{result}** 🧮")
            except Exception:
                return None

        # === Who made you / creator ===
        if self._matches_any(msg, [
            r'who\s*(made|created|built|developed)\s*(you|nova)',
            r'who\s*is\s*your\s*(creator|developer|maker)',
            r'your\s*creator',
        ]):
            return self._chat_response(
                "I was built as a portfolio project by a talented Data Science student! "
                "I'm powered by **Python**, **Flask**, **Google Gemini AI**, and the **Web Speech API**. "
                "Pretty cool, right? 😎"
            )

        # === Compliments ===
        if self._matches_any(msg, [
            r"you'?r?e?\s*(awesome|amazing|great|cool|best|smart|intelligent|wonderful)",
            r'i\s*love\s*you',
            r'nice\s*(work|job)',
            r'well\s*done',
            r'good\s*(job|work|bot)',
        ]):
            responses = [
                "Aww, thank you! You're pretty awesome yourself! 😊",
                "That means a lot! I'll keep doing my best for you! 💪",
                "You're making me blush! (If I could blush) 😄",
                "Thanks! I'm here to make your life easier! ✨",
            ]
            return self._chat_response(random.choice(responses))

        # === Not matched — send to Gemini ===
        return None

    def _matches_any(self, text: str, patterns: list) -> bool:
        """Check if text matches any of the given regex patterns."""
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False

    def _resolve_app_name(self, app_input: str) -> str:
        """Resolve a user's app reference to a known app name."""
        for pattern, name in self.app_patterns.items():
            if re.search(pattern, app_input, re.IGNORECASE):
                return name
        return app_input

    def _chat_response(self, text: str) -> dict:
        """Create a CHAT action response."""
        return {
            "action": "CHAT",
            "params": {},
            "response": text,
        }
