# word_builder.py
"""
word_builder.py - Vietnamese Word Builder Game for Streamlit
With robust Wiktionary validation and gamification
"""

import streamlit as st
import json
import random
import os
from collections import Counter
import requests
import re
import time
import unicodedata
import gamification

class WordBuilderGame:
    def __init__(self, vocab_files, cache_file="data/vietnamese_wiktionary_cache.json"):
        """Initialize the game with vocabulary and persistent cache."""
        self.all_words = self.load_vocab_from_files(vocab_files)
        self.cache_file = cache_file
        self.cache = self.load_cache()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'WordBuilderGame/1.0 (Streamlit; contact@example.com)'
        })
        
        # Vietnamese vowel combinations
        self.vietnamese_vowels = [
            'a', 'á', 'à', 'ả', 'ã', 'ạ', 'ă', 'ắ', 'ằ', 'ẳ', 'ẵ', 'ặ',
            'â', 'ấ', 'ầ', 'ẩ', 'ẫ', 'ậ', 'e', 'é', 'è', 'ẻ', 'ẽ', 'ẹ',
            'ê', 'ế', 'ề', 'ể', 'ễ', 'ệ', 'i', 'í', 'ì', 'ỉ', 'ĩ', 'ị',
            'o', 'ó', 'ò', 'ỏ', 'õ', 'ọ', 'ô', 'ố', 'ồ', 'ổ', 'ỗ', 'ộ',
            'ơ', 'ớ', 'ờ', 'ở', 'ỡ', 'ợ', 'u', 'ú', 'ù', 'ủ', 'ũ', 'ụ',
            'ư', 'ứ', 'ừ', 'ử', 'ữ', 'ự', 'y', 'ý', 'ỳ', 'ỷ', 'ỹ', 'ỵ'
        ]
        
        self.vietnamese_consonants = [
            'b', 'c', 'd', 'đ', 'g', 'h', 'k', 'l', 'm', 'n', 'p', 'q', 'r', 's', 't', 'v', 'x'
        ]
    
    def normalize_vietnamese(self, text):
        """Normalize Vietnamese text to NFC form for consistent comparison."""
        return unicodedata.normalize('NFC', text.lower())
    
    def load_vocab_from_files(self, file_paths):
        """Load words from vocabulary JSON files."""
        all_vocab = []
        for path in file_paths:
            try:
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        for entry in data:
                            if 'vietnamese' in entry:
                                word_entry = {
                                    'vietnamese': entry['vietnamese'],
                                    'english': entry.get('english', ''),
                                    'meaning': entry.get('meaning', entry.get('english', ''))
                                }
                                all_vocab.append(word_entry)
                            elif 'german' in entry and 'english' in entry:
                                word_entry = {
                                    'vietnamese': entry['german'],
                                    'english': entry['english'],
                                    'meaning': entry['english']
                                }
                                all_vocab.append(word_entry)
            except Exception as e:
                pass
        return all_vocab
    
    def load_cache(self):
        """Load word cache from JSON file."""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_cache(self):
        """Save cache to JSON file."""
        try:
            os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            pass
    
    def get_base_word(self, min_length=5):
        """Pick a random Vietnamese word with specified minimum length."""
        long_words = []
        for entry in self.all_words:
            word = entry.get('vietnamese', '').strip()
            if len(word) >= min_length:
                long_words.append(entry)
        
        if not long_words:
            fallbacks = [
                {"vietnamese": "học tập", "english": "study", "meaning": "study"},
                {"vietnamese": "trường học", "english": "school", "meaning": "school"},
                {"vietnamese": "sinh viên", "english": "student", "meaning": "student"},
                {"vietnamese": "giáo viên", "english": "teacher", "meaning": "teacher"},
                {"vietnamese": "bài học", "english": "lesson", "meaning": "lesson"},
                {"vietnamese": "ngôn ngữ", "english": "language", "meaning": "language"},
                {"vietnamese": "từ điển", "english": "dictionary", "meaning": "dictionary"},
                {"vietnamese": "bảng chữ cái", "english": "alphabet", "meaning": "alphabet"}
            ]
            return random.choice(fallbacks)['vietnamese'].lower()
        
        chosen = random.choice(long_words)
        return chosen['vietnamese'].lower()
    
    def remove_diacritics(self, text):
        """Remove diacritics from Vietnamese text for letter counting."""
        normalized = unicodedata.normalize('NFD', text.lower())
        return ''.join(c for c in normalized if not unicodedata.combining(c))
    
    def count_letters_vietnamese(self, text):
        """Count Vietnamese letters properly, considering tone marks as part of the letter."""
        normalized = unicodedata.normalize('NFC', text.lower())
        chars = []
        i = 0
        while i < len(normalized):
            if i > 0 and unicodedata.combining(normalized[i]):
                chars[-1] = chars[-1] + normalized[i]
            else:
                chars.append(normalized[i])
            i += 1
        return Counter(chars)
    
    def is_valid_subset(self, base_word, player_word):
        """Check if player_word can be formed from letters in base_word."""
        base_norm = self.normalize_vietnamese(base_word)
        player_norm = self.normalize_vietnamese(player_word)
        base_counts = self.count_letters_vietnamese(base_norm)
        player_counts = self.count_letters_vietnamese(player_norm)
        
        for char, count in player_counts.items():
            if base_counts[char] < count:
                base_no_diac = self.remove_diacritics(base_norm)
                player_no_diac = self.remove_diacritics(player_norm)
                base_no_diac_counts = Counter(base_no_diac)
                player_no_diac_counts = Counter(player_no_diac)
                for c, cnt in player_no_diac_counts.items():
                    if base_no_diac_counts[c] < cnt:
                        return False
        return True
    
    def is_real_vietnamese_word(self, word):
        """Validate if word exists in Vietnamese Wiktionary."""
        clean_word = word.strip().lower()
        
        if not clean_word:
            return False, "Vui lòng nhập một từ."
        if len(clean_word) < 2:
            return False, "Từ phải có ít nhất 2 chữ cái."
        
        vietnamese_pattern = r'^[a-zA-Zàáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđ\s]+$'
        if not re.match(vietnamese_pattern, clean_word):
            return False, "Chỉ cho phép chữ cái tiếng Việt."
        
        if clean_word in self.cache:
            cached_result = self.cache[clean_word]
            if isinstance(cached_result, dict):
                return cached_result.get('is_valid', False), cached_result.get('error', None)
            return cached_result, None
        
        api_url = "https://vi.wiktionary.org/w/api.php"
        params = {
            'action': 'query',
            'titles': clean_word,
            'format': 'json',
            'redirects': 1,
            'formatversion': 2,
            'prop': 'pageprops|info',
            'inprop': 'url',
            'ppprop': 'disambiguation|wikibase_item',
        }
        
        try:
            response = self.session.get(api_url, params=params, timeout=10)
            
            if response.status_code != 200:
                return False, f"Lỗi Wiktionary {response.status_code}."
            
            data = response.json()
            
            if 'error' in data:
                return False, f"Lỗi API: {data['error'].get('info', 'Lỗi không xác định')}"
            
            result = self._parse_wiktionary_response(data, clean_word)
            
            cache_entry = {
                'is_valid': result[0],
                'error': result[1],
                'timestamp': time.time()
            }
            self.cache[clean_word] = cache_entry
            self.save_cache()
            
            return result
            
        except requests.exceptions.Timeout:
            return False, "Hết thời gian chờ. Vui lòng thử lại sau."
        except requests.exceptions.ConnectionError:
            return False, "Không có kết nối Internet. Vui lòng kiểm tra mạng."
        except Exception as e:
            return False, f"Lỗi: {str(e)[:100]}"
    
    def _parse_wiktionary_response(self, data, original_word):
        """Parse the Wiktionary API response."""
        query = data.get('query', {})
        pages = query.get('pages', [])
        
        if not pages:
            return False, None
        
        page = pages[0]
        
        if 'missing' in page:
            return False, None
        
        pageprops = page.get('pageprops', {})
        if pageprops.get('disambiguation'):
            return True, None
        
        if 'ns' in page and page['ns'] != 0:
            return False, None
        
        return True, None
    
    def calculate_score(self, word):
        """Calculate score for a word."""
        return len(word)

