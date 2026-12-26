"""AI conversation and tool-use loop (OpenAI-compatible API, Groq by default)."""
import json

import openai

import config
import skills

MAX_TURNS = 4        # past exchanges kept as context
MAX_TOOL_ROUNDS = 5  # stops runaway tool loops


def tool_definitions():
    """Convert the skill registry to the OpenAI tool format."""
    return [{"type": "function",
             "function": {"name": s["name"], "description": s["description"],
                          "parameters": s["input_schema"]}}
            for s in skills.schemas()]


class Brain:
    def __init__(self, client=None):
        self.client = client or openai.OpenAI(
            api_key=config.API_KEY, base_url=config.BASE_URL, timeout=30)
        self.turns = []  # each turn is a complete list of messages

    def ask(self, text):
        turn = [{"role": "user", "content": text}]
        system = [{"role": "system", "content": config.SYSTEM_PROMPT}]
        history = [m for t in self.turns for m in t]

        for _ in range(MAX_TOOL_ROUNDS):
            choice = self.client.chat.completions.create(
                model=config.MODEL,
                max_completion_tokens=2000,
                messages=system + history + turn,
                tools=tool_definitions(),
            ).choices[0]
            message = choice.message
            spoken = (message.content or "").strip()

            if not message.tool_calls:
                if choice.finish_reason != "stop" or not spoken:
                    return spoken or f"I couldn't complete that one, {config.ADDRESS_AS}."
                turn.append({"role": "assistant", "content": spoken})
                self.turns = (self.turns + [turn])[-MAX_TURNS:]
                return spoken

            calls = message.tool_calls
            turn.append({"role": "assistant", "content": spoken, "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in calls]})
            for call in calls:
                try:
                    arguments = json.loads(call.function.arguments or "{}")
                    print(f"  [tool] {call.function.name} {arguments}")
                    output, _failed = skills.run(call.function.name, arguments)
                except json.JSONDecodeError:
                    output = "Error: the tool arguments were not valid JSON."
                turn.append({"role": "tool", "tool_call_id": call.id, "content": output})

        return f"That took too many steps, {config.ADDRESS_AS}. I've stopped."
