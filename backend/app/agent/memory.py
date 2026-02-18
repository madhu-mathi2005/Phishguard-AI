from langchain.memory import ConversationSummaryBufferMemory
from langchain_google_genai import ChatGoogleGenerativeAI
from ..core.config import GOOGLE_API_KEY

def get_conversation_memory() -> ConversationSummaryBufferMemory:
    summary_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=GOOGLE_API_KEY, temperature=0.2)
    memory = ConversationSummaryBufferMemory(
        llm=summary_llm,
        max_token_limit=600,
        memory_key="chat_history",
        input_key="input", 
        return_messages=True
    )
    return memory
