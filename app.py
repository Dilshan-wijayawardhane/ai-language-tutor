import streamlit as st
from chatbot import LanguageTutor
from voice import VoiceHandler
import time
import os
from dotenv import load_dotenv

# Page configuration
st.set_page_config(
    page_title="AI Language Tutor",
    page_icon="🗣️",
    layout="wide"
)

# Load environment variables
load_dotenv()

# Initialize session state
if 'tutor' not in st.session_state:
    st.session_state.tutor = None
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = True
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'current_language' not in st.session_state:
    st.session_state.current_language = "Spanish"
if 'current_level' not in st.session_state:
    st.session_state.current_level = "A2 (Elementary)"
if 'current_scenario' not in st.session_state:
    st.session_state.current_scenario = "Free Conversation"

# Title and description
st.title("🗣️ AI Language Learning Companion")
st.markdown("Practice conversations with an AI tutor that provides real-time feedback!")

# --- SIDEBAR FOR SETTINGS ---
with st.sidebar:
    st.header("⚙️ Settings")
    
    # 1. API Key handling (Securely using .env or input)
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key:
        api_key = st.text_input("Enter Gemini API Key", type="password")
        if not api_key:
            st.warning("Please provide an API key to start.")
            st.stop()

    # 2. Login / Profile Status
    if st.session_state.tutor is None:
        st.subheader("👤 Learner Profile")
        username = st.text_input("Your Name", value="learner1")
        
        col1, col2 = st.columns(2)
        with col1:
            target_lang = st.selectbox("Target Language", 
                ["Spanish", "French", "German", "Italian", "Portuguese", "Japanese", "Chinese", "Russian", "English"],
                key="init_lang")
        with col2:
            level = st.selectbox("Your Level", 
                ["A1 (Beginner)", "A2 (Elementary)", "B1 (Intermediate)", "B2 (Upper Intermediate)", "C1 (Advanced)"],
                key="init_level")
        
        scenario = st.selectbox("Practice Scenario",
            ["Free Conversation", "Restaurant", "Job Interview", "Small Talk", "Travel", "Business Meeting", "Shopping", "Doctor's Appointment"],
            key="init_scenario")
        
        if st.button("🚀 Start Learning", type="primary"):
            with st.spinner("Setting up your tutor..."):
                st.session_state.tutor = LanguageTutor(api_key=api_key)
                user_id = st.session_state.tutor.set_user(username, target_lang, level)
                st.session_state.user_id = user_id
                st.session_state.messages = []
                st.session_state.current_language = target_lang
                st.session_state.current_level = level
                st.session_state.current_scenario = scenario
                st.rerun()

    else:
        # Subtle Status Indicator (Replaces the "API Connected" box)
        st.markdown(f"🟢 **Status:** Active | **User:** `{st.session_state.user_id}`")
        
        st.divider()
        st.subheader("🔄 Session Control")
        
        # Change Settings within the session
        new_lang = st.selectbox("Change Language", ["Spanish", "French", "German", "Italian", "Portuguese", "Japanese", "Chinese", "Russian", "English"],
                                index=["Spanish", "French", "German", "Italian", "Portuguese", "Japanese", "Chinese", "Russian", "English"].index(st.session_state.current_language))
        
        new_level = st.selectbox("Change Level", ["A1 (Beginner)", "A2 (Elementary)", "B1 (Intermediate)", "B2 (Upper Intermediate)", "C1 (Advanced)"],
                                 index=["A1 (Beginner)", "A2 (Elementary)", "B1 (Intermediate)", "B2 (Upper Intermediate)", "C1 (Advanced)"].index(st.session_state.current_level))
        
        if st.button("🔄 Apply Changes", use_container_width=True):
            st.session_state.tutor.current_language = new_lang
            st.session_state.tutor.proficiency = new_level
            st.session_state.current_language = new_lang
            st.session_state.current_level = new_level
            st.success("Settings updated!")
            time.sleep(0.5)
            st.rerun()
        
        st.divider()
        st.session_state.voice_enabled = st.toggle("🎤 Enable Voice Output", value=True)
        
        # Statistics & Progress
        with st.expander("📊 Your Progress"):
            stats = st.session_state.tutor.get_user_stats()
            st.write(f"Conversations: {stats.get('total_conversations', 0)}")
            st.write(f"Vocabulary: {stats.get('vocabulary_size', 0)}")

        if st.button("🆕 Reset Session", help="Clears current chat and profile"):
            st.session_state.tutor = None
            st.session_state.messages = []
            st.session_state.user_id = None
            st.rerun()

# --- MAIN CHAT INTERFACE ---
if st.session_state.tutor is None:
    st.info("👋 Welcome! Please configure your profile in the sidebar to begin your session.")
    st.image("https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?auto=format&fit=crop&q=80&w=1000", caption="Master a new language with AI")
else:
    # Header display
    st.info(f"📚 Learning: **{st.session_state.current_language}** | Scenario: **{st.session_state.current_scenario}**")

    # Chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "audio" in message and message["audio"]:
                st.markdown(message["audio"], unsafe_allow_html=True)

    # Input handling
    user_input = st.chat_input(f"Message your {st.session_state.current_language} tutor...")
    
    # Process text input
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        
        with st.chat_message("assistant"):
            with st.spinner("Analyzing and responding..."):
                response = st.session_state.tutor.generate_response(
                    user_input, 
                    st.session_state.current_scenario.lower().replace(" ", "_")
                )
                
                st.markdown(response['response'])
                
                # Feedback/Tips Section
                if response['tip'] or response['followup']:
                    with st.expander("💡 Tutor's Feedback"):
                        if response['tip']: st.markdown(f"**Tip:** {response['tip']}")
                        if response['followup']: st.markdown(f"**Try this:** {response['followup']}")
                
                # Voice integration
                audio_html = None
                if st.session_state.voice_enabled:
                    tts_lang = st.session_state.tutor._get_tts_language(st.session_state.current_language)
                    audio_html = st.session_state.tutor.voice.get_audio_html(response['response'], tts_lang)
                    st.markdown(audio_html, unsafe_allow_html=True)
                
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response['response'],
                    "audio": audio_html
                })

# Footer
st.divider()
st.caption(f"Language Tutor System | Project User: {st.session_state.user_id if st.session_state.user_id else 'Guest'}")