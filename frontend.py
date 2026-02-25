from database import save_message, load_messages, get_all_messages
import streamlit as st
import time
import uuid
from backend import stream_ai_response

st.set_page_config(page_title="AI Resume Analyzer", layout="wide", page_icon="📄")
st.title("📄 AI Resume Analyzer & Coach")
st.caption("Paste your resume, get instant AI-powered analysis, scoring & improvement suggestions")

# ================= SIDEBAR =================
with st.sidebar:
    st.header("📋 Analysis Sessions")

    if "chats" not in st.session_state:
        st.session_state.chats = {}

    if "current_chat" not in st.session_state:
        new_id = str(uuid.uuid4())
        st.session_state.current_chat = new_id
        st.session_state.chats[new_id] = []

    if st.button("➕ New Analysis", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.current_chat = new_id
        st.session_state.chats[new_id] = []
        st.rerun()

    st.divider()

    for chat_id in st.session_state.chats.keys():
        label = f"📄 {chat_id[:8]}"
        if st.button(label, key=chat_id, use_container_width=True):
            st.session_state.current_chat = chat_id
            st.rerun()

    st.divider()
    st.markdown("### 💡 How to Use")
    st.markdown("""
    1. **Paste your resume** in the chat
    2. Get instant **analysis & score**
    3. Ask follow-up questions like:
       - *"Rewrite my summary section"*
       - *"Tailor it for a Data Analyst role"*
       - *"How can I improve my skills section?"*
    """)

# ================= CURRENT CHAT =================
current_chat_id = st.session_state.current_chat
if current_chat_id not in st.session_state.chats:
    st.session_state.chats[current_chat_id] = []

messages = st.session_state.chats[current_chat_id]

# Load from DB if empty
if not messages:
    db_messages = load_messages(current_chat_id)
    for role, content in db_messages:
        messages.append({"role": role, "content": content})

# -------- DISPLAY OLD MESSAGES --------
for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ================= INPUT =================
user_input = st.chat_input("Paste your resume here or ask a question...")

if user_input:
    messages.append({"role": "user", "content": user_input})
    save_message(current_chat_id, "user", user_input)

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        for token in stream_ai_response(user_input, current_chat_id):
            full_response += token
            message_placeholder.markdown(full_response + "▌")
            time.sleep(0.01)

        message_placeholder.markdown(full_response)

    messages.append({"role": "assistant", "content": full_response})
    save_message(current_chat_id, "assistant", full_response)


st.divider()
st.subheader("📊 Analysis History")

if st.button("Show All Analyses"):
    data = get_all_messages()
    import pandas as pd
    df = pd.DataFrame(data, columns=["ID", "Thread ID", "Role", "Message", "Timestamp"])
    st.dataframe(df, use_container_width=True)
