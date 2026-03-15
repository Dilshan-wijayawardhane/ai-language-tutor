# 🗣️ AI Language Learning Companion

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-url.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.10-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📌 Overview

An intelligent, interactive language tutor that helps learners practice conversations naturally. Unlike traditional language apps, this AI-powered companion provides real-time feedback, adapts to your proficiency level, and creates a safe space to practice speaking without judgment.

### ✨ Key Features

- **🎯 Natural Conversations** - Practice real-life scenarios (restaurant, job interviews, travel, etc.)
- **🎤 Voice Interaction** - Speak your answers and hear correct pronunciation
- **💡 Real-Time Feedback** - Get grammar tips and vocabulary suggestions instantly
- **📊 Progress Tracking** - SQLite database stores your conversation history and vocabulary
- **🔄 Multi-Turn Dialogues** - The AI remembers context for coherent conversations
- **🌍 Multiple Languages** - Spanish, French, German, Japanese, and more
- **📱 Responsive Design** - Works on desktop and mobile browsers

### 🛠️ Tech Stack

- **Frontend**: Streamlit (interactive UI with zero frontend code)
- **AI Model**: Google Gemini 2.5 Flash (via `google-genai` SDK)
- **Speech-to-Text**: Google Speech Recognition
- **Text-to-Speech**: gTTS (Google Text-to-Speech)
- **Database**: SQLite with thread-safe connection handling
- **Rate Limiting**: Built-in request management for free tier

### 🚀 Live Demo

👉 **[Try it here!](https://your-app-url.streamlit.app)**

### 🏃 Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/ai-language-tutor.git
cd ai-language-tutor

# Set up virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Add your API key to .env file
echo "GOOGLE_API_KEY=your_key_here" > .env

# Run the app
streamlit run app.py

📖 How to Use

  1.  Enter your name and select target language

  2.  Choose your proficiency level

  3.  Pick a practice scenario

  4.  Start chatting! Type or use voice input

  5.  Get instant grammar tips and feedback

📊 Database Schema

    users: Store learner profiles

    conversations: Track chat history

    vocabulary: Save learned words

🔒 Security

    API keys are stored in .env (not committed to GitHub)

    SQLite database is local only

    No data sent to external servers except Gemini API

🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.


📂 Project Structure
text

ai-language-tutor/
├── app.py              # Main Streamlit application
├── chatbot.py          # Core AI logic with Gemini integration
├── database.py         # SQLite database operations
├── voice.py            # Speech recognition and synthesis
├── requirements.txt    # Python dependencies
├── .env.example        # Template for environment variables
└── README.md           # Project documentation

🎯 Why This Project Stands Out

This project demonstrates:

    Full-Stack AI Development - Integration of multiple APIs (Gemini, Speech-to-Text, TTS)

    Production-Ready Code - Error handling, rate limiting, thread-safe database operations

    User-Centered Design - Real educational value with adaptive feedback

    Modern Tech Stack - Latest Gemini SDK, Streamlit for rapid deployment

    Portfolio-Ready - Clean code, comprehensive documentation, and live demo

🔜 Future Improvements

    Spaced repetition for vocabulary learning

    Pronunciation scoring

    More learning scenarios

    User authentication

    Cloud database support



