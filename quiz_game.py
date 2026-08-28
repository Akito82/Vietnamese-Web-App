# quiz_game.py
"""
quiz_game.py - Vietnamese Quiz Game Module for Streamlit
WITH ENHANCED GAMIFICATION (Hangman-style)
"""

import streamlit as st
import json
import random
import os
from datetime import datetime
import gamification  # Import the gamification module

class GermanQuizGame:
    def __init__(self, quiz_file="data/quiz.json"):
        """Initialize the quiz game with questions from JSON file."""
        self.quiz_file = quiz_file
        self.questions = self.load_quiz()
        self.current_question = None
        self.current_options = []
        self.score = 0
        self.total_questions = 0
        self.answered_questions = set()
    
    def load_quiz(self):
        """Load quiz questions from JSON file."""
        try:
            if not os.path.exists(self.quiz_file):
                st.error(f"❌ Could not find {self.quiz_file}")
                return []
            
            with open(self.quiz_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            valid_questions = []
            for item in data:
                if 'question' in item and 'right' in item and 'wrong' in item and 'wrong2' in item:
                    valid_questions.append(item)
            
            return valid_questions
            
        except json.JSONDecodeError:
            st.error(f"❌ {self.quiz_file} contains invalid JSON")
            return []
        except Exception as e:
            st.error(f"❌ Error loading quiz: {e}")
            return []
    
    def get_random_question(self):
        """Get a random question that hasn't been asked yet."""
        if not self.questions:
            return None
        
        if len(self.answered_questions) >= len(self.questions):
            self.answered_questions.clear()
        
        available_indices = [i for i in range(len(self.questions)) 
                            if i not in self.answered_questions]
        
        if not available_indices:
            return None
        
        question_index = random.choice(available_indices)
        self.answered_questions.add(question_index)
        self.current_question = self.questions[question_index]
        self.prepare_options()
        
        return self.current_question
    
    def prepare_options(self):
        """Prepare answer options in random order."""
        if not self.current_question:
            return []
        
        all_options = [
            self.current_question['right'],
            self.current_question['wrong'],
            self.current_question['wrong2']
        ]
        random.shuffle(all_options)
        self.current_options = all_options
        return all_options
    
    def check_answer(self, selected_answer):
        """Check if the selected answer is correct."""
        if not self.current_question:
            return False, "No active question"
        
        is_correct = (selected_answer == self.current_question['right'])
        
        if is_correct:
            self.score += 10
            message = "✅ Correct! Well done!"
        else:
            message = f"❌ Wrong. The right answer is: {self.current_question['right']}"
        
        self.total_questions += 1
        return is_correct, message
    
    def get_score_percentage(self):
        """Calculate the score percentage."""
        if self.total_questions == 0:
            return 0
        return (self.score / (self.total_questions * 10)) * 100
    
    def reset_score(self):
        """Reset the game score."""
        self.score = 0
        self.total_questions = 0
        self.answered_questions.clear()

def render_quiz_game():
    """Main function to render the Quiz game in Streamlit."""
    
    st.title("🧠 Vietnamese Quiz")
    st.markdown("Test your Vietnamese knowledge!")
    
    # Initialize game in session state
    if 'quiz_game' not in st.session_state:
        st.session_state.quiz_game = GermanQuizGame("data/quiz.json")
        st.session_state.quiz_selected_answer = None
        st.session_state.quiz_answered = False
        st.session_state.quiz_attempts = 0
        st.session_state.quiz_show_result = False
        st.session_state.quiz_current_question = None
        st.session_state.quiz_options = []
        
        # Session stats (Hangman-style)
        st.session_state.quiz_session_stats = {
            "correct_answers": 0,
            "total_questions": 0,
            "current_streak": 0,
            "best_streak": 0,
            "session_xp": 0,
            "perfect_answers": 0,
            "games_played": 0,
            "games_won": 0
        }
    
    # Get quiz instance
    quiz = st.session_state.quiz_game
    stats = st.session_state.quiz_session_stats
    
    # ===== GAMIFICATION STATS DISPLAY =====
    st.markdown("---")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Global stats
    global_stats = gamification.gamification.get_stats()
    
    with col1:
        st.metric("🌍 Global Level", global_stats.get('total_level', 1))
    with col2:
        st.metric("⭐ Global XP", global_stats.get('total_xp', 0))
    with col3:
        st.metric("🏆 Quiz Level", 
                 gamification.gamification.get_stats('german_quiz').get('level', 1))
    with col4:
        st.metric("🎯 Quiz XP", 
                 gamification.gamification.get_stats('german_quiz').get('xp', 0))
    
    # Session stats
    st.markdown("---")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        accuracy = (stats["correct_answers"] / stats["total_questions"] * 100) if stats["total_questions"] > 0 else 0
        st.metric("✅ Correct", f"{stats['correct_answers']}/{stats['total_questions']}")
    with col2:
        st.metric("📊 Accuracy", f"{accuracy:.0f}%")
    with col3:
        st.metric("🔥 Streak", stats["current_streak"])
    with col4:
        st.metric("🏆 Best Streak", stats["best_streak"])
    with col5:
        st.metric("⚡ Session XP", f"+{stats['session_xp']}")
    
    st.markdown("---")
    
    # Score display
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Points", quiz.score)
    with col2:
        st.metric("Questions", quiz.total_questions)
    with col3:
        percentage = quiz.get_score_percentage()
        st.metric("Correct %", f"{percentage:.1f}%")
    
    st.markdown("---")
    
    # ===== GAME LOGIC =====
    
    def calculate_xp_for_answer(is_correct, is_first_try=True):
        """Calculate XP for answering a question (Hangman-style with bonuses)."""
        if not is_correct:
            return 0, {}
        
        base_xp = 3
        streak_bonus = min(stats["current_streak"] // 3, 5)
        first_try_bonus = 2 if is_first_try else 0
        complexity_bonus = 1
        
        total_xp = base_xp + streak_bonus + first_try_bonus + complexity_bonus
        
        return total_xp, {
            "base": base_xp,
            "streak_bonus": streak_bonus,
            "first_try_bonus": first_try_bonus,
            "complexity_bonus": complexity_bonus
        }
    
    def calculate_game_completion_xp():
        """Calculate XP for completing a game session."""
        if stats["total_questions"] == 0:
            return 0, {}
        
        accuracy = (stats["correct_answers"] / stats["total_questions"]) * 100
        game_won = accuracy >= 80
        
        if not game_won:
            return 1, {"consolation": 1}
        
        base_xp = 10
        
        accuracy_bonus = 0
        if accuracy >= 90:
            accuracy_bonus = 5
        elif accuracy >= 80:
            accuracy_bonus = 3
        
        streak_bonus = min(stats["current_streak"] // 5, 8)
        
        perfect_bonus = 0
        perfect_rate = (stats["perfect_answers"] / stats["correct_answers"]) * 100 if stats["correct_answers"] > 0 else 0
        if perfect_rate >= 90:
            perfect_bonus = 4
        elif perfect_rate >= 75:
            perfect_bonus = 2
        
        total_xp = base_xp + accuracy_bonus + streak_bonus + perfect_bonus
        
        return total_xp, {
            "base": base_xp,
            "accuracy_bonus": accuracy_bonus,
            "streak_bonus": streak_bonus,
            "perfect_bonus": perfect_bonus,
            "game_won": True
        }
    
    def load_new_question():
        """Load and display a new question."""
        st.session_state.quiz_answered = False
        st.session_state.quiz_selected_answer = None
        st.session_state.quiz_attempts = 0
        st.session_state.quiz_show_result = False
        
        question_data = quiz.get_random_question()
        
        if not question_data:
            # Game completed - award completion XP
            stats["games_played"] += 1
            completion_xp, completion_breakdown = calculate_game_completion_xp()
            
            if completion_breakdown.get("game_won", False):
                stats["games_won"] += 1
            
            if completion_xp > 0:
                stats["session_xp"] += completion_xp
                gamification.gamification.add_xp("german_quiz", completion_xp, "Completed quiz game")
                
                accuracy = (stats["correct_answers"] / stats["total_questions"] * 100) if stats["total_questions"] > 0 else 0
                
                st.session_state.quiz_current_question = None
                st.success(f"🎉 Quiz completed! Accuracy: {accuracy:.1f}% | +{completion_xp} XP")
                return False
        
        st.session_state.quiz_current_question = question_data
        st.session_state.quiz_options = quiz.current_options
        return True
    
    def check_answer():
        """Check the selected answer."""
        if st.session_state.quiz_answered:
            return
        
        selected = st.session_state.quiz_selected_answer
        
        if not selected:
            st.warning("Please select an answer!")
            return
        
        st.session_state.quiz_attempts += 1
        is_correct, message = quiz.check_answer(selected)
        
        stats["total_questions"] += 1
        
        if is_correct:
            stats["correct_answers"] += 1
            
            if not st.session_state.quiz_answered:
                stats["current_streak"] += 1
                st.session_state.quiz_answered = True
                
                if stats["current_streak"] > stats["best_streak"]:
                    stats["best_streak"] = stats["current_streak"]
                
                is_first_try = (st.session_state.quiz_attempts == 1)
                if is_first_try:
                    stats["perfect_answers"] += 1
                
                total_xp, xp_breakdown = calculate_xp_for_answer(is_correct, is_first_try)
                stats["session_xp"] += total_xp
                
                gamification.gamification.add_xp("german_quiz", total_xp, "Correct quiz answer")
                gamification.gamification.add_correct_answer("german_quiz")
                
                if quiz.score > gamification.gamification.get_stats("german_quiz").get("best_score", 0):
                    gamification.gamification.update_best_score("german_quiz", quiz.score)
                
                # Build XP breakdown message
                xp_msg = f"✅ Correct! +10 points\n\n🏆 +{total_xp} XP\n"
                xp_msg += f"   • Base: +{xp_breakdown['base']} XP\n"
                if xp_breakdown["streak_bonus"] > 0:
                    xp_msg += f"   • Streak bonus: +{xp_breakdown['streak_bonus']} XP\n"
                if xp_breakdown["first_try_bonus"] > 0:
                    xp_msg += f"   • First try bonus: +{xp_breakdown['first_try_bonus']} XP\n"
                if xp_breakdown.get("complexity_bonus", 0) > 0:
                    xp_msg += f"   • Difficulty bonus: +{xp_breakdown['complexity_bonus']} XP\n"
                
                st.session_state.quiz_result_message = xp_msg
                st.session_state.quiz_result_color = "success"
            
        else:
            st.session_state.quiz_result_message = message
            st.session_state.quiz_result_color = "error"
            
            if st.session_state.quiz_attempts == 1 and not st.session_state.quiz_answered:
                stats["current_streak"] = 0
        
        st.session_state.quiz_show_result = True
        
        # Auto-load next question after delay
        if is_correct:
            import time
            time.sleep(2)
            load_new_question()
            st.rerun()
    
    # ===== UI RENDERING =====
    
    # Load first question if not loaded
    if st.session_state.quiz_current_question is None:
        if not load_new_question():
            st.info("🎉 All questions answered! Click 'New Game' to start again.")
    
    # Display current question
    if st.session_state.quiz_current_question:
        question_data = st.session_state.quiz_current_question
        
        # Question display
        st.markdown(f"### 📝 Question")
        st.markdown(f"<div style='background-color: #f8f9fa; padding: 20px; border-radius: 10px; font-size: 18px;'>"
                   f"{question_data['question']}</div>", unsafe_allow_html=True)
        
        st.markdown(f"**Question {len(quiz.answered_questions)} of {len(quiz.questions)}**")
        
        # Options
        st.markdown("### Choose your answer:")
        
        options = st.session_state.quiz_options
        if options:
            selected = st.radio(
                "Select the correct answer:",
                options,
                key="quiz_radio",
                disabled=st.session_state.quiz_answered
            )
            st.session_state.quiz_selected_answer = selected
        
        # Action buttons
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✅ Check Answer", disabled=st.session_state.quiz_answered):
                check_answer()
        
        with col2:
            if st.button("🔄 New Question"):
                load_new_question()
                st.rerun()
        
        with col3:
            if st.button("🆕 New Game"):
                # Reset everything
                stats["games_played"] += 1
                # Award completion XP if questions were answered
                if stats["total_questions"] > 0:
                    completion_xp, _ = calculate_game_completion_xp()
                    if completion_xp > 0:
                        stats["session_xp"] += completion_xp
                        gamification.gamification.add_xp("german_quiz", completion_xp, "Quiz game completed")
                
                quiz.reset_score()
                st.session_state.quiz_answered = False
                st.session_state.quiz_selected_answer = None
                st.session_state.quiz_attempts = 0
                st.session_state.quiz_show_result = False
                st.session_state.quiz_current_question = None
                st.session_state.quiz_result_message = ""
                
                # Reset stats (keep best streak)
                best_streak = stats["best_streak"]
                stats.update({
                    "correct_answers": 0,
                    "total_questions": 0,
                    "current_streak": 0,
                    "perfect_answers": 0,
                    "session_xp": 0
                })
                stats["best_streak"] = best_streak
                
                load_new_question()
                st.rerun()
        
        with col4:
            if st.button("📊 Summary"):
                show_session_summary()
    
    # Display result message
    if st.session_state.quiz_show_result and st.session_state.quiz_result_message:
        if st.session_state.quiz_result_color == "success":
            st.success(st.session_state.quiz_result_message)
        else:
            st.error(st.session_state.quiz_result_message)

def show_session_summary():
    """Show session summary as a popup/expandable."""
    stats = st.session_state.quiz_session_stats
    quiz = st.session_state.quiz_game
    
    if stats["total_questions"] == 0:
        st.info("No questions answered in this session yet.")
        return
    
    accuracy = (stats["correct_answers"] / stats["total_questions"] * 100) if stats["total_questions"] > 0 else 0
    perfect_rate = (stats["perfect_answers"] / stats["correct_answers"] * 100) if stats["correct_answers"] > 0 else 0
    win_rate = (stats["games_won"] / stats["games_played"] * 100) if stats["games_played"] > 0 else 0
    
    summary = f"""
    ### 📊 Session Summary
    
    - **Questions answered:** {stats['total_questions']}
    - **Correct answers:** {stats['correct_answers']} ({accuracy:.1f}%)
    - **First try correct:** {perfect_rate:.1f}%
    - **Best streak:** {stats['best_streak']} questions
    - **Quiz points:** {quiz.score}
    - **Total XP this session:** +{stats['session_xp']}
    - **Games played:** {stats['games_played']}
    - **Games won (>80%):** {stats['games_won']} ({win_rate:.1f}%)
    
    ### 🏆 Global Stats
    - **Global Level:** {gamification.gamification.get_stats().get('total_level', 1)}
    - **Quiz Level:** {gamification.gamification.get_stats('german_quiz').get('level', 1)}
    - **Quiz Best Score:** {gamification.gamification.get_stats('german_quiz').get('best_score', 0)}
    """
    
    st.info(summary)

def show_instructions():
    """Show game instructions."""
    instructions = """
    ### 📖 Game Instructions
    
    1. Read the question carefully
    2. Choose the correct answer from the 3 options
    3. Click 'Check Answer' to verify your choice
    4. Correct answers give you 10 points
    5. The correct answer will be highlighted after verification
    
    ### 🏆 XP System (Hangman-style)
    
    - **Correct answer:** +3 base XP
    - **Question streak:** +1 XP per 3 consecutive questions (max +5)
    - **First try correct:** +2 bonus XP
    - **Difficulty bonus:** +1 XP
    - **Game completion (>80% correct):** +10 base XP
    - **Accuracy bonus:** up to +5 XP
    - **Perfect answers:** up to +4 XP
    
    ### 💡 Tip
    
    Focus on your first choice for bonus XP!
    """
    st.info(instructions)

# Main function to call from the app
def start_quiz_game():
    """Wrapper function to render the quiz game."""
    render_quiz_game()

# If run directly
if __name__ == "__main__":
    st.set_page_config(page_title="Quiz Game", page_icon="🧠")
    render_quiz_game()
