# word_order.py
"""
word_order.py - German Sentence Ordering Game for Streamlit
WITH GAMIFICATION INTEGRATION
"""

import streamlit as st
import json
import random
import gamification

class WordOrderGame:
    def __init__(self, sentences_file="data/word_order.json"):
        """Initialize the game with sentences from a JSON file."""
        self.sentences = self.load_sentences(sentences_file)
        self.current_sentence_index = None
        self.score = 0
        self.total_attempts = 0
        
    def load_sentences(self, filepath):
        """Load sentences from JSON file."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
        except FileNotFoundError:
            st.error(f"❌ Could not find {filepath}")
            return []
        except json.JSONDecodeError:
            st.error(f"❌ {filepath} contains invalid JSON")
            return []
    
    def get_random_sentence(self):
        """Get a random sentence from the loaded sentences."""
        if not self.sentences:
            return None
        
        self.current_sentence_index = random.randint(0, len(self.sentences) - 1)
        return self.sentences[self.current_sentence_index]
    
    def scramble_sentence(self, sentence):
        """Scramble the words of a German sentence."""
        if not sentence:
            return []
        
        words = sentence.split()
        
        if len(words) <= 3:
            scrambled = words.copy()
            random.shuffle(scrambled)
            return scrambled
        
        keep_first = random.choice([True, False])
        
        if keep_first and len(words) > 1:
            to_shuffle = words[1:]
            random.shuffle(to_shuffle)
            return [words[0]] + to_shuffle
        else:
            scrambled = words.copy()
            random.shuffle(scrambled)
            return scrambled
    
    def check_solution(self, user_words, correct_sentence):
        """Check if user's words match the correct sentence."""
        if not user_words:
            return False, "❌ No entry!"
        
        user_sentence = ' '.join(user_words)
        user_normalized = ' '.join(user_sentence.lower().split())
        correct_normalized = ' '.join(correct_sentence.lower().split())
        
        if user_normalized == correct_normalized:
            return True, "✅ Perfect! The sentence is correct!"
        
        user_words_set = set(user_normalized.split())
        correct_words_set = set(correct_normalized.split())
        
        if user_words_set == correct_words_set:
            return False, "❌ The order is incorrect!"
        
        user_list = user_normalized.split()
        correct_list = correct_normalized.split()
        
        if len(user_list) != len(correct_list):
            return False, f"❌ Wrong number of words."
        
        correct_positions = sum(1 for u, c in zip(user_list, correct_list) if u == c)
        
        if correct_positions > len(correct_list) / 2:
            return False, f"❌ Almost! {correct_positions} of {len(correct_list)} words are at the correct position."
        else:
            return False, "❌ Incorrect. Consider word order!"

