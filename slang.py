# slang.py
"""
slang.py - Vietnamese Slang Manager for Streamlit
Fast slang display with gamification
"""

import streamlit as st
import json
import os
import random
import gamification

class FastSlangManager:
    """Fast slang manager using JSON."""
    
    def __init__(self, json_path="data/slang.json"):
        """Initialize with path to JSON file."""
        self.json_path = json_path
        self.slang_data = []
        self.load_data()
    
    def load_data(self):
        """Load slang data from JSON file."""
        try:
            if not os.path.exists(self.json_path):
                st.error(f"❌ File not found: {self.json_path}")
                return False
            
            with open(self.json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Extract slang words from the structure
            if 'slang_words' in data:
                self.slang_data = data['slang_words']
            else:
                self.slang_data = data
            
            return True
            
        except json.JSONDecodeError as e:
            st.error(f"❌ Error reading JSON file: {e}")
            return False
        except Exception as e:
            st.error(f"❌ Error loading slang data: {e}")
            return False
    
    def get_random_slang(self):
        """Get a random slang entry."""
        if not self.slang_data:
            return None
        return random.choice(self.slang_data)
    
    def get_total_count(self):
        """Get total number of slang entries."""
        return len(self.slang_data)
    
    def search_slang(self, search_term):
        """Search for slang containing the search term."""
        if not self.slang_data:
            return []
        
        search_term = search_term.lower()
        results = []
        
        for entry in self.slang_data:
            vietnamese = entry.get('vietnamese', '').lower()
            english = entry.get('english', '').lower()
            
            if search_term in vietnamese or search_term in english:
                results.append(entry)
        
        return results

# Global instance
@st.cache_resource
def get_slang_manager():
    """Get cached slang manager instance."""
    return FastSlangManager("data/slang.json")

def render_slang():
    """Main function to render Slang in Streamlit."""
    
    st.title("🎭 Vietnamese Slang")
    st.markdown("Learn Vietnamese slang expressions!")
    
    # Get slang manager
    manager = get_slang_manager()
    
    if not manager.slang_data:
        st.error("❌ No slang data loaded. Please check your data/slang.json file.")
        return
    
    # Display total count
    total = manager.get_total_count()
    st.caption(f"📊 {total} slang expressions available")
    
    # Gamification stats
    global_stats = gamification.gamification.get_stats()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🌍 Global Level", global_stats.get('total_level', 1))
    with col2:
        st.metric("⭐ Global XP", global_stats.get('total_xp', 0))
    with col3:
        st.metric("📚 Slang Available", total)
    
    st.markdown("---")
    
    # Initialize session state
    if 'slang_current' not in st.session_state:
        st.session_state.slang_current = None
    if 'slang_count' not in st.session_state:
        st.session_state.slang_count = 0
    
    # Tabs
    tab1, tab2 = st.tabs(["🎲 Random Slang", "🔍 Search Slang"])
    
    with tab1:
        render_random_slang(manager)
    
    with tab2:
        render_search_slang(manager)

def render_random_slang(manager):
    """Render random slang display."""
    
    # Buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🎲 Show Random Slang", use_container_width=True):
            slang = manager.get_random_slang()
            if slang:
                st.session_state.slang_current = slang
                st.session_state.slang_count += 1
                
                # Add XP for viewing slang (limit to avoid spam)
                if st.session_state.slang_count % 5 == 0:
                    gamification.gamification.add_xp("slang", 1, "Viewed 5 slang expressions")
                st.rerun()
    
    with col2:
        if st.button("🔄 Next Slang", use_container_width=True):
            slang = manager.get_random_slang()
            if slang:
                st.session_state.slang_current = slang
                st.session_state.slang_count += 1
                st.rerun()
    
    # Display current slang
    if st.session_state.slang_current:
        display_slang_card(st.session_state.slang_current)
    else:
        st.info("👆 Click 'Show Random Slang' to see a slang expression!")
    
    # XP Progress
    if st.session_state.slang_count > 0:
        progress = min(st.session_state.slang_count % 5, 5) / 5
        st.progress(progress, text=f"📊 {5 - (st.session_state.slang_count % 5)} more to earn +1 XP")

def render_search_slang(manager):
    """Render search slang functionality."""
    
    search_term = st.text_input("🔍 Search slang:", placeholder="Enter Vietnamese or English term...")
    
    if search_term:
        results = manager.search_slang(search_term)
        
        if results:
            st.write(f"Found **{len(results)}** results:")
            
            for slang in results:
                with st.expander(f"🇻🇳 {slang.get('vietnamese', 'Unknown')}"):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**English:** {slang.get('english', '')}")
                        if slang.get('example'):
                            st.write(f"**Example:** {slang.get('example', '')}")
                        if slang.get('context'):
                            st.caption(f"Context: {slang.get('context', '')}")
                    with col2:
                        # Add to my words? Could be integrated
                        pass
        else:
            st.info(f"No slang found for '{search_term}'")
    else:
        st.info("Enter a search term to find specific slang expressions")

def display_slang_card(slang):
    """Display a slang expression as a card."""
    
    vietnamese = slang.get('vietnamese', 'Unknown')
    english = slang.get('english', '')
    example = slang.get('example', '')
    context = slang.get('context', '')
    
    # Create a nice card layout
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                padding: 2px; border-radius: 15px; margin: 10px 0;">
        <div style="background: white; padding: 20px; border-radius: 13px;">
            <h2 style="color: #2c3e50; margin-top: 0;">🇻🇳 {vietnamese}</h2>
            <p style="color: #e74c3c; font-size: 18px;"><strong>🇬🇧 {english}</strong></p>
    """, unsafe_allow_html=True)
    
    if example:
        st.markdown(f"""
            <p style="color: #7f8c8d; font-style: italic; margin: 10px 0;">
                💬 {example}
            </p>
        """, unsafe_allow_html=True)
    
    if context:
        st.markdown(f"""
            <p style="color: #95a5a6; font-size: 14px; margin: 5px 0;">
                📝 {context}
            </p>
        """, unsafe_allow_html=True)
    
    st.markdown("""
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Actions
    col1, col2 = st.columns(2)
    with col1:
        # Add to My Words button (if My Words is available)
        if st.button("📖 Add to My Words", key=f"add_{vietnamese}"):
            try:
                from my_words import MyWordsManager
                manager = MyWordsManager()
                success, message = manager.add_word(vietnamese, english, example)
                if success:
                    st.success(f"✅ Added '{vietnamese}' to My Words! +5 XP")
                    st.balloons()
                else:
                    st.warning(message)
            except ImportError:
                st.error("My Words module not available")
            except Exception as e:
                st.error(f"Error adding word: {e}")
    
    with col2:
        # Speak button (if TTS available)
        if st.button("🔊 Listen", key=f"listen_{vietnamese}"):
            try:
                from streamlit_app import speak_word
                # Create a simple word data dict for TTS
                word_data = {
                    'german': vietnamese,
                    'english': english,
                    'example': example
                }
                # This would need TTS integration from main app
                st.info("🔊 Playing audio... (TTS integration coming soon)")
            except:
                st.warning("TTS not available")

# Convenience function
def show_random_slang():
    """Convenience function to show random slang."""
    render_slang()

# If run directly
if __name__ == "__main__":
    st.set_page_config(page_title="Vietnamese Slang", page_icon="🎭")
    render_slang()
