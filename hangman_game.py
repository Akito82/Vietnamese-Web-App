# hangman_game.py
"""
hangman_game.py - Hangman Game for Streamlit
WITH ENHANCED GAMIFICATION
"""

import streamlit as st
import random
import gamification

class HangmanGame:
    def __init__(self, vocabulary_list):
        self.vocabulary = vocabulary_list
        self.current_word = ""
        self.current_translation = ""
        self.guessed_letters = set()
        self.wrong_guesses = 0
        self.max_wrong = 8
        
        # Vietnamese character mapping for display
        self.vietnamese_chars = {
            'A': ['A', 'Á', 'À', 'Ả', 'Ã', 'Ạ', 'Ă', 'Ắ', 'Ằ', 'Ẳ', 'Ẵ', 'Ặ', 'Â', 'Ấ', 'Ầ', 'Ẩ', 'Ẫ', 'Ậ'],
            'E': ['E', 'É', 'È', 'Ẻ', 'Ẽ', 'Ẹ', 'Ê', 'Ế', 'Ề', 'Ể', 'Ễ', 'Ệ'],
            'I': ['I', 'Í', 'Ì', 'Ỉ', 'Ĩ', 'Ị'],
            'O': ['O', 'Ó', 'Ò', 'Ỏ', 'Õ', 'Ọ', 'Ô', 'Ố', 'Ồ', 'Ổ', 'Ỗ', 'Ộ', 'Ơ', 'Ớ', 'Ờ', 'Ở', 'Ỡ', 'Ợ'],
            'U': ['U', 'Ú', 'Ù', 'Ủ', 'Ũ', 'Ụ', 'Ư', 'Ứ', 'Ừ', 'Ử', 'Ữ', 'Ự'],
            'Y': ['Y', 'Ý', 'Ỳ', 'Ỷ', 'Ỹ', 'Ỵ'],
            'D': ['D', 'Đ']
        }
        
        self.base_letters = ['A', 'E', 'I', 'O', 'U', 'Y', 'D']
        self.consonants = ['B', 'C', 'D', 'Đ', 'G', 'H', 'K', 'L', 'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'V', 'X']
        
        # Session stats
        self.session_stats = {
            "games_played": 0,
            "games_won": 0,
            "current_streak": 0,
            "best_streak": 0,
            "total_letters_guessed": 0,
            "session_xp": 0
        }
        
        # Vietnamese keyboard layout
        self.keyboard_rows = [
            ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
            ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L'],
            ['Z', 'X', 'C', 'V', 'B', 'N', 'M'],
            ['Đ', 'Ư', 'Ơ', 'Ă', 'Â', 'Ê', 'Ô']
        ]
    
    def get_hangman_word(self):
        """Get a word suitable for hangman with translation."""
        suitable_words = []
        
        for word_entry in self.vocabulary:
            vietnamese_word = word_entry.get('german', '').strip().upper()
            english_translation = word_entry.get('english', '').strip()
            
            # Filter criteria
            if (3 <= len(vietnamese_word) <= 12 and
                ' ' not in vietnamese_word and
                english_translation):
                suitable_words.append(word_entry)
        
        if suitable_words:
            return random.choice(suitable_words)
        elif self.vocabulary:
            return random.choice(self.vocabulary)
        return None
    
    def new_game(self):
        """Start a new game with a random word."""
        word_entry = self.get_hangman_word()
        
        if not word_entry:
            return False
        
        self.current_word = word_entry.get('german', '').strip().upper()
        self.current_translation = word_entry.get('english', '').strip()
        self.guessed_letters = set()
        self.wrong_guesses = 0
        
        return True
    
    def guess_letter(self, letter):
        """Handle a letter guess."""
        if letter in self.guessed_letters:
            return {"status": "already_guessed", "message": f"'{letter}' already guessed!"}
        
        self.guessed_letters.add(letter)
        
        if letter in self.current_word:
            self.session_stats["total_letters_guessed"] += 1
            return {"status": "correct", "message": f"✅ '{letter}' is in the word!"}
        else:
            self.wrong_guesses += 1
            return {"status": "wrong", "message": f"❌ '{letter}' is not in the word!"}
    
    def show_hint(self):
        """Reveal a random unguessed letter."""
        unguessed_letters = [c for c in self.current_word if c not in self.guessed_letters]
        
        if unguessed_letters:
            hint_letter = random.choice(unguessed_letters)
            self.guessed_letters.add(hint_letter)
            return {"letter": hint_letter, "message": f"💡 Revealed: '{hint_letter}'"}
        return {"message": "No letters left to reveal!"}
    
    def get_display_word(self):
        """Get the word display with underscores."""
        display = ""
        for char in self.current_word:
            if char in self.guessed_letters:
                display += char + " "
            else:
                display += "_ "
        return display.strip()
    
    def get_remaining_letters(self):
        """Get count of remaining unguessed letters."""
        return len([c for c in self.current_word if c not in self.guessed_letters])
    
    def is_game_won(self):
        """Check if the game is won."""
        return all(c in self.guessed_letters for c in self.current_word)
    
    def is_game_lost(self):
        """Check if the game is lost."""
        return self.wrong_guesses >= self.max_wrong
    
    def calculate_xp_for_win(self):
        """Calculate XP for winning a hangman game."""
        base_xp = 5
        perfect_bonus = 3 if self.wrong_guesses == 0 else 0
        length_bonus = min(len(self.current_word) // 3, 4)
        streak_bonus = min(self.session_stats["current_streak"] // 3, 5)
        
        total_xp = base_xp + perfect_bonus + length_bonus + streak_bonus
        
        return total_xp, {
            "base": base_xp,
            "perfect_bonus": perfect_bonus,
            "length_bonus": length_bonus,
            "streak_bonus": streak_bonus
        }
    
    def get_hangman_drawing(self):
        """Return hangman drawing as ASCII art (for display)."""
        stages = [
            """
               _______
              |/      |
              |      
              |      
              |      
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |      
              |      
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |       |
              |      
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |      /|
              |      
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |      /|\\
              |      
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |      /|\\
              |      / 
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |      /|\\
              |      / \\
              |      
             _|_____
            """,
            """
               _______
              |/      |
              |      (_)
              |      /|\\
              |      / \\
              |      💀
             _|_____
            """
        ]
        return stages[min(self.wrong_guesses, len(stages) - 1)]

def render_hangman_game():
    """Main function to render the Hangman game in Streamlit."""
    
    st.title("🪢 Hangman - Tiếng Việt")
    st.markdown("Guess the Vietnamese word!")
    
    # Initialize game in session state
    if 'hangman' not in st.session_state:
        st.session_state.hangman = None
        st.session_state.hangman_stats = {
            "games_played": 0,
            "games_won": 0,
            "current_streak": 0,
            "best_streak": 0,
            "total_letters_guessed": 0,
            "session_xp": 0
        }
        st.session_state.hangman_result = None
        st.session_state.hangman_hint_used = False
    
    # Get vocabulary
    from streamlit_app import get_vocabulary  # Import from main app
    vocabulary = get_vocabulary()
    
    if not vocabulary:
        st.error("No vocabulary loaded! Please check your data files.")
        return
    
    # Initialize game if not exists
    if st.session_state.hangman is None:
        st.session_state.hangman = HangmanGame(vocabulary)
        if not st.session_state.hangman.new_game():
            st.error("Could not start a new game. Please check your vocabulary.")
            return
    
    game = st.session_state.hangman
    stats = st.session_state.hangman_stats
    
    # ===== GAMIFICATION STATS DISPLAY =====
    st.markdown("---")
    
    # Global stats
    global_stats = gamification.gamification.get_stats()
    hangman_stats = gamification.gamification.get_stats("hangman")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🌍 Global Level", global_stats.get('total_level', 1))
    with col2:
        st.metric("⭐ Global XP", global_stats.get('total_xp', 0))
    with col3:
        st.metric("🎯 Hangman Level", hangman_stats.get('level', 1))
    with col4:
        st.metric("⚡ Hangman XP", hangman_stats.get('xp', 0))
    
    # Session stats
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("🎮 Games", f"{stats['games_won']}/{stats['games_played']}")
    with col2:
        win_rate = (stats['games_won'] / stats['games_played'] * 100) if stats['games_played'] > 0 else 0
        st.metric("📊 Win Rate", f"{win_rate:.0f}%")
    with col3:
        st.metric("🔥 Streak", stats['current_streak'])
    with col4:
        st.metric("🏆 Best Streak", stats['best_streak'])
    with col5:
        st.metric("⚡ Session XP", f"+{stats['session_xp']}")
    
    st.markdown("---")
    
    # ===== GAME DISPLAY =====
    
    # English hint
    st.markdown(f"**💡 English translation:** *{game.current_translation}*")
    
    # Word display
    display_word = game.get_display_word()
    st.markdown(f"### 📝 **{display_word}**")
    
    # Remaining letters
    remaining = game.get_remaining_letters()
    st.caption(f"Remaining letters: {remaining}")
    
    # Hangman drawing
    st.markdown("---")
    st.markdown("### 🎨 Hangman")
    st.text(game.get_hangman_drawing())
    
    # Wrong guesses count
    st.markdown(f"**Wrong guesses:** {game.wrong_guesses}/{game.max_wrong}")
    
    # Status message
    if st.session_state.hangman_result:
        if "correct" in st.session_state.hangman_result:
            st.success(st.session_state.hangman_result)
        elif "wrong" in st.session_state.hangman_result:
            st.error(st.session_state.hangman_result)
        else:
            st.info(st.session_state.hangman_result)
    
    # ===== CHECK GAME OVER =====
    if game.is_game_won():
        st.balloons()
        stats["games_played"] += 1
        stats["games_won"] += 1
        stats["current_streak"] += 1
        
        if stats["current_streak"] > stats["best_streak"]:
            stats["best_streak"] = stats["current_streak"]
        
        # Calculate XP
        total_xp, xp_breakdown = game.calculate_xp_for_win()
        stats["session_xp"] += total_xp
        
        # Add XP to global system
        gamification.gamification.add_xp("hangman", total_xp, "Won hangman game")
        gamification.gamification.add_correct_answer("hangman")
        gamification.gamification.update_best_score("hangman", stats["current_streak"])
        
        # Show XP breakdown
        st.markdown(f"""
        ### 🎉 Chúc mừng! You won!
        
        **Word:** {game.current_word}
        **English:** {game.current_translation}
        
        **🏆 XP Breakdown:**
        - Base XP: +{xp_breakdown['base']}
        - Perfect bonus: +{xp_breakdown['perfect_bonus']} {'🎯' if xp_breakdown['perfect_bonus'] > 0 else ''}
        - Length bonus: +{xp_breakdown['length_bonus']}
        - Streak bonus: +{xp_breakdown['streak_bonus']}
        - **Total: +{total_xp} XP**
        """)
        
        if st.button("🔄 New Game", key="win_new_game"):
            st.session_state.hangman = HangmanGame(vocabulary)
            st.session_state.hangman.new_game()
            st.session_state.hangman_result = None
            st.rerun()
        return
    
    if game.is_game_lost():
        stats["games_played"] += 1
        stats["current_streak"] = 0
        
        # Consolation XP
        consolation_xp = 1
        stats["session_xp"] += consolation_xp
        gamification.gamification.add_xp("hangman", consolation_xp, "Lost hangman game")
        
        st.markdown(f"""
        ### 😢 Game Over!
        
        **Word:** {game.current_word}
        **English:** {game.current_translation}
        
        **💔 Consolation XP:** +{consolation_xp}
        """)
        
        if st.button("🔄 Try Again", key="lose_new_game"):
            st.session_state.hangman = HangmanGame(vocabulary)
            st.session_state.hangman.new_game()
            st.session_state.hangman_result = None
            st.rerun()
        return
    
    # ===== KEYBOARD =====
    st.markdown("### ⌨️ Vietnamese Keyboard")
    st.caption("Click a letter to guess it. Letters with diacritics are included.")
    
    # Keyboard display
    for row in game.keyboard_rows:
        cols = st.columns(len(row))
        for idx, letter in enumerate(row):
            # Check if letter has been guessed
            guessed = letter in game.guessed_letters
            in_word = letter in game.current_word if guessed else False
            
            # Determine button style
            if guessed:
                if in_word:
                    btn_label = f"✅ {letter}"
                    btn_type = "success"
                else:
                    btn_label = f"❌ {letter}"
                    btn_type = "error"
                disabled = True
            else:
                btn_label = letter
                btn_type = "primary"
                disabled = False
            
            with cols[idx]:
                if st.button(btn_label, key=f"key_{letter}", use_container_width=True, disabled=disabled):
                    result = game.guess_letter(letter)
                    st.session_state.hangman_result = result["message"]
                    
                    # Update stats on correct guess
                    if result["status"] == "correct":
                        st.session_state.hangman_stats["total_letters_guessed"] += 1
                    
                    st.rerun()
    
    # ===== HINT AND ACTION BUTTONS =====
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💡 Show Hint", use_container_width=True):
            if st.session_state.hangman_hint_used:
                st.warning("Hint already used in this game!")
            else:
                hint_result = game.show_hint()
                st.session_state.hangman_result = hint_result["message"]
                st.session_state.hangman_hint_used = True
                st.rerun()
    
    with col2:
        if st.button("🔄 New Game", use_container_width=True):
            st.session_state.hangman = HangmanGame(vocabulary)
            st.session_state.hangman.new_game()
            st.session_state.hangman_result = None
            st.session_state.hangman_hint_used = False
            st.rerun()
    
    with col3:
        if st.button("📊 Summary", use_container_width=True):
            show_hangman_summary()
    
    # ===== GAME INSTRUCTIONS =====
    with st.expander("📖 Game Instructions"):
        st.markdown("""
        ### How to Play
        
        1. A Vietnamese word is hidden (shown as underscores)
        2. The English translation is given as a hint
        3. Click letters on the Vietnamese keyboard to guess
        4. Correct letters will appear in the word
        5. Wrong letters will add parts to the hangman
        6. Win by guessing all letters before the hangman is complete
        
        ### 🏆 XP System
        
        - **Win:** +5 base XP
        - **Perfect game:** +3 bonus XP (no wrong guesses)
        - **Long words:** +1 XP per 3 letters (max +4)
        - **Win streak:** +1 XP per 3 wins (max +5)
        - **Loss:** +1 consolation XP
        
        ### 💡 Tips
        
        - Use the English hint to help you think of the Vietnamese word
        - Focus on common letters first (A, E, I, O, U)
        - Use the hint if you're stuck
        """)

def show_hangman_summary():
    """Show hangman session summary."""
    stats = st.session_state.hangman_stats
    game = st.session_state.hangman
    
    if stats["games_played"] == 0:
        st.info("No games played in this session yet.")
        return
    
    win_rate = (stats["games_won"] / stats["games_played"] * 100) if stats["games_played"] > 0 else 0
    
    summary = f"""
    ### 📊 Hangman Session Summary
    
    - **Games played:** {stats['games_played']}
    - **Games won:** {stats['games_won']} ({win_rate:.1f}%)
    - **Best streak:** {stats['best_streak']}
    - **Current streak:** {stats['current_streak']}
    - **Total letters guessed:** {stats['total_letters_guessed']}
    - **Total XP this session:** +{stats['session_xp']}
    
    ### 🏆 Global Stats
    
    - **Global Level:** {gamification.gamification.get_stats().get('total_level', 1)}
    - **Hangman Level:** {gamification.gamification.get_stats('hangman').get('level', 1)}
    - **Hangman Best Streak:** {gamification.gamification.get_stats('hangman').get('best_score', 0)}
    """
    
    st.info(summary)

# Main function to call from the app
def start_hangman_game():
    """Wrapper function to render the hangman game."""
    render_hangman_game()

# If run directly
if __name__ == "__main__":
    st.set_page_config(page_title="Hangman Game", page_icon="🪢")
    # This would need vocabulary to run standalone
    st.warning("Please run this from the main app with vocabulary loaded.")
