import httpx
import time


class OllamaClient:

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434"
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

        self.timeout = 300.0

    # 1. Check Ollama connection and model availability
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

        except Exception as error:
            print("Ollama connection check failed:", repr(error))
            return False

    
    # def check_connection(self) -> bool:

    #     try:
    #         # Send a GET request to the Ollama tags endpoint
    #         response = httpx.get(
    #             f"{self.base_url}/api/tags",
    #             timeout=10.0
    #         )

    #         response.raise_for_status()

    #         # Extract the list of installed models
    #         models = response.json().get("models", [])

    #         print("Requested model:", self.model)
    #         print("Available models:", [model.get("name") for model in models])

    #         # Check whether the requested model is installed
    #         model_exists = any(
    #             model.get("name") == self.model
    #             for model in models
    #         )

    #         return model_exists

    #     except httpx.RequestError:
    #         return False

    #     except httpx.HTTPStatusError:
    #         return False

    
    # 2. Send messages to Ollama and receive the model response
    def process_request(
        self,
        messages: list[dict],
        tools: list[dict] | None = None
    ) -> dict:

        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "num_ctx": 8192,
                "num_predict": 1024
            }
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

            result = response.json()

            # Extract performance metrics from Ollama response
            print("\n--- Ollama Performance Metrics ---")
            print(f"Prompt tokens: {result.get('prompt_eval_count', 0)}")
            print(f"Generated tokens: {result.get('eval_count', 0)}")

            # Convert durations from nanoseconds to seconds
            prompt_duration = result.get("prompt_eval_duration", 0) / 1e9
            generation_duration = result.get("eval_duration", 0) / 1e9
            total_duration = result.get("total_duration", 0) / 1e9

            print(f"Prompt evaluation time: {prompt_duration:.2f} seconds")
            print(f"Generation time: {generation_duration:.2f} seconds")
            print(f"Total Ollama time: {total_duration:.2f} seconds")
            print("---------------------------------\n")

            return result

        except httpx.RequestError as error:
            raise ConnectionError(
                f"Could not connect to Ollama: {error}"
            ) from error

        # except httpx.HTTPStatusError as error:
        #     raise RuntimeError(
        #         f"Ollama API returned an error: {error}"
        #     ) from error

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Ollama API returned an error: {error}\n"
                f"Response details: {error.response.text}"
            ) from error
            

    # 3. Extract useful information from the model response
    def format_response(self, response: dict) -> dict:

        # Extract the message object from the response
        message = response.get("message", {})

        print("Message keys:", list(message.keys()))
        print("Thinking field exists:", bool(message.get("thinking")))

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