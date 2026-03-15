# database.py - Thread-safe version
import sqlite3
from contextlib import contextmanager

class Database:
    def __init__(self, db_name="language_tutor.db"):
        """Initialize database connection"""
        self.db_name = db_name
        self._create_tables()
    
    def _get_connection(self):
        """Get a thread-safe connection"""
        conn = sqlite3.connect(self.db_name, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    
    @contextmanager
    def _get_cursor(self):
        """Context manager for thread-safe database operations"""
        conn = None
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        finally:
            if conn:
                conn.close()
    
    def _create_tables(self):
        """Create necessary tables if they don't exist"""
        with self._get_cursor() as cursor:
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    target_language TEXT NOT NULL,
                    proficiency_level TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Conversations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    conv_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    user_message TEXT NOT NULL,
                    bot_response TEXT NOT NULL,
                    scenario TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            # Vocabulary table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vocabulary (
                    word_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    word TEXT NOT NULL,
                    translation TEXT,
                    language TEXT,
                    learned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    practice_count INTEGER DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
    
    def add_user(self, username, target_language, proficiency_level):
        """Add a new user"""
        with self._get_cursor() as cursor:
            try:
                cursor.execute(
                    "INSERT INTO users (username, target_language, proficiency_level) VALUES (?, ?, ?)",
                    (username, target_language, proficiency_level)
                )
                return cursor.lastrowid
            except sqlite3.IntegrityError:
                cursor.execute("SELECT user_id FROM users WHERE username = ?", (username,))
                result = cursor.fetchone()
                return result[0] if result else None
    
    def save_conversation(self, user_id, user_message, bot_response, scenario):
        """Save a conversation exchange"""
        with self._get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO conversations (user_id, user_message, bot_response, scenario) VALUES (?, ?, ?, ?)",
                (user_id, user_message, bot_response, scenario)
            )
    
    def add_vocabulary(self, user_id, word, translation, language):
        """Add a new word to vocabulary"""
        with self._get_cursor() as cursor:
            cursor.execute(
                "INSERT INTO vocabulary (user_id, word, translation, language) VALUES (?, ?, ?, ?)",
                (user_id, word, translation, language)
            )
    
    def get_user_stats(self, user_id):
        """Get learning statistics for a user"""
        stats = {}
        with self._get_cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM conversations WHERE user_id = ?",
                (user_id,)
            )
            stats['total_conversations'] = cursor.fetchone()[0]
            
            cursor.execute(
                "SELECT COUNT(*) FROM vocabulary WHERE user_id = ?",
                (user_id,)
            )
            stats['vocabulary_size'] = cursor.fetchone()[0]
            
            cursor.execute(
                """SELECT timestamp FROM conversations 
                   WHERE user_id = ? 
                   ORDER BY timestamp DESC LIMIT 1""",
                (user_id,)
            )
            last_active = cursor.fetchone()
            stats['last_active'] = last_active[0] if last_active else "Never"
        
        return stats
    
    def get_vocabulary_list(self, user_id, limit=20):
        """Get user's vocabulary list"""
        with self._get_cursor() as cursor:
            cursor.execute(
                """SELECT word, translation, practice_count, learned_date 
                   FROM vocabulary 
                   WHERE user_id = ? 
                   ORDER BY learned_date DESC LIMIT ?""",
                (user_id, limit)
            )
            return cursor.fetchall()
    
    def close(self):
        """Close database connection"""
        pass  # Connections are auto-closed by context managers