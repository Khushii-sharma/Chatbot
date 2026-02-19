import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ------------------- Setup -------------------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# Page Config
st.set_page_config(page_title="AI Chatbot", page_icon="✨", layout="wide")

# ------------------- Custom CSS (The "Pretty" Part) -------------------
st.markdown("""
    <style>
    /* Main background color */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        color: #ffffff;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(20, 20, 25, 0.8) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Style Chat Buttons */
    .stButton>button {
        width: 100%;
        border-radius: 10px;
        background-color: rgba(255, 255, 255, 0.05);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        background-color: #6246ea;
        border-color: #6246ea;
        transform: translateY(-2px);
    }

    /* Chat message bubble styling */
    .stChatMessage {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border-radius: 15px !important;
        padding: 10px !important;
        margin-bottom: 10px !important;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Gradient Header */
    .main-title {
        font-size: 3rem !important;
        font-weight: 700;
        background: -webkit-linear-gradient(#eee, #6246ea);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------- Initialize Session State -------------------
if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    new_chat_id = "Chat 1"
    st.session_state.current_chat = new_chat_id
    st.session_state.chats[new_chat_id] = []

# ------------------- Sidebar -------------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4712/4712139.png", width=80) # Logo
    st.markdown("### ✨ Conversation Hub")
    
    # New Chat Button
    if st.button("➕ New Session"):
        new_chat_id = f"Chat {len(st.session_state.chats) + 1}"
        st.session_state.chats[new_chat_id] = []
        st.session_state.current_chat = new_chat_id
        st.rerun()

    st.divider()

    # Show Previous Chats with cleaner labels
    st.caption("Recent History")
    for chat_id in list(st.session_state.chats.keys())[::-1]: # Show newest first
        if st.button(f"💬 {chat_id}", key=chat_id):
            st.session_state.current_chat = chat_id
            st.rerun()

# ------------------- Main UI -------------------
# Center the content a bit more elegantly
col1, col2, col3 = st.columns([1, 4, 1])

with col2:
    st.markdown('<h1 class="main-title">AI Chatbot</h1>', unsafe_allow_html=True)

    current_messages = st.session_state.chats[st.session_state.current_chat]

    # Display Messages
    for message in current_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # ------------------- Chat Input -------------------
    if prompt := st.chat_input("Ask me anything..."):
        # Add user message
        current_messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # AI Response
        with st.chat_message("assistant"):
            with st.spinner("✨ Weaving a response..."):
                try:
                    response = client.chat.completions.create(
                        model="llama-3.1-8b-instant",
                        messages=current_messages,
                        temperature=0.7
                    )

                    reply = response.choices[0].message.content
                    st.markdown(reply)

                    current_messages.append(
                        {"role": "assistant", "content": reply}
                    )
                except Exception as e:
                    st.error(f"Error: {str(e)}")