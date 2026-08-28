# my_words.py
"""
my_words.py - Personal Vocabulary Manager for Streamlit
With learning sessions and gamification
"""

import streamlit as st
import json
import os
import random
from datetime import datetime
import gamification

class MyWordsManager:
    """Manages the user's personal vocabulary with learning progress."""
    
    def __init__(self, data_file="data/my_words.json"):
        self.data_file = data_file
        self.words = []
        self.load_words()
    
    def load_words(self):
        """Load user's words from JSON file."""
        try:
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.words = json.load(f)
            else:
                self.words = []
        except Exception as e:
            st.error(f"Error loading personal words: {e}")
            self.words = []
    
    def save_words(self):
        """Save user's words to JSON file."""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.words, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            st.error(f"Error saving personal words: {e}")
            return False
    
    def add_word(self, german, english, example=""):
        """Add a new word to personal collection."""
        # Check for duplicates
        for word in self.words:
            if word['german'].lower() == german.lower():
                return False, "Word already exists in your collection!"
        
        new_word = {
            "id": len(self.words) + 1,
            "german": german.strip(),
            "english": english.strip(),
            "example": example.strip(),
            "added_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "learning_level": 0,  # 0 = new, 5 = mastered
            "correct_count": 0,
            "wrong_count": 0
        }
        
        self.words.append(new_word)
        self.save_words()
        
        # Add XP for adding a new word
        gamification.gamification.add_xp("my_words", 5, "Added new word")
        
        return True, f"Added: {german} = {english}"
    
    def get_random_word(self):
        """Get a completely random word from collection."""
        if not self.words:
            return None
        return random.choice(self.words)
    
    def get_word_for_learning(self):
        """Get a word for learning (prioritizes lower level words)."""
        if not self.words:
            return None
        
        # Prioritize words with lower learning levels
        weighted_words = []
        for word in self.words:
            level = word.get('learning_level', 0)
            # Higher weight for lower levels
            weight = 5 - level
            weighted_words.extend([word] * max(1, weight))
        
        return random.choice(weighted_words)
    
    def update_word_score(self, word_id, correct):
        """Update word's learning score."""
        for word in self.words:
            if word['id'] == word_id:
                if correct:
                    word['correct_count'] = word.get('correct_count', 0) + 1
                    word['learning_level'] = min(5, word.get('learning_level', 0) + 1)
                else:
                    word['wrong_count'] = word.get('wrong_count', 0) + 1
                    word['learning_level'] = max(0, word.get('learning_level', 0) - 1)
                
                self.save_words()
                return True
        return False
    
    def get_stats(self):
        """Get simple statistics."""
        if not self.words:
            return {"total": 0, "levels": [0]*6}
        
        levels = [0]*6
        for word in self.words:
            level = word.get('learning_level', 0)
            levels[min(level, 5)] += 1
        
        return {
            "total": len(self.words),
            "levels": levels
        }
    
    def get_level_color(self, level):
        """Get color for learning level."""
        colors = ['#e74c3c', '#e67e22', '#f1c40f', '#2ecc71', '#27ae60', '#16a085']
        return colors[min(level, 5)]
    
    def get_level_label(self, level):
        """Get label for learning level."""
        labels = ['🆕 New', '📖 Learning', '📗 Practicing', '📘 Familiar', '📙 Confident', '🎓 Mastered']
        return labels[min(level, 5)]

def render_my_words():
    """Main function to render My Words in Streamlit."""
    
    st.title("📖 My Words")
    st.markdown("Your personal Vietnamese vocabulary collection")
    
    # Initialize session state
    if 'my_words_manager' not in st.session_state:
        st.session_state.my_words_manager = MyWordsManager()
    if 'my_words_view' not in st.session_state:
        st.session_state.my_words_view = "main"  # main, add, learn
    if 'my_words_session' not in st.session_state:
        st.session_state.my_words_session = {
            "correct": 0,
            "total": 0,
            "streak": 0,
            "best_streak": 0,
            "session_xp": 0
        }
    if 'my_words_current_word' not in st.session_state:
        st.session_state.my_words_current_word = None
    if 'my_words_direction' not in st.session_state:
        st.session_state.my_words_direction = None
    if 'my_words_answered' not in st.session_state:
        st.session_state.my_words_answered = False
    
    manager = st.session_state.my_words_manager
    
    # Get stats
    stats = manager.get_stats()
    global_stats = gamification.gamification.get_stats()
    my_words_stats = gamification.gamification.get_stats("my_words")
    
    # ===== SIDEBAR STATS =====
    with st.sidebar:
        st.markdown("### 📊 My Words Stats")
        st.metric("Total Words", stats["total"])
        st.metric("🌍 Global Level", global_stats.get('total_level', 1))
        st.metric("⭐ Global XP", global_stats.get('total_xp', 0))
        st.metric("📚 Words Level", my_words_stats.get('level', 1))
        st.metric("🎯 Words XP", my_words_stats.get('xp', 0))
        
        # Learning level distribution
        if stats["total"] > 0:
            st.markdown("### 📈 Learning Progress")
            for level in range(6):
                count = stats['levels'][level]
                if count > 0:
                    color = manager.get_level_color(level)
                    label = manager.get_level_label(level)
                    st.markdown(f"<span style='color:{color}'>{label}</span>: {count} words", 
                               unsafe_allow_html=True)
    
    # ===== MAIN VIEW =====
    if st.session_state.my_words_view == "main":
        render_main_view(manager, stats, global_stats, my_words_stats)
    elif st.session_state.my_words_view == "add":
        render_add_word_view(manager)
    elif st.session_state.my_words_view == "learn":
        render_learning_session(manager)

