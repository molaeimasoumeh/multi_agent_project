
import json

import httpx


class OllamaClient:

    NUM_CTX = 16384
    NUM_PREDICT = 1024

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = 300.0

    def check_connection(self) -> bool:

        try:
            response = httpx.get(
                f"{self.base_url}/api/tags",
                timeout=10.0
            )

            response.raise_for_status()

            models = response.json().get("models", [])

            available_models = [
                model.get("name", "")
                for model in models
            ]

            print("Requested model:", repr(self.model))
            print("Available models:", available_models)

            model_exists = any(
                name.strip() == self.model.strip()
                for name in available_models
            )

            print("Model available:", model_exists)

            return model_exists

        except (httpx.HTTPError, ValueError) as error:
            print(
                "Ollama connection check failed:",
                repr(error)
            )
            return False

    def _validate_messages(self, messages: list[dict]):

        if not isinstance(messages, list) or not messages:
            raise ValueError(
                "Messages must be a non-empty list."
            )

        for index, message in enumerate(messages):

            if not isinstance(message, dict):
                raise ValueError(
                    f"Message at index {index} must be a dictionary."
                )

            if not isinstance(message.get("role"), str):
                raise ValueError(
                    f"Message at index {index} has no valid role."
                )

            if not isinstance(message.get("content", ""), str):
                raise ValueError(
                    f"Message content at index {index} must be a string."
                )

    def _is_context_error(self, error_details: str) -> bool:

        error_text = error_details.lower()

        context_indicators = (
            "context length",
            "context window",
            "context capacity",
            "input length",
            "input too long",
            "exceeds the available context",
            "maximum context",
            "prompt is too long",
            "token limit"
        )

        return any(
            indicator in error_text
            for indicator in context_indicators
        )

    def process_request(
        self,
        messages: list[dict],
        tools: list[dict] | None = None
    ) -> dict:

        self._validate_messages(messages)

        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "num_ctx": self.NUM_CTX,
                "num_predict": self.NUM_PREDICT
            }
        }

        if tools:
            payload["tools"] = tools

        try:
            response = httpx.post(
                url,
                json=payload,
                timeout=self.timeout
            )

            response.raise_for_status()

            result = response.json()

            if not isinstance(result, dict):
                raise RuntimeError(
                    "Ollama returned an unexpected response format."
                )

            self._print_performance_metrics(
                result,
                messages
            )

            return result

        except httpx.RequestError as error:
            raise ConnectionError(
                f"Could not connect to Ollama: {error}"
            ) from error

        except httpx.HTTPStatusError as error:

            error_details = error.response.text

            if self._is_context_error(error_details):
                raise RuntimeError(
                    "Ollama context limit exceeded. "
                    "No conversation messages were removed. "
                    "The request must be reduced safely by the "
                    "agent orchestration layer."
                ) from error

            raise RuntimeError(
                f"Ollama API returned HTTP "
                f"{error.response.status_code}.\n"
                f"Response details: {error_details}"
            ) from error

        except ValueError as error:
            raise RuntimeError(
                "Ollama returned invalid JSON."
            ) from error

    def _print_performance_metrics(
        self,
        result: dict,
        messages: list[dict]
    ):

        print("\n--- Ollama Performance Metrics ---")
        print("Model:", self.model)
        print("Context capacity:", self.NUM_CTX)
        print("Maximum generated tokens:", self.NUM_PREDICT)
        print("Input messages:", len(messages))

        print(
            "Prompt tokens:",
            result.get("prompt_eval_count", 0)
        )

        print(
            "Generated tokens:",
            result.get("eval_count", 0)
        )

        prompt_duration = (
            result.get("prompt_eval_duration", 0) / 1e9
        )

        generation_duration = (
            result.get("eval_duration", 0) / 1e9
        )

        total_duration = (
            result.get("total_duration", 0) / 1e9
        )

        print(
            f"Prompt evaluation time: "
            f"{prompt_duration:.2f} seconds"
        )

        print(
            f"Generation time: "
            f"{generation_duration:.2f} seconds"
        )

        print(
            f"Total Ollama time: "
            f"{total_duration:.2f} seconds"
        )

        print("---------------------------------\n")

    def format_response(self, response: dict) -> dict:

        if not isinstance(response, dict):
            raise RuntimeError(
                "Invalid response received from Ollama."
            )

        message = response.get("message")

        if not isinstance(message, dict):
            raise RuntimeError(
                "Ollama response does not contain a valid message."
            )

        print("Message keys:", list(message.keys()))
        print(
            "Thinking field exists:",
            bool(message.get("thinking"))
        )

        content = message.get("content", "")
        tool_calls = message.get("tool_calls") or []

        if not isinstance(tool_calls, list):
            raise RuntimeError(
                "Ollama returned an invalid tool_calls format."
            )

        if tool_calls:

            validated_tool_calls = []

            for index, tool_call in enumerate(tool_calls):

                if not isinstance(tool_call, dict):
                    raise RuntimeError(
                        f"Invalid tool call at index {index}."
                    )

                function = tool_call.get("function")

                if not isinstance(function, dict):
                    raise RuntimeError(
                        f"Tool call {index} has no valid function."
                    )

                tool_name = function.get("name")
                arguments = function.get("arguments", {})

                if not isinstance(tool_name, str) or not tool_name:
                    raise RuntimeError(
                        f"Tool call {index} has no valid name."
                    )

                if isinstance(arguments, str):

                    try:
                        arguments = json.loads(arguments)

                    except json.JSONDecodeError as error:
                        raise RuntimeError(
                            f"Tool arguments for '{tool_name}' "
                            "are not valid JSON."
                        ) from error

                if not isinstance(arguments, dict):
                    raise RuntimeError(
                        f"Tool arguments for '{tool_name}' "
                        "must be a JSON object."
                    )

                validated_tool_calls.append({
                    "function": {
                        "name": tool_name,
                        "arguments": arguments
                    }
                })

            return {
                "type": "tool_call",
                "tool_calls": validated_tool_calls
            }

        if not isinstance(content, str) or not content.strip():
            raise RuntimeError(
                "Ollama returned neither a tool call "
                "nor a valid text response."
            )

        return {
            "type": "final_answer",
            "content": content
        }

    def format_tools(self, mcp_tools: list) -> list[dict]:

        formatted_tools = []

        for tool in mcp_tools:

            formatted_tool = {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema
                }
            }

            formatted_tools.append(formatted_tool)

        return formatted_tools
