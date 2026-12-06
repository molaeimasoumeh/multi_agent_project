import httpx


class OllamaClient:

    def __init__(
        self,
        model: str = "qwen3:4b",
        base_url: str = "http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

        self.timeout = 120.0

    # 1. Check Ollama connection and model availability
    def check_connection(self) -> bool:

        try:
            # Send a GET request to the Ollama tags endpoint
            response = httpx.get(
                f"{self.base_url}/api/tags",
                timeout=10.0
            )

            response.raise_for_status()

            # Extract the list of installed models
            models = response.json().get("models", [])

            # Check whether the requested model is installed
            model_exists = any(
                model.get("name") == self.model
                for model in models
            )

            return model_exists

        except httpx.RequestError:
            return False

        except httpx.HTTPStatusError:
            return False

    # 2. Send messages to Ollama and receive the model response
    def process_request(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        # Add tools only when they are provided
        if tools:
            payload["tools"] = tools

        try:
            response = httpx.post(
                url,
                json=payload,
                timeout=self.timeout
            )

            response.raise_for_status()

            return response.json()

        except httpx.RequestError as error:
            raise ConnectionError(
                f"Could not connect to Ollama: {error}"
            ) from error

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Ollama API returned an error: {error}"
            ) from error

    # 3. Extract useful information from the model response
    def format_response(self, response: dict) -> dict:

        # Extract the message object from the response
        message = response.get("message", {})

        content = message.get("content", "")
        tool_calls = message.get("tool_calls", [])

        # Check whether the model requested a tool call
        if tool_calls:
            return {
                "type": "tool_call",
                "tool_calls": tool_calls
            }

        # Otherwise, return the model's text response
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