def render_main_view(manager, stats, global_stats, my_words_stats):
    """Render the main view with stats and buttons."""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 20px; border-radius: 10px; text-align: center; color: white;">
            <h1 style="color: white;">➕</h1>
            <h3 style="color: white;">Add New Word</h3>
            <p style="color: #e0e0e0;">Add words to your personal collection</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Add Word", key="add_word_btn", use_container_width=True):
            st.session_state.my_words_view = "add"
            st.rerun()
    
    with col2:
        if stats["total"] > 0:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                        padding: 20px; border-radius: 10px; text-align: center; color: white;">
                <h1 style="color: white;">🎓</h1>
                <h3 style="color: white;">Learning Session</h3>
                <p style="color: #e0e0e0;">Practice your vocabulary</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Start Learning", key="learn_btn", use_container_width=True):
                st.session_state.my_words_session = {
                    "correct": 0,
                    "total": 0,
                    "streak": 0,
                    "best_streak": 0,
                    "session_xp": 0
                }
                st.session_state.my_words_view = "learn"
                st.rerun()
        else:
            st.info("Add some words first to start learning!")
    
    # Word list
    if stats["total"] > 0:
        st.markdown("---")
        st.markdown("### 📚 Your Words")
        
        # Search/filter
        search_term = st.text_input("🔍 Search words:", placeholder="Search by Vietnamese or English...")
        
        words_to_show = manager.words
        if search_term:
            search_term = search_term.lower()
            words_to_show = [w for w in words_to_show 
                           if search_term in w['german'].lower() or 
                              search_term in w['english'].lower()]
        
        if not words_to_show:
            st.info("No words match your search.")
        else:
            # Display words in a table-like format
            for word in words_to_show:
                level = word.get('learning_level', 0)
                color = manager.get_level_color(level)
                label = manager.get_level_label(level)
                
                with st.expander(f"🇻🇳 {word['german']} - 🇬🇧 {word['english']}"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**Level:** <span style='color:{color}'>{label}</span>", 
                                unsafe_allow_html=True)
                        st.write(f"**Correct:** {word.get('correct_count', 0)}")
                        st.write(f"**Wrong:** {word.get('wrong_count', 0)}")
                        if word.get('example'):
                            st.write(f"**Example:** {word['example']}")
                        st.caption(f"Added: {word.get('added_date', 'Unknown')}")
                    with col2:
                        # Delete button
                        if st.button("🗑️ Delete", key=f"del_{word['id']}"):
                            manager.words.remove(word)
                            manager.save_words()
                            st.success(f"Removed '{word['german']}'")
                            st.rerun()

def render_add_word_view(manager):
    """Render the add word form."""
    
    st.markdown("### ➕ Add New Word")
    
    # Back button
    if st.button("← Back to My Words"):
        st.session_state.my_words_view = "main"
        st.rerun()
    
    st.markdown("---")
    
    with st.form("add_word_form"):
        german = st.text_input("🇻🇳 Vietnamese Word:", placeholder="e.g., xin chào")
        english = st.text_input("🇬🇧 English Translation:", placeholder="e.g., hello")
        example = st.text_input("💬 Example Sentence (optional):", placeholder="e.g., Xin chào, bạn khỏe không?")
        
        submitted = st.form_submit_button("💾 Save Word")
        
        if submitted:
            if not german or not english:
                st.error("Please fill out both Vietnamese and English fields!")
            else:
                success, message = manager.add_word(german, english, example)
                if success:
                    st.success(f"✅ {message} +5 XP!")
                    # Add XP notification
                    st.balloons()
                    # Return to main view after short delay
                    import time
                    time.sleep(1.5)
                    st.session_state.my_words_view = "main"
                    st.rerun()
                else:
                    st.error(f"❌ {message}")

