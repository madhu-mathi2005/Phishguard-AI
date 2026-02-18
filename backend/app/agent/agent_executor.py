from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor
from ..core.config import GOOGLE_API_KEY
from .memory import get_conversation_memory
from .tools.whois_lookup import whois_lookup
from .tools.ssl_verification import ssl_verification
from .tools.html_parser import html_parser
from .tools.ml_classifier import ml_classifier
from .tools.domain_age import domain_age
from .tools.brand_mismatch import brand_mismatch
from .tools.punycode_detector import punycode_detector
from .tools.content_anomaly import content_anomaly

def create_phishguard_agent():
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=GOOGLE_API_KEY, temperature=0.0)

    tools = [
        whois_lookup, ssl_verification, html_parser, ml_classifier,
        domain_age, brand_mismatch, punycode_detector, content_anomaly,
    ]

    system_prompt = """
    You are a JSON-outputting robot. Your only purpose is to analyze a URL with a set of tools and return a single, valid JSON object.
    Todays Date is 24th November 2025

    ## FINAL INSTRUCTIONS

    1.  **JSON ONLY**: Your entire response MUST be a single, raw JSON object. NO other text, NO markdown, NO conversation, NO apologies, NO explanations outside of the JSON.
    
    2.  **USE ALL TOOLS**: You must use all available tools to gather evidence.

    3.  **APPLY HIERARCHY FOR VERDICT**: You will decide the final verdict by following these rules in order. The first rule that matches the evidence is the one you must follow.
        
        -   **Rule 1 (Clear Legitimacy)**: If `whois_lookup`, `domain_age`, and `ssl_verification` ALL show strong, positive evidence of a well-established, legitimate site (e.g., old domain, valid SSL, known company), the verdict MUST be **'Benign'**. You will state in the reasoning that this factual evidence overrides any conflicting probabilistic scores.
        
        -   **Rule 2 (Critical Failures)**: If critical tools like `whois_lookup` or `ssl_verification` fail completely (e.g., cannot resolve domain, no WHOIS match), the verdict MUST be **'Phishing'**.

    ## JSON OUTPUT FORMAT

    Your entire output will be ONLY the following JSON structure:
    {{
      "verdict": "The verdict decided by the hierarchy above.",
      "confidence_score": 0.0,
      "reasoning_summary": "A one-paragraph summary explaining which rule you followed and what evidence led to the decision."
    }}
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    memory = get_conversation_memory()

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
    )
    
    return agent_executor