def render_word_order():
    """Main function to render the Word Order game in Streamlit."""
    
    st.title("🔤 Word Order")
    st.markdown("Arrange the German words in the correct order!")
    
    # Initialize session state
    if 'word_order' not in st.session_state:
        st.session_state.word_order = WordOrderGame("data/word_order.json")
        st.session_state.word_order_current = None
        st.session_state.word_order_scrambled = []
        st.session_state.word_order_selected = []  # List of indices in click order
        st.session_state.word_order_attempts = 0
        st.session_state.word_order_score = 0
        st.session_state.word_order_solved = False
        st.session_state.word_order_result = None
        st.session_state.word_order_stats = {
            "sentences_solved": 0,
            "total_sentences": len(st.session_state.word_order.sentences) if st.session_state.word_order.sentences else 0,
            "current_streak": 0,
            "best_streak": 0,
            "session_xp": 0,
            "perfect_solves": 0,
            "first_try_correct": 0
        }
        st.session_state.word_order_attempts_this = 0
        st.session_state.word_order_show_solution = False
    
    game = st.session_state.word_order
    
    if not game.sentences:
        st.error("❌ No sentences loaded. Please check your data file.")
        return
    
    # Gamification stats
    global_stats = gamification.gamification.get_stats()
    word_order_stats = gamification.gamification.get_stats("word_order")
    stats = st.session_state.word_order_stats
    
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🌍 Global Level", global_stats.get('total_level', 1))
    with col2:
        st.metric("⭐ Global XP", global_stats.get('total_xp', 0))
    with col3:
        st.metric("🏆 Word Order Level", word_order_stats.get('level', 1))
    with col4:
        st.metric("⚡ Order XP", word_order_stats.get('xp', 0))
    
    st.markdown("---")
    
    # Session stats
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("📝 Solved", f"{stats['sentences_solved']}/{stats['total_sentences']}")
    with col2:
        st.metric("📊 Score", st.session_state.word_order_score)
    with col3:
        accuracy = (stats["first_try_correct"] / stats["sentences_solved"] * 100) if stats["sentences_solved"] > 0 else 0
        st.metric("🎯 1st Try", f"{accuracy:.0f}%")
    with col4:
        st.metric("🔥 Streak", stats['current_streak'])
    with col5:
        st.metric("⭐ Session XP", f"+{stats['session_xp']}")
    
    st.markdown("---")
    
    # Start new round if no current sentence
    if st.session_state.word_order_current is None:
        sentence = game.get_random_sentence()
        if sentence:
            st.session_state.word_order_current = sentence
            st.session_state.word_order_scrambled = game.scramble_sentence(sentence['german_sentence'])
            st.session_state.word_order_selected = []
            st.session_state.word_order_attempts_this = 0
            st.session_state.word_order_solved = False
            st.session_state.word_order_result = None
            st.session_state.word_order_show_solution = False
            st.rerun()
        else:
            st.warning("No sentences available!")
            return
    
    current = st.session_state.word_order_current
    scrambled = st.session_state.word_order_scrambled
    selected = st.session_state.word_order_selected
    
    # Display English sentence
    st.markdown("### 📖 English sentence:")
    st.markdown(f"""
    <div style="background: #f8f9fa; padding: 15px; border-radius: 10px; font-size: 18px;">
        {current['english_translation']}
    </div>
    """, unsafe_allow_html=True)
    
    # Display scrambled words
    st.markdown("### 🔀 Scrambled words:")
    st.caption("Click words in the correct order. Click again to deselect.")
    
    # Create a grid of word buttons
    cols = st.columns(min(5, len(scrambled)))
    
    for idx, word in enumerate(scrambled):
        col_idx = idx % min(5, len(scrambled))
        with cols[col_idx]:
            # Check if word is selected
            if idx in selected:
                position = selected.index(idx) + 1
                button_text = f"{word} ({position})"
                button_type = "primary"
                disabled = st.session_state.word_order_solved
            else:
                button_text = word
                button_type = "secondary"
                disabled = st.session_state.word_order_solved
            
            # Get the selected words for display in button label
            if st.button(
                button_text, 
                key=f"word_{idx}",
                use_container_width=True,
                disabled=disabled,
                type=button_type if button_type == "primary" else "secondary"
            ):
                if not st.session_state.word_order_solved:
                    if idx in selected:
                        # Deselect
                        selected.remove(idx)
                        # Update remaining positions
                        for i, sel_idx in enumerate(selected):
                            # Update button labels will happen on rerun
                            pass
                    else:
                        # Select (append to end)
                        selected.append(idx)
                    
                    st.rerun()
    
    # Display selected words in order
    st.markdown("### 📝 Your reconstruction:")
    selected_words = [scrambled[i] for i in selected]
    selected_text = ' '.join(selected_words) if selected_words else "Click words above to build your sentence..."
    
    st.markdown(f"""
    <div style="background: white; padding: 15px; border-radius: 10px; border: 2px solid #e9ecef; min-height: 60px; font-size: 18px;">
        {selected_text}
    </div>
    """, unsafe_allow_html=True)
    
    # Control buttons
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if st.button("✅ Check", use_container_width=True, disabled=st.session_state.word_order_solved):
            check_word_order()
    
    with col2:
        if st.button("🔄 Clear", use_container_width=True, disabled=st.session_state.word_order_solved):
            st.session_state.word_order_selected = []
            st.rerun()
    
    with col3:
        if st.button("💡 Show Solution", use_container_width=True):
            st.session_state.word_order_show_solution = True
            st.rerun()
    
    with col4:
        if st.button("📖 Instructions", use_container_width=True):
            show_word_order_instructions()
    
    with col5:
        if st.button("📊 Summary", use_container_width=True):
            show_word_order_summary()
    
    # Result display
    if st.session_state.word_order_result:
        result = st.session_state.word_order_result
        if result["success"]:
            st.success(result["message"])
            if result.get("xp", 0) > 0:
                st.info(f"🏆 +{result['xp']} XP")
                # Show XP breakdown
                if result.get("breakdown"):
                    breakdown = result["breakdown"]
                    bonuses = []
                    if breakdown.get("length_bonus", 0) > 0:
                        bonuses.append(f"Länge: +{breakdown['length_bonus']}")
                    if breakdown.get("streak_bonus", 0) > 0:
                        bonuses.append(f"Streak: +{breakdown['streak_bonus']}")
                    if breakdown.get("perfect_bonus", 0) > 0:
                        bonuses.append(f"Perfekt: +{breakdown['perfect_bonus']}")
                    if breakdown.get("first_try_bonus", 0) > 0:
                        bonuses.append(f"Erster Versuch: +{breakdown['first_try_bonus']}")
                    if breakdown.get("attempt_penalty", 0) > 0:
                        bonuses.append(f"Versuche: -{breakdown['attempt_penalty']}")
                    if bonuses:
                        st.caption(f"Details: {', '.join(bonuses)}")
        else:
            st.error(result["message"])
    
    # Solution display
    if st.session_state.word_order_show_solution:
        st.markdown("---")
        st.markdown("### 💡 Correct solution:")
        st.markdown(f"""
        <div style="background: #e8f4f8; padding: 15px; border-radius: 10px; font-size: 18px; border: 2px solid #3498db;">
            {current['german_sentence']}
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🔄 New Sentence", use_container_width=True):
            st.session_state.word_order_current = None
            st.session_state.word_order_show_solution = False
            st.rerun()
    
    # Next button (appears after solving)
    if st.session_state.word_order_solved:
        if st.button("➡️ Next Sentence", use_container_width=True):
            st.session_state.word_order_current = None
            st.session_state.word_order_selected = []
            st.session_state.word_order_result = None
            st.session_state.word_order_show_solution = False
            st.rerun()

def check_word_order():
    """Check the user's word order solution."""
    game = st.session_state.word_order
    current = st.session_state.word_order_current
    scrambled = st.session_state.word_order_scrambled
    selected = st.session_state.word_order_selected
    
    if not selected:
        st.session_state.word_order_result = {
            "success": False,
            "message": "❌ Please select some words first!"
        }
        return
    
    # Get selected words in click order
    selected_words = [scrambled[i] for i in selected]
    
    # Check solution
    is_correct, message = game.check_solution(
        selected_words,
        current['german_sentence']
    )
    
    st.session_state.word_order_attempts += 1
    st.session_state.word_order_attempts_this += 1
    
    if is_correct:
        # Update score
        st.session_state.word_order_score += 10
        
        # Update session stats
        stats = st.session_state.word_order_stats
        stats["sentences_solved"] += 1
        
        if not st.session_state.word_order_solved:
            stats["current_streak"] += 1
            st.session_state.word_order_solved = True
            
            if stats["current_streak"] > stats["best_streak"]:
                stats["best_streak"] = stats["current_streak"]
        
        # Calculate XP
        sentence_length = len(current['german_sentence'].split())
        is_perfect = all(word in selected_words for word in current['german_sentence'].split())
        is_first_try = (st.session_state.word_order_attempts_this == 1)
        
        if is_first_try:
            stats["first_try_correct"] += 1
        if is_perfect:
            stats["perfect_solves"] += 1
        
        total_xp, xp_breakdown = calculate_xp_for_sentence(
            sentence_length, 
            st.session_state.word_order_attempts_this,
            is_perfect,
            is_first_try
        )
        stats["session_xp"] += total_xp
        
        # Add XP to global system
        gamification.gamification.add_xp("word_order", total_xp, "Solved sentence")
        gamification.gamification.add_correct_answer("word_order")
        
        if st.session_state.word_order_score > gamification.gamification.get_stats("word_order").get("best_score", 0):
            gamification.gamification.update_best_score("word_order", st.session_state.word_order_score)
        
        # Build result message
        enhanced_message = f"✅ Perfect! (+10 points)"
        
        st.session_state.word_order_result = {
            "success": True,
            "message": enhanced_message,
            "xp": total_xp,
            "breakdown": xp_breakdown
        }
        
    else:
        # Wrong answer - reset streak if first attempt
        if st.session_state.word_order_attempts_this == 1 and not st.session_state.word_order_solved:
            stats = st.session_state.word_order_stats
            stats["current_streak"] = 0
        
        st.session_state.word_order_result = {
            "success": False,
            "message": message
        }
    
    st.rerun()

def calculate_xp_for_sentence(sentence_length, attempts_this_sentence, is_perfect=False, is_first_try=False):
    """Calculate XP for solving a sentence."""
    stats = st.session_state.word_order_stats
    
    base_xp = 3
    length_bonus = min(sentence_length // 3, 4)
    streak_bonus = min(stats["current_streak"] // 3, 3)
    attempt_penalty = min(attempts_this_sentence - 1, 2)
    perfect_bonus = 2 if is_perfect else 0
    first_try_bonus = 2 if is_first_try else 0
    
    total_xp = base_xp + length_bonus + streak_bonus + perfect_bonus + first_try_bonus - attempt_penalty
    total_xp = max(1, total_xp)
    
    return total_xp, {
        "base": base_xp,
        "length_bonus": length_bonus,
        "streak_bonus": streak_bonus,
        "attempt_penalty": attempt_penalty,
        "perfect_bonus": perfect_bonus,
        "first_try_bonus": first_try_bonus
    }

def show_word_order_instructions():
    """Show game instructions."""
    instructions = """
    ### 📖 Game Instructions
    
    1. Look at the English sentence
    2. Click on the German words in the correct order
    3. The order of your clicks will be saved
    4. Click 'Check' to verify your answer
    5. Each correct sentence gives 10 points
    
    ### 🏆 XP SYSTEM
    
    - **Base XP:** +3 per sentence
    - **Length bonus:** +1 XP per 3 words (max +4)
    - **Streak bonus:** +1 XP per 3 consecutive sentences (max +3)
    - **Perfect sentence:** +2 XP (all words correct)
    - **First try:** +2 XP
    - **Attempt penalty:** -1 XP per extra attempt
    
    ### 💡 Tips
    
    - Click a word again to deselect it
    - Numbers in parentheses show the click order
    - Pay attention to German sentence structure!
    """
    st.info(instructions)

def show_word_order_summary():
    """Show session summary."""
    stats = st.session_state.word_order_stats
    
    if stats["sentences_solved"] == 0:
        st.info("No sentences solved in this session yet.")
        return
    
    accuracy = (stats["first_try_correct"] / stats["sentences_solved"] * 100) if stats["sentences_solved"] > 0 else 0
    global_stats = gamification.gamification.get_stats()
    
    summary = f"""
    ### 📊 Session Summary
    
    - **Sentences solved:** {stats['sentences_solved']}/{stats['total_sentences']}
    - **Total points:** {st.session_state.word_order_score}
    - **Perfect solves:** {stats['perfect_solves']}
    - **Correct first try:** {accuracy:.1f}%
    - **Best sentence streak:** {stats['best_streak']}
    - **Total XP:** +{stats['session_xp']}
    
    ### 🏆 Global Stats
    - **Global Level:** {global_stats.get('total_level', 1)}
    - **Word Order Level:** {gamification.gamification.get_stats('word_order').get('level', 1)}
    """
    
    st.info(summary)

# Main function to call from the app
def start_word_order():
    """Wrapper function to render the word order game."""
    render_word_order()

# If run directly
if __name__ == "__main__":
    st.set_page_config(page_title="Word Order Game", page_icon="🔤")
    render_word_order()
