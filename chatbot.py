# chatbot.py - Updated with correct model from your list
from google import genai
from database import Database
from voice import VoiceHandler
import os
import time
import re
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LanguageTutor:
    def __init__(self, api_key=None):
        """Initialize the language tutor"""
        
        # Set up Gemini API with new SDK
        if api_key is None:
            api_key = os.getenv("GOOGLE_API_KEY")
        
        # New SDK client initialization
        self.client = genai.Client(api_key=api_key)
        
        # Use a model from your available list
        self.model_name = "models/gemini-2.5-flash"  # ✅ This is in your list!
        # Alternative options from your list:
        # self.model_name = "models/gemini-2.0-flash"  # Also very reliable
        # self.model_name = "models/gemini-flash-latest"  # Points to newest
        
        # Rate limiting attributes
        self.request_timestamps = []
        self.min_delay_between_requests = 2
        self.max_requests_per_minute = 10
        
        # Response cache for testing
        self.response_cache = {}
        
        # Initialize database and voice
        self.db = Database()
        self.voice = VoiceHandler()
        
        # Conversation history
        self.chat_history = []
        
        # Current user
        self.current_user_id = None
        self.current_language = "Spanish"
        self.proficiency = "A2"
        
        print(f"✅ Language Tutor initialized with model: {self.model_name}")
    
    def _check_rate_limit(self):
        """Ensure we don't exceed rate limits"""
        now = time.time()
        
        if self.request_timestamps:
            last_request = self.request_timestamps[-1]
            elapsed = now - last_request
            if elapsed < self.min_delay_between_requests:
                wait_time = self.min_delay_between_requests - elapsed
                time.sleep(wait_time)
        
        self.request_timestamps = [t for t in self.request_timestamps if now - t < 60]
        
        if len(self.request_timestamps) >= self.max_requests_per_minute:
            oldest = self.request_timestamps[0]
            wait_time = 60 - (now - oldest)
            if wait_time > 0:
                print(f"⏳ Rate limit: waiting {wait_time:.0f}s")
                time.sleep(wait_time)
                self.request_timestamps = [t for t in self.request_timestamps if time.time() - t < 60]
        
        self.request_timestamps.append(time.time())
    
    def set_user(self, username, target_language, proficiency):
        """Set or create user"""
        self.current_user_id = self.db.add_user(username, target_language, proficiency)
        self.current_language = target_language
        self.proficiency = proficiency
        
        lang_code = self._get_language_code(target_language)
        self.voice.language = lang_code
        
        return self.current_user_id
    
    def _get_language_code(self, language):
        """Convert language name to ISO code for speech recognition"""
        codes = {
            "Spanish": "es-ES",
            "French": "fr-FR",
            "German": "de-DE",
            "Italian": "it-IT",
            "Portuguese": "pt-PT",
            "Japanese": "ja-JP",
            "Chinese": "zh-CN",
            "Russian": "ru-RU",
            "Arabic": "ar-SA",
            "Hindi": "hi-IN",
            "English": "en-US"
        }
        return codes.get(language, "es-ES")
    
    def _get_tts_language(self, language):
        """Get language code for TTS (gTTS uses 2-letter codes)"""
        codes = {
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Italian": "it",
            "Portuguese": "pt",
            "Japanese": "ja",
            "Chinese": "zh-cn",
            "Russian": "ru",
            "Arabic": "ar",
            "Hindi": "hi",
            "English": "en"
        }
        return codes.get(language, "es")
    
    def generate_response(self, user_input, scenario="free_conversation"):
        """Generate tutor response"""
        
        cache_key = f"{user_input}_{scenario}_{self.current_language}"
        if cache_key in self.response_cache:
            print("📦 Using cached response")
            return self.response_cache[cache_key]
        
        self._check_rate_limit()
        
        prompt = f"""You are a {self.current_language} language tutor helping a {self.proficiency} level student.

Current scenario: {scenario}
Recent conversation: {self._get_recent_history()}

Student's message: {user_input}

Provide a response that:
1. Answers naturally in {self.current_language}
2. Includes English translation in parentheses for new/difficult words
3. Gives one specific grammar or vocabulary tip
4. Ends with a follow-up question to continue the conversation

Format your response like this:
[Your response in {self.current_language} with translations]
---
💡 Tip: [One learning tip]
🔄 Follow-up: [Question to continue]
"""
        
        max_retries = 3
        base_delay = 5
        
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
                
                full_response = response.text
                
                parts = full_response.split('---')
                main_response = parts[0].strip()
                
                tip = ""
                followup = ""
                if len(parts) > 1:
                    tip_section = parts[1].split('🔄')
                    tip = tip_section[0].replace('💡 Tip:', '').strip()
                    if len(tip_section) > 1:
                        followup = tip_section[1].replace('Follow-up:', '').strip()
                
                self.chat_history.append({"user": user_input, "bot": main_response})
                
                if self.current_user_id:
                    self.db.save_conversation(
                        self.current_user_id, 
                        user_input, 
                        main_response, 
                        scenario
                    )
                    self._extract_vocabulary(user_input, main_response)
                
                result = {
                    'response': main_response,
                    'tip': tip,
                    'followup': followup,
                    'full': full_response
                }
                
                self.response_cache[cache_key] = result
                return result
                
            except Exception as e:
                error_str = str(e)
                
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    if attempt < max_retries - 1:
                        retry_match = re.search(r'retry in (\d+\.?\d*)s', error_str)
                        wait_time = float(retry_match.group(1)) if retry_match else base_delay * (2 ** attempt)
                        print(f"⏳ Rate limit hit. Waiting {wait_time:.0f}s...")
                        time.sleep(wait_time)
                        continue
                    else:
                        return {
                            'response': "⏸️ Rate limit reached. Please wait a moment and try again.",
                            'tip': "Free tier limits: ~10 requests per minute.",
                            'followup': "What would you like to practice?",
                            'full': ""
                        }
                else:
                    return {
                        'response': f"Sorry, I encountered an error: {error_str}",
                        'tip': "",
                        'followup': "",
                        'full': ""
                    }
    
    def _get_recent_history(self):
        """Get recent conversation for context"""
        recent = ""
        for item in self.chat_history[-3:]:
            recent += f"Student: {item['user']}\nTutor: {item['bot']}\n"
        return recent
    
    def _extract_vocabulary(self, user_input, bot_response):
        """Extract potential new words from conversation"""
        self._check_rate_limit()
        
        prompt = f"""From this language learning exchange:
Student: {user_input}
Tutor: {bot_response}

Extract up to 3 important vocabulary words in {self.current_language} that the student should learn.
Return as a simple list: word|translation format, one per line."""
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            lines = response.text.strip().split('\n')
            
            for line in lines:
                if '|' in line:
                    word, translation = line.split('|', 1)
                    if self.current_user_id:
                        self.db.add_vocabulary(
                            self.current_user_id,
                            word.strip(),
                            translation.strip(),
                            self.current_language
                        )
        except:
            pass
    
    def get_user_stats(self):
        """Get learning statistics"""
        if self.current_user_id:
            return self.db.get_user_stats(self.current_user_id)
        return {}
    
    def get_vocabulary_list(self, limit=20):
        """Get user's vocabulary"""
        if not self.current_user_id:
            return []
        return self.db.get_vocabulary_list(self.current_user_id, limit)
    
    def clear_cache(self):
        """Clear response cache"""
        self.response_cache = {}
        print("🧹 Cache cleared")
    
    def close(self):
        """Clean up resources"""
        self.db.close()