def render_learning_session(manager):
    """Render the learning session."""
    
    st.markdown("### 🎓 Learning Session")
    
    # Back button
    if st.button("← End Session"):
        # Show summary
        session = st.session_state.my_words_session
        if session["total"] > 0:
            accuracy = (session["correct"] / session["total"]) * 100
            st.info(f"""
            ### 📊 Session Summary
            - **Correct:** {session['correct']}/{session['total']} ({accuracy:.1f}%)
            - **Best Streak:** {session['best_streak']}
            - **Session XP:** +{session['session_xp']}
            """)
        
        st.session_state.my_words_view = "main"
        st.rerun()
    
    # Check if there are words to learn
    if not manager.words:
        st.warning("You don't have any words yet! Add some words first.")
        return
    
    # Session stats
    session = st.session_state.my_words_session
    accuracy = (session["correct"] / session["total"] * 100) if session["total"] > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("✅ Correct", f"{session['correct']}/{session['total']}")
    with col2:
        st.metric("📊 Accuracy", f"{accuracy:.0f}%")
    with col3:
        st.metric("🔥 Streak", session["streak"])
    with col4:
        st.metric("⭐ XP", f"+{session['session_xp']}")
    
    st.markdown("---")
    
    # Initialize or get current word
    if st.session_state.my_words_current_word is None or st.session_state.my_words_answered:
        # Get a new word
        word = manager.get_word_for_learning()
        if word:
            st.session_state.my_words_current_word = word
            st.session_state.my_words_direction = random.choice(['de-en', 'en-de'])
            st.session_state.my_words_answered = False
            st.rerun()
        else:
            st.warning("No words available!")
            return
    
    current_word = st.session_state.my_words_current_word
    direction = st.session_state.my_words_direction
    
    if not current_word:
        return
    
    # Display the question
    if direction == 'de-en':
        st.markdown("### Translate into English:")
        st.markdown(f"## 🇻🇳 **{current_word['german']}**")
        expected_answer = current_word['english'].lower().strip()
    else:
        st.markdown("### Translate into Vietnamese:")
        st.markdown(f"## 🇬🇧 **{current_word['english']}**")
        expected_answer = current_word['german'].lower().strip()
    
    # Show example if available
    if current_word.get('example'):
        st.caption(f"💡 Example: {current_word['example']}")
    
    # Show learning level
    level = current_word.get('learning_level', 0)
    color = manager.get_level_color(level)
    label = manager.get_level_label(level)
    st.markdown(f"**Level:** <span style='color:{color}'>{label}</span>", unsafe_allow_html=True)
    
    # Answer input
    if not st.session_state.my_words_answered:
        with st.form("learn_form"):
            user_answer = st.text_input("Your answer:", placeholder="Type your answer here...", key="learn_answer")
            submitted = st.form_submit_button("📤 Check Answer")
            
            if submitted:
                if not user_answer:
                    st.warning("Please enter an answer!")
                else:
                    # Check answer
                    is_correct = user_answer.strip().lower() == expected_answer
                    
                    if is_correct:
                        session["total"] += 1
                        session["correct"] += 1
                        session["streak"] += 1
                        
                        if session["streak"] > session["best_streak"]:
                            session["best_streak"] = session["streak"]
                        
                        # Calculate XP
                        base_xp = 1
                        streak_bonus = min(session["streak"] // 5, 3)
                        xp_earned = base_xp + streak_bonus
                        session["session_xp"] += xp_earned
                        
                        # Add XP to global system
                        gamification.gamification.add_xp("my_words", xp_earned, "Correct answer in learning session")
                        gamification.gamification.add_correct_answer("my_words")
                        
                        # Update word score
                        manager.update_word_score(current_word['id'], True)
                        
                        st.success(f"✅ Correct! +{xp_earned} XP" + 
                                 (f" (Streak bonus: +{streak_bonus})" if streak_bonus > 0 else ""))
                        st.balloons()
                        
                    else:
                        session["total"] += 1
                        session["streak"] = 0
                        
                        # Update word score
                        manager.update_word_score(current_word['id'], False)
                        
                        st.error(f"❌ Almost! Correct answer: **{expected_answer.title()}**")
                    
                    st.session_state.my_words_answered = True
                    st.rerun()
    else:
        # Show next button
        if st.button("➡️ Next Word"):
            st.session_state.my_words_current_word = None
            st.session_state.my_words_answered = False
            st.rerun()

# Main function to call from the app
def start_my_words():
    """Wrapper function to render My Words."""
    render_my_words()

# If run directly
if __name__ == "__main__":
    st.set_page_config(page_title="My Words", page_icon="📖")
    render_my_words()
