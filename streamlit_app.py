# streamlit_app.py
import streamlit as st
import random
import json
import os
from collections import Counter
import pandas as pd
import tempfile
import base64
import time
from datetime import datetime

# Try to import gTTS, but make it optional
try:
    from gtts import gTTS
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("gTTS not available - TTS features disabled")

# Import all modules - UPDATE THESE TO MATCH YOUR ACTUAL FILENAMES
import gamification
import my_words
import slang
import verb_trainer
import word_builder
import word_order

# === CHANGE THESE IMPORTS TO MATCH YOUR ACTUAL FILE NAMES ===
# If your files are named hangman.py and german_quiz.py:
import hangman  # Your hangman file
import german_quiz  # Your quiz file

# ============================================
# PAGE CONFIGURATION
# ============================================
st.set_page_config(
    page_title="Vietnamese Learning Portal",
    page_icon="🇻🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# SESSION STATE INITIALIZATION
# ============================================
def init_session_state():
    """Initialize all session state variables"""
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "main_menu"
    if 'my_words' not in st.session_state:
        st.session_state.my_words = []
    if 'vocabulary' not in st.session_state:
        st.session_state.vocabulary = []
    if 'game_state' not in st.session_state:
        st.session_state.game_state = {}
    if 'audio_playing' not in st.session_state:
        st.session_state.audio_playing = False

init_session_state()

# ============================================
# DATA LOADING FUNCTIONS
# ============================================
def load_vocabulary_from_json(file_paths):
    """Load vocabulary from multiple JSON files"""
    all_vocabulary = []
    
    for file_path in file_paths:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    vocabulary = json.load(f)
                    all_vocabulary.extend(vocabulary)
            except Exception as e:
                pass
    
    return all_vocabulary

@st.cache_data(ttl=3600)
def get_vocabulary():
    """Cached vocabulary loader"""
    json_paths = [
        "data/A1.json",
        "data/A2.json",
        "data/B1.json"
    ]
    return load_vocabulary_from_json(json_paths)

def search_words(search_term):
    """Search for words in vocabulary"""
    vocabulary = get_vocabulary()
    if not vocabulary or not search_term:
        return []
    
    search_term = search_term.lower().strip()
    results = []
    
    for word in vocabulary:
        vn_word = word.get('german', '').lower()
        english = word.get('english', '').lower()
        if search_term in vn_word or search_term in english:
            results.append(word)
    
    return results

def get_random_word():
    """Get a random word from vocabulary"""
    vocabulary = get_vocabulary()
    if vocabulary:
        return random.choice(vocabulary)
    return None

# ============================================
# AUDIO FUNCTIONS (Vietnamese TTS) - OPTIONAL
# ============================================
def text_to_speech(text, lang='vi', slow=False):
    """Convert text to speech and return audio bytes"""
    if not TTS_AVAILABLE:
        return None
    
    try:
        tts = gTTS(text=text, lang=lang, slow=slow)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
            tts.save(fp.name)
            with open(fp.name, 'rb') as audio_file:
                audio_bytes = audio_file.read()
            # Clean up temp file
            try:
                os.unlink(fp.name)
            except:
                pass
            return audio_bytes
    except Exception as e:
        return None

def get_audio_player(audio_bytes, key=None):
    """Create an HTML5 audio player for the given audio bytes"""
    if audio_bytes and TTS_AVAILABLE:
        try:
            b64 = base64.b64encode(audio_bytes).decode()
            audio_html = f"""
                <audio controls autoplay style="width: 100%; margin-top: 10px;">
                    <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
                </audio>
            """
            st.markdown(audio_html, unsafe_allow_html=True)
        except Exception as e:
            st.warning("🔊 Audio playback unavailable")

def speak_word(word_data):
    """Speak a Vietnamese word"""
    if not TTS_AVAILABLE:
        st.info("🔊 Text-to-speech is not available in this environment")
        return
    
    vn_word = word_data.get('german', '').strip()
    if vn_word:
        audio_bytes = text_to_speech(vn_word, lang='vi')
        if audio_bytes:
            get_audio_player(audio_bytes, key=f"word_{hash(vn_word)}")
        else:
            st.warning("🔊 Could not generate audio")

def speak_sentence(sentence):
    """Speak a Vietnamese sentence"""
    if not TTS_AVAILABLE:
        st.info("🔊 Text-to-speech is not available in this environment")
        return
    
    if sentence and sentence.strip():
        audio_bytes = text_to_speech(sentence, lang='vi')
        if audio_bytes:
            get_audio_player(audio_bytes, key=f"sentence_{hash(sentence)}")
        else:
            st.warning("🔊 Could not generate audio")

# ============================================
# MY WORDS MANAGER
# ============================================
class MyWordsManager:
    def __init__(self):
        self.words_file = "my_words.json"
        self.load_words()
    
    def load_words(self):
        """Load words from JSON file"""
        if os.path.exists(self.words_file):
            try:
                with open(self.words_file, 'r', encoding='utf-8') as f:
                    self.words = json.load(f)
            except:
                self.words = []
        else:
            self.words = []
        st.session_state.my_words = self.words
    
    def add_word(self, vn_word, english, example=""):
        """Add a word to My Words collection"""
        for word in self.words:
            if word.get('german', '').lower() == vn_word.lower():
                return False, "Word already in your collection!"
        
        new_word = {
            'german': vn_word,
            'english': english,
            'example': example,
            'source_deck': 'My Words'
        }
        self.words.append(new_word)
        self.save_words()
        st.session_state.my_words = self.words
        return True, "Word added successfully!"
    
    def save_words(self):
        """Save words to JSON file"""
        try:
            with open(self.words_file, 'w', encoding='utf-8') as f:
                json.dump(self.words, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            return False
    
    def get_words(self):
        return self.words
    
    def remove_word(self, index):
        """Remove a word by index"""
        if 0 <= index < len(self.words):
            removed = self.words.pop(index)
            self.save_words()
            st.session_state.my_words = self.words
            return True, f"Removed '{removed.get('german', '')}'"
        return False, "Word not found"

# ============================================
# PAGE RENDERING FUNCTIONS
# ============================================

def render_sidebar():
    """Render the sidebar navigation"""
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/323/323327.png", width=80)
        st.title("🇻🇳 Vietnamese")
        st.markdown("### Learning Portal")
        st.divider()
        
        # Navigation buttons
        if st.button("🏠 Main Menu", use_container_width=True):
            st.session_state.current_page = "main_menu"
            st.rerun()
        
        if st.button("📚 Vocabulary", use_container_width=True):
            st.session_state.current_page = "vocabulary"
            st.rerun()
        
        if st.button("⭐ My Words", use_container_width=True):
            st.session_state.current_page = "my_words"
            st.rerun()
        
        if st.button("🎭 Slang", use_container_width=True):
            st.session_state.current_page = "slang"
            st.rerun()
        
        if st.button("🎓 Verb Trainer", use_container_width=True):
            st.session_state.current_page = "verb_trainer"
            st.rerun()
        
        if st.button("🎮 Games", use_container_width=True):
            st.session_state.current_page = "games"
            st.rerun()
        
        st.divider()
        
        # Quick stats
        vocab_count = len(get_vocabulary())
        my_words_count = len(st.session_state.my_words)
        st.metric("Total Words", vocab_count)
        st.metric("My Words", my_words_count)
        
        # Gamification stats
        try:
            global_stats = gamification.gamification.get_stats()
            st.divider()
            st.metric("🌍 Global Level", global_stats.get('total_level', 1))
            st.metric("⭐ Total XP", global_stats.get('total_xp', 0))
            st.metric("🎮 Games Played", global_stats.get('total_games_played', 0))
        except:
            pass
        
        st.divider()
        st.caption("Made with ❤️")

def render_main_menu():
    """Render the main menu page"""
    st.title("🇻🇳 Welcome to the Vietnamese Learning Portal")
    st.markdown("### Choose an option below to start learning!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 30px; border-radius: 15px; text-align: center; color: white;">
            <h2 style="color: white;">📚</h2>
            <h3 style="color: white;">Vocabulary</h3>
            <p style="color: #e0e0e0;">Learn and practice vocabulary</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Explore Vocabulary", key="main_vocab", use_container_width=True):
            st.session_state.current_page = "vocabulary"
            st.rerun()
    
    with col2:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 30px; border-radius: 15px; text-align: center; color: white;">
            <h2 style="color: white;">🎮</h2>
            <h3 style="color: white;">Games</h3>
            <p style="color: #e0e0e0;">Learn while having fun</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Play Games", key="main_games", use_container_width=True):
            st.session_state.current_page = "games"
            st.rerun()
    
    with col3:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                    padding: 30px; border-radius: 15px; text-align: center; color: white;">
            <h2 style="color: white;">⭐</h2>
            <h3 style="color: white;">My Words</h3>
            <p style="color: #e0e0e0;">Your personal collection</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View My Words", key="main_mine", use_container_width=True):
            st.session_state.current_page = "my_words"
            st.rerun()
    
    st.markdown("---")
    
    # Quick access to other features
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎭 Slang", use_container_width=True):
            st.session_state.current_page = "slang"
            st.rerun()
    
    with col2:
        if st.button("🎓 Verb Trainer", use_container_width=True):
            st.session_state.current_page = "verb_trainer"
            st.rerun()
    
    with col3:
        if st.button("📊 Progress", use_container_width=True):
            show_progress_dashboard()

def show_progress_dashboard():
    """Show progress dashboard with gamification stats"""
    st.markdown("---")
    st.title("📊 Your Progress Dashboard")
    
    try:
        global_stats = gamification.gamification.get_stats()
        all_stats = gamification.gamification.get_all_stats()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🌍 Level", global_stats.get('total_level', 1))
            st.metric("⭐ Total XP", global_stats.get('total_xp', 0))
        with col2:
            st.metric("🎮 Games Played", global_stats.get('total_games_played', 0))
            st.metric("✅ Correct Answers", global_stats.get('total_correct_answers', 0))
        with col3:
            st.metric("📚 Vocabulary", len(get_vocabulary()))
            st.metric("⭐ My Words", len(st.session_state.my_words))
        
        st.markdown("---")
        st.markdown("### 📊 Game Progress")
        
        # Show stats for each game
        game_names = {
            "word_builder": "🧩 Word Builder",
            "word_order": "🔤 Word Order",
            "hangman": "🪢 Hangman",
            "german_quiz": "🧠 Quiz",
            "my_words": "📖 My Words"
        }
        
        for game_key, game_name in game_names.items():
            game_stats = all_stats["games"].get(game_key, {})
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.write(f"**{game_name}**")
            with col2:
                st.write(f"Level: {game_stats.get('level', 1)}")
            with col3:
                st.write(f"XP: {game_stats.get('xp', 0)}")
            with col4:
                st.write(f"Best: {game_stats.get('best_score', 0)}")
            st.divider()
        
        # Achievements
        st.markdown("### 🏆 Achievements")
        achievements = all_stats.get("achievements", {})
        achievement_icons = {
            "first_game": "🎮",
            "level_5": "🌟",
            "level_10": "🚀",
            "perfect_game": "💯",
            "streak_5": "🔥",
            "streak_10": "⚡"
        }
        
        cols = st.columns(3)
        col_idx = 0
        for achievement, unlocked in achievements.items():
            icon = achievement_icons.get(achievement, "🏅")
            if unlocked:
                cols[col_idx % 3].success(f"{icon} {achievement.replace('_', ' ').title()} ✅")
            else:
                cols[col_idx % 3].info(f"{icon} {achievement.replace('_', ' ').title()} ❌")
            col_idx += 1
    except Exception as e:
        st.warning("Gamification data not available yet. Play some games to start tracking progress!")

def render_vocabulary():
    """Render the vocabulary page"""
    st.title("📚 Vocabulary")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🔍 Search", "🎲 Random Word", "⭐ My Words", "🎭 Slang", "📖 All Words"])
    
    with tab1:
        st.subheader("Search Vietnamese Words")
        search_term = st.text_input("Enter Vietnamese or English word:", placeholder="e.g., xin chào")
        
        if search_term:
            results = search_words(search_term)
            
            if results:
                st.write(f"Found **{len(results)}** results:")
                for word in results:
                    with st.expander(f"🇻🇳 {word.get('german', '')}"):
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"**English:** {word.get('english', '')}")
                            if word.get('example'):
                                st.write(f"**Example:** {word.get('example', '')}")
                            st.caption(f"Source: {word.get('source_deck', 'Unknown')}")
                        with col2:
                            if TTS_AVAILABLE:
                                if st.button("🔊", key=f"search_speak_{word.get('german', '')}_{hash(str(word))}"):
                                    speak_word(word)
                            else:
                                st.caption("🔊 TTS unavailable")
                            
                            if st.button("➕ Add", key=f"search_add_{word.get('german', '')}_{hash(str(word))}"):
                                manager = MyWordsManager()
                                success, msg = manager.add_word(
                                    word.get('german', ''),
                                    word.get('english', ''),
                                    word.get('example', '')
                                )
                                if success:
                                    st.success(msg)
                                    st.rerun()
                                else:
                                    st.warning(msg)
            else:
                st.info(f"No results found for '{search_term}'")
    
    with tab2:
        st.subheader("🎲 Random Word")
        if st.button("Get Random Word"):
            word = get_random_word()
            if word:
                display_word_card(word)
    
    with tab3:
        my_words.render_my_words()
    
    with tab4:
        slang.render_slang()
    
    with tab5:
        st.subheader("All Vocabulary")
        vocabulary = get_vocabulary()
        if vocabulary:
            df_data = []
            for word in vocabulary[:100]:
                df_data.append({
                    'Vietnamese': word.get('german', ''),
                    'English': word.get('english', ''),
                    'Example': word.get('example', '')[:50] + '...' if len(word.get('example', '')) > 50 else word.get('example', ''),
                    'Source': word.get('source_deck', '')
                })
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
            if len(vocabulary) > 100:
                st.info(f"Showing first 100 of {len(vocabulary)} words")

def display_word_card(word):
    """Display a word card with details"""
    vn_word = word.get('german', '')
    english = word.get('english', '')
    example = word.get('example', '')
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.markdown(f"### 🇻🇳 {vn_word}")
        st.write(f"**English:** {english}")
        if example:
            st.write(f"**Example:** {example}")
        st.caption(f"Source: {word.get('source_deck', 'Unknown')}")
    with col2:
        if TTS_AVAILABLE:
            if st.button("🔊 Speak", key=f"random_speak_{hash(vn_word)}"):
                speak_word(word)
        else:
            st.caption("🔊 TTS unavailable")
    
    col3, col4, col5 = st.columns(3)
    with col3:
        if st.button("➕ Add to My Words", key=f"random_add_{hash(vn_word)}"):
            manager = MyWordsManager()
            success, msg = manager.add_word(vn_word, english, example)
            if success:
                st.success(msg)
                st.rerun()
            else:
                st.warning(msg)
    with col4:
        if st.button("🎲 Another", key=f"random_another"):
            st.rerun()

def render_games():
    """Render the games page"""
    st.title("🎮 Games")
    st.write("Choose a game to practice your Vietnamese!")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; text-align: center; border: 2px solid #e9ecef;">
            <h1>🪢</h1>
            <h3>Hangman</h3>
            <p>Guess the Vietnamese word</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Play Hangman", use_container_width=True):
            st.session_state.current_page = "hangman"
            st.rerun()
    
    with col2:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; text-align: center; border: 2px solid #e9ecef;">
            <h1>🧠</h1>
            <h3>Quiz</h3>
            <p>Test your knowledge</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Take Quiz", use_container_width=True):
            st.session_state.current_page = "quiz"
            st.rerun()
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; text-align: center; border: 2px solid #e9ecef;">
            <h1>🔤</h1>
            <h3>Word Order</h3>
            <p>Arrange words correctly</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Play Word Order", use_container_width=True):
            st.session_state.current_page = "word_order"
            st.rerun()
    
    with col4:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; text-align: center; border: 2px solid #e9ecef;">
            <h1>🧩</h1>
            <h3>Word Builder</h3>
            <p>Build Vietnamese words</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Play Word Builder", use_container_width=True):
            st.session_state.current_page = "word_builder"
            st.rerun()

# ============================================
# MAIN APP ROUTING
# ============================================

def main():
    """Main application entry point"""
    # Render sidebar navigation
    render_sidebar()
    
    # Render the selected page
    current_page = st.session_state.current_page
    
    try:
        if current_page == "main_menu":
            render_main_menu()
        elif current_page == "vocabulary":
            render_vocabulary()
        elif current_page == "my_words":
            my_words.render_my_words()
        elif current_page == "slang":
            slang.render_slang()
        elif current_page == "verb_trainer":
            verb_trainer.render_verb_trainer()
        elif current_page == "games":
            render_games()
        elif current_page == "hangman":
            hangman.render_hangman_game()
        elif current_page == "quiz":
            german_quiz.render_quiz_game()
        elif current_page == "word_order":
            word_order.render_word_order()
        elif current_page == "word_builder":
            word_builder.render_word_builder()
        else:
            render_main_menu()
    except Exception as e:
        st.error(f"Error loading page: {e}")
        st.info("Please check that all required data files exist in the 'data' folder.")
        render_main_menu()

if __name__ == "__main__":
    main()
