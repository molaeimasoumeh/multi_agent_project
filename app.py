
import asyncio
import threading


import streamlit as st

from agent.core.llm_client import OllamaClient
from agent.agents.network_agent import NetworkAgent
from mcp_client.client import MCPClient
from agent.orchestration.runner import AgentRunner


class NetworkAgentService:
    """
    Keeps the Agent and MCP connection alive
    inside a dedicated asyncio event loop.
    """

    def __init__(self):
        self.loop = asyncio.new_event_loop()

        self.thread = threading.Thread(
            target=self._start_loop,
            daemon=True
        )

        self.thread.start()

        future = asyncio.run_coroutine_threadsafe(
            self._initialize(),
            self.loop
        )

        future.result(timeout=120)

    def _start_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    async def _initialize(self):

        self.llm_client = OllamaClient(
            model="qwen3.5:4b"
        )

        if not self.llm_client.check_connection():
            raise RuntimeError(
                "Ollama is not available or the model is not installed."
            )

        self.agent = NetworkAgent(
            llm_client=self.llm_client
        )

        self.mcp_client = MCPClient()

        self.runner = AgentRunner(
            agent=self.agent,
            mcp_client=self.mcp_client
        )

        self.tools = await self.runner.initialize()

    def ask(self, message: str):

        future = asyncio.run_coroutine_threadsafe(
            self.runner.run(message),
            self.loop
        )

        return future.result(timeout=600)

    async def _shutdown(self):
        await self.runner.shutdown()

    def close(self):

        if not self.loop.is_running():
            return

        try:
            future = asyncio.run_coroutine_threadsafe(
                self._shutdown(),
                self.loop
            )

            future.result(timeout=30)

        finally:
            self.loop.call_soon_threadsafe(
                self.loop.stop
            )

            self.thread.join(timeout=5)


# --------------------------------------------------
# Streamlit Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Network Agent",
    page_icon="📡",
    layout="centered"
)

st.markdown(
    """
    <style>
    .block-container {
        max-width: 950px;
        padding-top: 2rem;
    }

    [data-testid="stChatMessage"] {
        direction: rtl;
        text-align: right;
    }

    [data-testid="stChatInput"] {
        direction: rtl;
    }

    .main-title {
        text-align: center;
        font-size: 30px;
        font-weight: bold;
        margin-bottom: 5px;
    }

    .sub-title {
        text-align: center;
        color: gray;
        margin-bottom: 30px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Session State
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_service" not in st.session_state:
    st.session_state.agent_service = None

if "initialization_error" not in st.session_state:
    st.session_state.initialization_error = None


# --------------------------------------------------
# Header
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📡 Network Agent</div>',
    unsafe_allow_html=True
)

# st.markdown(
#     '<div class="sub-title">دستیار هوشمند داده‌های شبکه مخابراتی</div>',
#     unsafe_allow_html=True
# )


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.title("Network Agent")

    st.caption("Local AI Assistant")

    if st.session_state.agent_service is not None:

        st.success("Agent is connected.")

        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        if st.button("Stop Agent", use_container_width=True):

            try:
                st.session_state.agent_service.close()
            except Exception as error:
                st.error(str(error))

            st.session_state.agent_service = None
            st.session_state.messages = []

            st.rerun()

    else:
        st.warning("Agent is not connected.")

        if st.button("Connect Agent", use_container_width=True):

            try:
                with st.spinner("Connecting to Network Agent..."):

                    st.session_state.agent_service = (
                        NetworkAgentService()
                    )

                st.session_state.initialization_error = None
                st.rerun()

            except Exception as error:
                st.session_state.initialization_error = str(error)

    st.divider()

    # st.caption("Model: qwen3.5:4b")
    # st.caption("LLM: Ollama")
    # st.caption("Database: Read-only")


# --------------------------------------------------
# Initialization
# --------------------------------------------------

if st.session_state.agent_service is None:

    if st.session_state.initialization_error:

        st.error(
            f"Connection failed: "
            f"{st.session_state.initialization_error}"
        )

    else:
        # st.info(
        #     "برای شروع مکالمه، ابتدا از پنل کناری "
        #     "روی Connect Agent کلیک کن."
        # )

        st.info("Click the \"Connect Agent\" button in the sidebar to start a conversation.")


# --------------------------------------------------
# Chat History
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# --------------------------------------------------
# Chat Input
# --------------------------------------------------

if st.session_state.agent_service is not None:

    user_input = st.chat_input(
        "سؤال خود را بپرسید..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            response_placeholder = st.empty()

            try:

                with st.spinner("Network Agent is thinking..."):

                    response = (
                        st.session_state.agent_service.ask(user_input)
                    )

                response_placeholder.markdown(response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": str(response)
                })

            except Exception as error:

                error_message = f"خطا در اجرای Agent: {error}"

                response_placeholder.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