def render_word_builder():
    """Main function to render the Word Builder game in Streamlit."""
    
    st.title("🧩 Trò Chơi Xây Dựng Từ Vựng")
    st.markdown("Tạo từ tiếng Việt từ các chữ cái có sẵn!")
    
    # Initialize session state
    if 'word_builder' not in st.session_state:
        vocab_files = ["data/A1.json", "data/vietnamese.json"]
        st.session_state.word_builder = WordBuilderGame(vocab_files)
        st.session_state.word_builder_base = None
        st.session_state.word_builder_found = []
        st.session_state.word_builder_score = 0
        st.session_state.word_builder_stats = {
            "words_found": 0,
            "total_letters": 0,
            "current_streak": 0,
            "best_streak": 0,
            "session_xp": 0
        }
        st.session_state.word_builder_result = None
        st.session_state.word_builder_checked = False
    
    game = st.session_state.word_builder
    
    # Start new game if no base word
    if st.session_state.word_builder_base is None:
        base_word = game.get_base_word()
        st.session_state.word_builder_base = base_word
        st.session_state.word_builder_found = []
        st.session_state.word_builder_score = 0
        st.session_state.word_builder_stats = {
            "words_found": 0,
            "total_letters": 0,
            "current_streak": 0,
            "best_streak": 0,
            "session_xp": 0
        }
    
    base_word = st.session_state.word_builder_base
    found_words = st.session_state.word_builder_found
    score = st.session_state.word_builder_score
    stats = st.session_state.word_builder_stats
    
    # Gamification stats
    global_stats = gamification.gamification.get_stats()
    word_builder_stats = gamification.gamification.get_stats("word_builder")
    
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🌍 Global Level", global_stats.get('total_level', 1))
    with col2:
        st.metric("⭐ Global XP", global_stats.get('total_xp', 0))
    with col3:
        st.metric("🏆 Word Builder Level", word_builder_stats.get('level', 1))
    with col4:
        st.metric("⚡ Builder XP", word_builder_stats.get('xp', 0))
    
    st.markdown("---")
    
    # Session stats
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("📝 Words Found", stats['words_found'])
    with col2:
        st.metric("📊 Total Score", score)
    with col3:
        avg_length = stats["total_letters"] / stats["words_found"] if stats["words_found"] > 0 else 0
        st.metric("📏 Avg Length", f"{avg_length:.1f}")
    with col4:
        st.metric("🔥 Streak", stats['current_streak'])
    with col5:
        st.metric("⭐ Session XP", f"+{stats['session_xp']}")
    
    st.markdown("---")
    
    # Base word display
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 20px; border-radius: 10px; text-align: center; color: white;">
        <h3 style="color: white;">Chữ cái có sẵn:</h3>
        <h1 style="color: white; font-size: 36px;">{base_word.upper()}</h1>
    </div>
    """, unsafe_allow_html=True)
    
    # Input area
    st.markdown("### Từ của bạn:")
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        player_word = st.text_input(
            "Nhập từ tiếng Việt:",
            placeholder="e.g., học",
            key="word_builder_input",
            label_visibility="collapsed"
        )
    
    with col2:
        if st.button("✅ Kiểm tra", use_container_width=True):
            if player_word:
                check_word_builder(game, player_word)
            else:
                st.warning("Vui lòng nhập một từ.")
    
    with col3:
        if st.button("🔄 Mới", use_container_width=True):
            st.session_state.word_builder_base = None
            st.rerun()
    
    # Result display
    if st.session_state.word_builder_result:
        result = st.session_state.word_builder_result
        if result["success"]:
            st.success(result["message"])
            if result.get("xp", 0) > 0:
                st.info(f"🏆 +{result['xp']} XP")
                # Show XP breakdown
                if result.get("breakdown"):
                    breakdown = result["breakdown"]
                    bonuses = []
                    if breakdown.get("length_bonus", 0) > 0:
                        bonuses.append(f"Dài: +{breakdown['length_bonus']}")
                    if breakdown.get("streak_bonus", 0) > 0:
                        bonuses.append(f"Chuỗi: +{breakdown['streak_bonus']}")
                    if breakdown.get("score_bonus", 0) > 0:
                        bonuses.append(f"Điểm: +{breakdown['score_bonus']}")
                    if bonuses:
                        st.caption(f"Chi tiết: {', '.join(bonuses)}")
        else:
            st.error(result["message"])
    
    # Found words
    st.markdown("---")
    st.markdown("### 📝 Các từ đã tìm được")
    
    if found_words:
        # Display found words in a grid
        cols = st.columns(4)
        for idx, word in enumerate(found_words):
            with cols[idx % 4]:
                st.markdown(f"• {word}")
    else:
        st.info("Chưa có từ nào được tìm thấy...")
    
    # Action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📊 Tổng kết", use_container_width=True):
            show_builder_summary()
    
    with col2:
        if st.button("📖 Hướng dẫn", use_container_width=True):
            show_builder_instructions()
    
    with col3:
        if st.button("🔗 Kiểm tra kết nối", use_container_width=True):
            test_builder_connection(game)
    
    with col4:
        if st.button("❌ Đóng", use_container_width=True):
            st.session_state.current_page = "games"
            st.rerun()

def check_word_builder(game, player_word):
    """Check if the player's word is valid."""
    base_word = st.session_state.word_builder_base
    found_words = st.session_state.word_builder_found
    
    player_word = player_word.strip().lower()
    
    # Basic validation
    if not player_word:
        st.session_state.word_builder_result = {
            "success": False,
            "message": "Vui lòng nhập một từ."
        }
        return
    
    if len(player_word) < 2:
        st.session_state.word_builder_result = {
            "success": False,
            "message": "Từ phải có ít nhất 2 chữ cái."
        }
        st.session_state.word_builder_stats["current_streak"] = 0
        st.rerun()
        return
    
    if player_word in found_words:
        st.session_state.word_builder_result = {
            "success": False,
            "message": f"❌ '{player_word}' đã được tìm thấy."
        }
        st.session_state.word_builder_stats["current_streak"] = 0
        st.rerun()
        return
    
    # Check if word can be formed from base word
    if not game.is_valid_subset(base_word, player_word):
        st.session_state.word_builder_result = {
            "success": False,
            "message": f"❌ Không thể tạo từ '{base_word.upper()}'"
        }
        st.session_state.word_builder_stats["current_streak"] = 0
        st.rerun()
        return
    
    # Check if it's a real Vietnamese word
    with st.spinner("⏳ Đang kiểm tra với Wiktionary..."):
        is_valid, error_msg = game.is_real_vietnamese_word(player_word)
    
    if error_msg:
        st.session_state.word_builder_result = {
            "success": False,
            "message": f"⚠️ {error_msg}"
        }
        st.session_state.word_builder_stats["current_streak"] = 0
        st.rerun()
        return
    elif not is_valid:
        st.session_state.word_builder_result = {
            "success": False,
            "message": f"❌ '{player_word}' không phải từ tiếng Việt hợp lệ."
        }
        st.session_state.word_builder_stats["current_streak"] = 0
        st.rerun()
        return
    
    # Word is valid!
    word_score = game.calculate_score(player_word)
    score = st.session_state.word_builder_score + word_score
    stats = st.session_state.word_builder_stats
    
    stats["words_found"] += 1
    stats["total_letters"] += len(player_word)
    stats["current_streak"] += 1
    
    if stats["current_streak"] > stats["best_streak"]:
        stats["best_streak"] = stats["current_streak"]
    
    # Calculate XP
    base_xp = 1
    length_bonus = min(len(player_word) // 3, 5)
    streak_bonus = min(stats["current_streak"] // 5, 4)
    score_bonus = 1 if word_score >= 6 else 0
    total_xp = base_xp + length_bonus + streak_bonus + score_bonus
    
    stats["session_xp"] += total_xp
    
    # Add XP to global system
    gamification.gamification.add_xp("word_builder", total_xp, f"Found word: {player_word}")
    gamification.gamification.add_correct_answer("word_builder")
    
    if score > gamification.gamification.get_stats("word_builder").get("best_score", 0):
        gamification.gamification.update_best_score("word_builder", score)
    
    # Update session state
    st.session_state.word_builder_score = score
    st.session_state.word_builder_found.append(player_word)
    st.session_state.word_builder_stats = stats
    
    # Build result message
    result_message = f"✅ Đúng! '{player_word}' (+{word_score} điểm)\n🏆 +{total_xp} XP"
    
    st.session_state.word_builder_result = {
        "success": True,
        "message": result_message,
        "xp": total_xp,
        "breakdown": {
            "length_bonus": length_bonus,
            "streak_bonus": streak_bonus,
            "score_bonus": score_bonus
        }
    }
    
    st.rerun()

def show_builder_summary():
    """Show session summary."""
    stats = st.session_state.word_builder_stats
    score = st.session_state.word_builder_score
    
    if stats["words_found"] == 0:
        st.info("Chưa có từ nào được tìm thấy trong phiên này.")
        return
    
    avg_word_length = stats["total_letters"] / stats["words_found"] if stats["words_found"] > 0 else 0
    global_stats = gamification.gamification.get_stats()
    
    summary = f"""
    ### 📊 Tổng kết phiên chơi
    
    - **Số từ tìm được:** {stats['words_found']}
    - **Tổng điểm:** {score}
    - **Độ dài trung bình:** {avg_word_length:.1f} chữ cái
    - **Chuỗi từ dài nhất:** {stats['best_streak']} từ
    - **Tổng XP:** +{stats['session_xp']}
    
    ### 🏆 Cấp độ
    - **Global Level:** {global_stats.get('total_level', 1)}
    - **Word Builder Level:** {gamification.gamification.get_stats('word_builder').get('level', 1)}
    """
    
    st.info(summary)

def show_builder_instructions():
    """Show game instructions."""
    instructions = """
    ### 📖 Hướng dẫn trò chơi
    
    1. Tạo các từ tiếng Việt từ các chữ cái có sẵn
    2. Mỗi chữ cái chỉ được dùng số lần như trong từ gốc
    3. Từ phải có ít nhất 2 chữ cái
    4. Mỗi từ được điểm bằng số chữ cái
    
    ### 🏆 HỆ THỐNG XP
    
    - **Mỗi từ:** +1 XP cơ bản
    - **Từ dài:** +1 XP cho mỗi 3 chữ cái (max +5)
    - **Chuỗi từ:** +1 XP cho mỗi 5 từ liên tiếp (max +4)
    - **6+ chữ cái:** +1 XP thưởng
    
    ### 💡 Ví dụ
    
    Từ 'NGÔN NGỮ' có thể tạo:
    - 'NGÔN' (5 chữ cái)
    - 'NGỮ' (3 chữ cái)
    - 'ÔN' (2 chữ cái)
    
    Trò chơi kiểm tra từ với **Wiktionary tiếng Việt**.
    """
    st.info(instructions)

def test_builder_connection(game):
    """Test Wiktionary connection."""
    with st.spinner("⏳ Đang kiểm tra kết nối..."):
        is_valid, error_msg = game.is_real_vietnamese_word("tiếng")
        
        if error_msg and "mạng" in error_msg:
            st.error("❌ Không thể kết nối tới Wiktionary.")
        elif error_msg:
            st.warning(f"⚠️ {error_msg}")
        else:
            st.success("✅ Kết nối tới Wiktionary thành công.")

# Main function to call from the app
def start_word_builder():
    """Wrapper function to render the word builder."""
    render_word_builder()

# If run directly
if __name__ == "__main__":
    st.set_page_config(page_title="Word Builder", page_icon="🧩")
    render_word_builder()
