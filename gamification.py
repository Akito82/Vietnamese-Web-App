# gamification.py
"""
gamification.py - Centralized gamification system for all games
Works with both Tkinter and Streamlit applications.
"""

import json
import os
from datetime import datetime

class GamificationManager:
    """Manages user progress, levels, and XP across all games."""
    
    def __init__(self, data_file="data/gamification.json"):
        self.data_file = data_file
        self.progress = self.load_progress()
    
    def load_progress(self):
        """Load gamification progress from JSON file."""
        try:
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"✅ Loaded gamification data from {self.data_file}")
                
                    # Ensure all games have required fields
                    for game_name, game_data in data["games"].items():
                        # Ensure required fields exist
                        if "games_played" not in game_data:
                            game_data["games_played"] = 0
                        if "best_score" not in game_data:
                            game_data["best_score"] = 0
                        if "xp" not in game_data:
                            game_data["xp"] = 0
                        if "level" not in game_data:
                            game_data["level"] = 1
                        if "correct_answers" not in game_data:
                            game_data["correct_answers"] = 0
                
                    return data
            else:
                # Default structure for new users
                default_progress = {
                    "global": {
                        "total_xp": 0,
                        "total_level": 1,
                        "total_games_played": 0,
                        "total_correct_answers": 0,
                        "first_login": datetime.now().isoformat(),
                        "last_login": datetime.now().isoformat()
                    },
                    "games": {
                        "word_builder": {
                            "xp": 0,
                            "level": 1,
                            "games_played": 0,
                            "best_score": 0,
                            "correct_answers": 0
                        },
                        "word_order": {
                            "xp": 0,
                            "level": 1,
                            "games_played": 0,
                            "best_score": 0,
                            "correct_answers": 0
                        },
                        "hangman": {
                            "xp": 0,
                            "level": 1,
                            "games_played": 0,
                            "best_score": 0,
                            "correct_answers": 0
                        },
                        "german_quiz": {
                            "xp": 0,
                            "level": 1,
                            "games_played": 0,
                            "best_score": 0,
                            "correct_answers": 0
                        },
                        "my_words": {
                            "xp": 0,
                            "level": 1,
                            "games_played": 0,
                            "best_score": 0,
                            "correct_answers": 0
                        }
                    },
                    "achievements": {
                        "first_game": False,
                        "level_5": False,
                        "level_10": False,
                        "perfect_game": False,
                        "streak_5": False,
                        "streak_10": False
                    }
                }
                self.save_progress(default_progress)
                return default_progress
            
        except Exception as e:
            print(f"❌ Error loading gamification data: {e}")
            # Return fresh defaults on error
            return self.load_progress()  # This will create fresh defaults
    
    def save_progress(self, data=None):
        """Save gamification progress to JSON file."""
        try:
            if data is None:
                data = self.progress
            
            # Update last login
            data["global"]["last_login"] = datetime.now().isoformat()
            
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            self.progress = data
            return True
        except Exception as e:
            print(f"❌ Error saving gamification data: {e}")
            return False
    
    def calculate_level_from_xp(self, xp):
        """Calculate level based on XP using a progressive formula."""
        # Level 1: 0 XP, Level 2: 100 XP, Level 3: 300 XP, etc.
        level = 1
        xp_needed = 0
    
        while True:
            # Check if we have enough XP for next level
            next_level_needed = xp_needed + (level + 1) * 100
            if xp < next_level_needed:
                break
            level += 1
            xp_needed = next_level_needed
    
        return level, xp_needed + (level + 1) * 100
    
    def add_xp(self, game_name, xp_amount, reason=""):
        """Add XP to a specific game and update global totals."""
        if game_name not in self.progress["games"]:
            # Create entry for new game
            self.progress["games"][game_name] = {
                "xp": 0,
                "level": 1,
                "games_played": 0,
                "best_score": 0,
                "correct_answers": 0
            }
    
        # Make sure the game has games_played field (for backward compatibility)
        if "games_played" not in self.progress["games"][game_name]:
            self.progress["games"][game_name]["games_played"] = 0
    
        # Add XP to game
        self.progress["games"][game_name]["xp"] += xp_amount
    
        # Update game level
        current_xp = self.progress["games"][game_name]["xp"]
        game_level, _ = self.calculate_level_from_xp(current_xp)
        self.progress["games"][game_name]["level"] = game_level
    
        # Add to global XP
        self.progress["global"]["total_xp"] += xp_amount
    
        # Update global level
        total_xp = self.progress["global"]["total_xp"]
        global_level, _ = self.calculate_level_from_xp(total_xp)
        self.progress["global"]["total_level"] = global_level
    
        # Update counters
        self.progress["global"]["total_games_played"] += 1
        self.progress["games"][game_name]["games_played"] += 1
    
        # Check for achievements
        self.check_achievements()
    
        # Save changes
        self.save_progress()
    
        return {
            "game_xp": self.progress["games"][game_name]["xp"],
            "game_level": game_level,
            "total_xp": self.progress["global"]["total_xp"],
            "total_level": global_level
        }
    
    def update_best_score(self, game_name, score):
        """Update the best score for a game."""
        if game_name in self.progress["games"]:
            current_best = self.progress["games"][game_name].get("best_score", 0)
            if score > current_best:
                self.progress["games"][game_name]["best_score"] = score
                self.save_progress()
                return True
        return False
    
    def add_correct_answer(self, game_name):
        """Record a correct answer."""
        self.progress["global"]["total_correct_answers"] += 1
        if game_name in self.progress["games"]:
            self.progress["games"][game_name]["correct_answers"] = \
                self.progress["games"][game_name].get("correct_answers", 0) + 1
        self.save_progress()
    
    def check_achievements(self):
        """Check and unlock achievements."""
        achievements_unlocked = []
        
        # Level achievements
        if self.progress["global"]["total_level"] >= 5 and not self.progress["achievements"]["level_5"]:
            self.progress["achievements"]["level_5"] = True
            achievements_unlocked.append("Level 5 erreicht! 🎉")
        
        if self.progress["global"]["total_level"] >= 10 and not self.progress["achievements"]["level_10"]:
            self.progress["achievements"]["level_10"] = True
            achievements_unlocked.append("Level 10 erreicht! 🚀")
        
        # First game achievement
        if self.progress["global"]["total_games_played"] >= 1 and not self.progress["achievements"]["first_game"]:
            self.progress["achievements"]["first_game"] = True
            achievements_unlocked.append("Erstes Spiel gespielt! 🎮")
        
        # Save if any achievements were unlocked
        if achievements_unlocked:
            self.save_progress()
        
        return achievements_unlocked
    
    def get_stats(self, game_name=None):
        """Get statistics for a specific game or global stats."""
        if game_name and game_name in self.progress["games"]:
            return self.progress["games"][game_name]
        else:
            return self.progress["global"]
    
    def get_all_stats(self):
        """Get all gamification data."""
        return self.progress
    
    def reset_progress(self):
        """Reset all progress (for testing or new game)."""
        default_progress = self.load_progress()  # This creates fresh defaults
        self.progress = default_progress
        self.save_progress(default_progress)
        return True

# Global instance for easy import
gamification = GamificationManager()
