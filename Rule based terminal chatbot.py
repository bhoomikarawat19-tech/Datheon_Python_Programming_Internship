# -*- coding: utf-8 -*-
"""
Created on Wed Nov 30, 19:59:52 2026

@author: bhoomika
"""

import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List


class TerminalAssistant:
    """Modular command-line assistant with persistent memory, commands, and logging."""

    def __init__(self, memory_file: str = "assistant_memory.json", log_file: str = "assistant.log"):
        self.memory_file = Path(memory_file)
        self.log_file = Path(log_file)
        self._setup_logging()
        self.state = self._load_memory()

    def _setup_logging(self) -> None:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)s | %(message)s",
            handlers=[
                logging.FileHandler(self.log_file, encoding="utf-8"),
            ],
        )
        self.logger = logging.getLogger("TerminalAssistant")

    def _default_state(self) -> Dict:
        return {
            "user_name": "Intern",
            "notes": [],
            "history": [],
            "created_at": datetime.now().isoformat(),
        }

    def _load_memory(self) -> Dict:
        if not self.memory_file.exists():
            state = self._default_state()
            self._save_memory(state)
            return state

        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                default = self._default_state()
                default.update(data)
                return default
        except (json.JSONDecodeError, OSError) as exc:
            self.logger.warning("Failed to load memory file, resetting state: %s", exc)
            state = self._default_state()
            self._save_memory(state)
            return state

    def _save_memory(self, state: Dict | None = None) -> None:
        target = state if state is not None else self.state
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(target, f, indent=2, ensure_ascii=False)

    def _record_turn(self, role: str, content: str) -> None:
        self.state["history"].append(
            {
                "role": role,
                "content": content,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
        self._save_memory()

    @staticmethod
    def _evaluate_safe_math(expression: str) -> str:
        cleaned = expression.replace("^", "**").strip()
        if not re.fullmatch(r"[0-9+\-*/().%\s*]+", cleaned):
            return "Invalid math expression. Only numbers and basic operators (+, -, *, /, %, **) are allowed."
        try:
            result = eval(cleaned, {"__builtins__": {}}, {})
            return f"Result: {result}"
        except ZeroDivisionError:
            return "Error: Division by zero is not allowed."
        except Exception as exc:
            return f"Could not evaluate expression: {exc}"

    def handle_command(self, user_input: str) -> tuple[bool, str]:
        """Process slash commands. Returns (should_continue, response_text)."""
        parts = user_input.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd in ("/exit", "/quit"):
            return False, f"Goodbye, {self.state['user_name']}! Session saved."

        if cmd == "/help":
            help_text = (
                "Available Commands:\n"
                "  /help              - Show this command list\n"
                "  /name <your_name>  - Set your display name\n"
                "  /note <text>       - Save a quick study/task note\n"
                "  /notes             - List all saved notes\n"
                "  /clear-notes       - Delete all saved notes\n"
                "  /calc <expr>       - Evaluate a math expression (e.g., /calc (15 + 25) * 3)\n"
                "  /history [n]       - Show last n messages (default: 6)\n"
                "  /exit              - Quit the assistant"
            )
            return True, help_text

        if cmd == "/name":
            if not arg:
                return True, f"Current name: {self.state['user_name']}. Usage: /name <Name>"
            self.state["user_name"] = arg
            self._save_memory()
            return True, f"Name updated to '{arg}'."

        if cmd == "/note":
            if not arg:
                return True, "Usage: /note <your note text>"
            note_entry = {
                "text": arg,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            self.state["notes"].append(note_entry)
            self._save_memory()
            return True, f"Note saved (#{len(self.state['notes'])})."

        if cmd == "/notes":
            notes: List[Dict] = self.state.get("notes", [])
            if not notes:
                return True, "No notes saved yet. Use /note <text> to add one."
            lines = [f"{idx + 1}. [{n['created_at']}] {n['text']}" for idx, n in enumerate(notes)]
            return True, "Saved Notes:\n" + "\n".join(lines)

        if cmd == "/clear-notes":
            self.state["notes"] = []
            self._save_memory()
            return True, "All saved notes cleared."

        if cmd == "/calc":
            if not arg:
                return True, "Usage: /calc <expression>"
            return True, self._evaluate_safe_math(arg)

        if cmd == "/history":
            limit = 6
            if arg:
                if arg.isdigit() and int(arg) > 0:
                    limit = int(arg)
                else:
                    return True, "Usage: /history [positive_number]"
            recent = self.state["history"][-limit:]
            if not recent:
                return True, "No conversation history yet."
            lines = [f"[{item['timestamp']}] {item['role'].upper()}: {item['content']}" for item in recent]
            return True, "Recent History:\n" + "\n".join(lines)

        return True, f"Unknown command '{cmd}'. Type /help for supported commands."

    def generate_reply(self, prompt: str) -> str:
        """Rule-based + intent-aware response generator for offline terminal use."""
        text = prompt.strip()
        lower = text.lower()
        name = self.state["user_name"]

        if any(greeting in lower for greeting in ("hello", "hi", "hey", "namaste","good morning","good afternoon")):
            return f"Hi {name}! How can I help you with your Python tasks or study today?"

        if "time" in lower or "date" in lower:
            now = datetime.now().strftime("%A, %d %B %Y, %I:%M %p")
            return f"Current date and time: {now}"

        if lower.startswith("calculate ") or lower.startswith("calc "):
            expr = text.split(" ", 1)[1]
            return self._evaluate_safe_math(expr)

        if "python" in lower:
            return (
                "Python tip: Keep functions focused on a single responsibility, "
                "use type hints for clarity, and wrap file/network I/O in explicit exception blocks."
            )

        if "note" in lower:
            count = len(self.state.get("notes", []))
            return f"You currently have {count} saved note(s). Use '/note <text>' to add or '/notes' to view."

        return (
            f"Got it, {name}. You said: \"{text}\". "
            "Try '/calc <expression>', '/note <text>', or '/help' to see built-in tools."
        )

    def run(self) -> None:
        print("=" * 60)
        print("Python Terminal Assistant Ready! Type /help for commands.")
        print("=" * 60)

        while True:
            try:
                user_input = input(f"\n[{self.state['user_name']}] > ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nSession interrupted. Saving memory and exiting...")
                self._save_memory()
                break

            if not user_input:
                continue

            self._record_turn("user", user_input)
            self.logger.info("USER (%s): %s", self.state["user_name"], user_input)

            if user_input.startswith("/"):
                keep_running, output = self.handle_command(user_input)
            else:
                keep_running, output = True, self.generate_reply(user_input)

            self._record_turn("assistant", output)
            self.logger.info("ASSISTANT: %s", output.replace("\n", " | "))
            print(f"\nAssistant:\n{output}")

            if not keep_running:
                break


def main() -> None:
    os.makedirs(".", exist_ok=True)
    assistant = TerminalAssistant()
    assistant.run()


if __name__ == "__main__":
    main()