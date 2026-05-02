import logging

from groq import Groq

import config

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are a helpful voice assistant running on a Raspberry Pi. "
    "Keep responses under 3 sentences. Be concise. "
    "No markdown, no lists, plain conversational text only."
)


class Assistant:
    def __init__(self) -> None:
        self.client: Groq = Groq(api_key=config.GROQ_API_KEY)
        self.history: list[dict[str, str]] = []

    def chat(self, user_message: str) -> str:
        """Send a message, get a reply, and maintain rolling conversation history."""
        self.history.append({"role": "user", "content": user_message})

        messages: list[dict[str, str]] = [{"role": "system", "content": _SYSTEM_PROMPT}] + self.history

        response = self.client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=200,
        )

        reply: str = response.choices[0].message.content.strip()
        self.history.append({"role": "assistant", "content": reply})

        # Keep only the last MAX_HISTORY_TURNS pairs (2 messages per turn)
        max_messages: int = config.MAX_HISTORY_TURNS * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

        logger.info(f"LLM response: '{reply}'")
        return reply

    def clear_history(self) -> None:
        """Reset conversation history."""
        self.history = []
        logger.info("Conversation history cleared.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

    assistant = Assistant()
    logger.info("LLM test — type messages, enter 'quit' to exit, 'clear' to reset history.")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "quit":
            break
        if user_input.lower() == "clear":
            assistant.clear_history()
            continue
        if not user_input:
            continue
        reply = assistant.chat(user_input)
        print(f"Assistant: {reply}")
