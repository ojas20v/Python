import streamlit as st
import time
from inference_engine import get_response

# ------------------------------------------------------------------------------
# ui.py
#
# This Streamlit application provides an interactive chat interface named
# "AniWorld - Gojo Chat" where users can converse with Gojo Sensei, a virtual
# anime character. The interface supports session management, chat history,
# and user satisfaction feedback.
# ------------------------------------------------------------------------------

# Set up page configuration
st.set_page_config(
    page_title="AniWorld - Gojo Chat",
    layout="centered",
    page_icon="🎴"
)

# Input box and back button styling
st.markdown("""
    <style>
    .stTextInput>div>div>input {
        border: 2px solid #1a73e8;
        padding: 10px;
        border-radius: 10px;
        background-color: #111;
        color: white;
    }
    div.stButton > button {
        background-color: #333333;
        color: white;
        border-radius: 8px;
        padding: 8px 20px;
        margin-top: 10px;
    }
    </style>
""", unsafe_allow_html=True)

background_color = "#f9f9f9"
text_color = "#000000"
user_bubble_color = "#e0f0ff"
bot_bubble_color = "#ffe6ec"

# Styling for chat bubbles and page background
st.markdown(f"""
    <style>
    .chat-bubble {{
        padding: 10px 15px;
        border-radius: 15px;
        margin-bottom: 10px;
        max-width: 80%;
        word-wrap: break-word;
    }}
    .user {{
        background-color: {user_bubble_color};
        color: {text_color};
        margin-left: auto;
    }}
    .bot {{
        background-color: {bot_bubble_color};
        color: {text_color};
        margin-right: auto;
    }}
    body {{
        background-color: {background_color};
        color: {text_color};
    }}
    </style>
""", unsafe_allow_html=True)

# Initialize session state variables
if "chat_started" not in st.session_state:
    st.session_state.chat_started = False

def process_input():
    """
    Process user input from the text input box.

    This function appends the user's message to the chat history,
    generates a response from Gojo Sensei using the inference engine,
    appends the bot's response to the chat history, and clears the input box.
    """
    user_text = st.session_state.user_input
    if user_text:
        st.session_state.messages.append({"role": "user", "content": user_text})
        with st.spinner("Gojo is thinking..."):
            time.sleep(1)
            response = get_response(user_text)
        st.session_state.messages.append({"role": "bot", "content": response})
        st.session_state.user_input = ""

# --------------------------------------------------------------------------
# Landing page before chat starts:
# Displays welcome message, start chat button, and previous chat history.
# --------------------------------------------------------------------------
if not st.session_state.chat_started:
    st.markdown("## Welcome to AniWorld - Gojo Chat! 🎉")
    st.markdown("Click below to begin your journey with Gojo Sensei!")
    if st.button("🌀 Begin Chat"):
        st.session_state.chat_started = True
        st.rerun()
    # Display previous chat history with option to clear
    if "chat_logs" in st.session_state and st.session_state.chat_logs:
        st.markdown("### 🗂️ Previous Chat Sessions")
        if st.button("🗑️ Clear History"):
            st.session_state.chat_logs = []
            st.rerun()
        for i, log in enumerate(st.session_state.chat_logs[::-1], 1):
            st.markdown(f"#### Session {i}")
            preview = next((msg["content"] for msg in log if msg["role"] == "user"), log[0]["content"])
            st.markdown(f"<div class='chat-bubble bot'><em>{preview}</em></div>", unsafe_allow_html=True)
            st.markdown("<small style='color:gray;'>[Preview only]</small>", unsafe_allow_html=True)
    st.stop()

# --------------------------------------------------------------------------
# Main chat interface after chat has started:
# Shows chat messages, input box, back button, and satisfaction prompt.
# --------------------------------------------------------------------------
else:
    st.markdown("### Chat with Gojo Sensei 🗣️")

    # Initialize messages for the chat session if empty
    if "messages" not in st.session_state or not st.session_state.messages:
        st.session_state.messages = [
            {"role": "bot", "content": "Konichiwa! I'm Gojo 🤍. What anime vibes are you feeling today?"}
        ]

    # Display all messages inside a single scrollable styled box
    chat_html = """
    <div style='
        height: 400px;
        overflow-y: scroll;
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        padding: 10px;
        border-radius: 10px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
        backdrop-filter: blur(4px);
        -webkit-backdrop-filter: blur(4px);
        border: 1px solid rgba(255, 255, 255, 0.1);
    '>
    """
    for msg in st.session_state.messages:
        role = msg["role"]
        bubble_class = "user" if role == "user" else "bot"
        speaker = "You" if role == "user" else "Gojo Sensei"
        if role == "bot":
            content = msg['content']
            mood = content.lower()
            if "sorry" in mood or "sad" in mood:
                mood_tag = "😔"
            elif "yay" in mood or "glad" in mood or "yatta" in mood:
                mood_tag = "😊"
            elif "think" in mood or "rephrasing" in mood:
                mood_tag = "🤔"
            else:
                mood_tag = ""
            chat_html += f"<div class='chat-bubble {bubble_class}'><strong>{speaker}:</strong><br>{content} {mood_tag}</div>"
        else:
            chat_html += f"<div class='chat-bubble {bubble_class}'><strong>{speaker}:</strong><br>{msg['content']}</div>"
    chat_html += "</div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    # Back button below the chat area to return to home and save session
    if st.button("⬅️ Back to Home"):
        if "chat_logs" not in st.session_state:
            st.session_state.chat_logs = []
        st.session_state.chat_logs.append(st.session_state.messages.copy())
        st.session_state.messages = []
        st.session_state.chat_started = False
        st.session_state.satisfaction_checked = False
        st.rerun()

    # Satisfaction check prompt after user has sent 4 or more messages
    user_messages = [msg for msg in st.session_state.messages if msg["role"] == "user"]
    if len(user_messages) >= 4 and "satisfaction_checked" not in st.session_state:
        st.markdown("🌟 **Are you satisfied with the recommendations?**")
        if st.button("Yes, I'm satisfied"):
            st.success("Yatta! Arigatou for chatting with me. See you next time!")
            st.session_state.chat_started = False
            st.session_state.satisfaction_checked = True
            if "chat_logs" not in st.session_state:
                st.session_state.chat_logs = []
            st.session_state.chat_logs.append(st.session_state.messages.copy())
            st.session_state.messages = []
            st.rerun()

    # Input box always visible at the bottom for user input
    st.text_input("You:", key="user_input", on_change=process_input)
