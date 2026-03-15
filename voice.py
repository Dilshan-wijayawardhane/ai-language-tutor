# voice.py
import speech_recognition as sr
from gtts import gTTS
import io
import base64
import tempfile
import os
import pygame

class VoiceHandler:
    def __init__(self, language="es-ES"):
        self.recognizer = sr.Recognizer()
        self.language = language
        # Initialize pygame for audio playback
        pygame.mixer.init()
    
    def listen(self):
        """Listen to microphone and convert to text"""
        try:
            with sr.Microphone() as source:
                print("🎤 Listening... (speak now)")
                
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen with timeout
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
            print("⏳ Processing speech...")
            
            # Convert speech to text using Google's free API [citation:10]
            text = self.recognizer.recognize_google(audio, language=self.language)
            print(f"✅ Recognized: {text}")
            return text
            
        except sr.UnknownValueError:
            return "Sorry, I couldn't understand that."
        except sr.RequestError as e:
            return f"Speech service error: {e}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def speak(self, text, lang='es'):
        """Convert text to speech and play it"""
        try:
            # Create temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                temp_filename = tmp_file.name
            
            # Generate speech
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(temp_filename)
            
            # Play audio
            pygame.mixer.music.load(temp_filename)
            pygame.mixer.music.play()
            
            # Wait for playback to finish
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            
            # Clean up
            pygame.mixer.music.unload()
            os.unlink(temp_filename)
            
            return True
            
        except Exception as e:
            print(f"TTS Error: {e}")
            return False
    
    def get_audio_html(self, text, lang='es'):
        """Alternative: Get HTML audio element for Streamlit"""
        tts = gTTS(text=text, lang=lang, slow=False)
        
        # Save to bytes buffer
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        fp.seek(0)
        
        # Encode to base64
        audio_bytes = fp.read()
        audio_base64 = base64.b64encode(audio_bytes).decode()
        
        # Return HTML audio element
        return f'<audio controls autoplay><source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3"></audio>'