from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# ---------------- LOAD ENV ----------------
load_dotenv()

# ---------------- STATE ----------------
class ResumeState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# ---------------- LLM ----------------
llm = ChatGroq(model="llama-3.1-8b-instant")

# ---------------- SYSTEM PROMPTS ----------------
ANALYZER_PROMPT = """You are an expert resume analyzer and career coach. 
When the user provides their resume text, analyze it thoroughly and provide:

1. **Overall Score** (out of 10) — based on clarity, structure, impact, and relevance
2. **Section-by-Section Analysis** — evaluate each section (Summary, Experience, Education, Skills, Projects)
3. **Strengths** — what's working well
4. **Weaknesses** — what needs improvement
5. **Specific Suggestions** — actionable improvements with examples
6. **Rewritten Sections** — provide improved versions of weak sections
7. **ATS Compatibility** — how well it would pass Applicant Tracking Systems

If the user also provides a job description, tailor your analysis to that specific role.

Be specific, practical, and encouraging. Use bullet points and clear formatting.
Format your response in clean markdown."""

# ---------------- NODE ----------------
def resume_analyzer_node(state: ResumeState):
    messages = state["messages"]
    system_msg = SystemMessage(content=ANALYZER_PROMPT)
    response = llm.invoke([system_msg] + messages)
    return {"messages": [response]}

# ---------------- MEMORY ----------------
checkpointer = MemorySaver()

# ---------------- GRAPH ----------------
graph = StateGraph(ResumeState)
graph.add_node("resume_analyzer", resume_analyzer_node)
graph.add_edge(START, "resume_analyzer")
graph.add_edge("resume_analyzer", END)

chatbot = graph.compile(checkpointer=checkpointer)

# ---------------- NORMAL RESPONSE ----------------
def get_ai_response(user_text: str, thread_id: str = "default"):
    result = chatbot.invoke(
        {"messages": [HumanMessage(content=user_text)]},
        config={"configurable": {"thread_id": thread_id}},
    )
    return result["messages"][-1].content

# ---------------- STREAMING RESPONSE ----------------
def stream_ai_response(user_text: str, thread_id: str):
    events = chatbot.stream(
        {"messages": [HumanMessage(content=user_text)]},
        config={"configurable": {"thread_id": thread_id}},
        stream_mode="messages",
    )
    for event in events:
        if event[0].content:
            yield event[0].content
