"""
Decentralized Beauty Contest - Streamlit App
NEOMA MSc Fintech & DeFi

A blockchain-inspired game where students commit to a number (0-100)
and try to guess 2/3 of the class average.
"""

import streamlit as st
import hashlib
import requests
import pandas as pd
from datetime import datetime, timezone
from statistics import mean
import io
import csv

# Configuration
st.set_page_config(
    page_title="Beauty Contest Game",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Constants
K_FACTOR = 2/3
ALLOWED_MIN, ALLOWED_MAX = 0, 100
COMMIT_DEADLINE_UTC = datetime(2025, 11, 30, 22, 59, 59, tzinfo=timezone.utc)
REVEAL_OPEN_UTC = datetime(2025, 10, 21, 22, 0, 0, tzinfo=timezone.utc)

# Default API URL
DEFAULT_API = "https://script.google.com/macros/s/AKfycbyNZNOE1DYNbd4GbGTISJsGrnJ4PYCuip0yjSw3Lr8KkD6-kadKI9mfpKNfiAHEWb0Osw/exec"

# Helper Functions
def sha256(s: str) -> str:
    """Generate SHA256 hash of a string"""
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def now_utc():
    """Get current UTC time"""
    return datetime.now(timezone.utc)

def is_commit_open():
    """Check if commit window is still open"""
    return now_utc() <= COMMIT_DEADLINE_UTC

def is_reveal_open():
    """Check if reveal window is open"""
    return now_utc() >= REVEAL_OPEN_UTC

def parse_ts(ts: str):
    """Parse ISO timestamp"""
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None

def get_csv_data(url: str):
    """Fetch CSV data from API"""
    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        return list(csv.DictReader(io.StringIO(r.text)))
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        return []

# Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .info-box {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin-bottom: 1rem;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin-bottom: 1rem;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Main App
def main():
    # Header
    st.markdown('<div class="main-header">🎯 Decentralized Beauty Contest</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Guess 2/3 of the class average to win!</div>', unsafe_allow_html=True)
    
    # Sidebar - Navigation & API Configuration
    with st.sidebar:
        st.image("https://img.icons8.com/fluency/96/000000/trophy.png", width=80)
        st.title("Navigation")
        
        page = st.radio(
            "Choose Phase:",
            ["📖 Rules", "🔒 Commit", "🔓 Reveal", "🏆 Results"],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        st.subheader("⚙️ API Configuration")
        api_url = st.text_input(
            "API URL",
            value=DEFAULT_API,
            help="Google Apps Script API endpoint"
        )
        
        st.divider()
        
        # Status indicators
        st.subheader("⏰ Game Status")
        commit_status = "🟢 Open" if is_commit_open() else "🔴 Closed"
        reveal_status = "🟢 Open" if is_reveal_open() else "🔴 Not Yet"
        
        st.metric("Commit Phase", commit_status)
        st.metric("Reveal Phase", reveal_status)
        
        st.caption(f"Commit deadline: Nov 30, 2025 23:59:59 CET")
        st.caption(f"Reveal opens: Oct 22, 2025 00:00:00 CET")
    
    # Page Routing
    if page == "📖 Rules":
        show_rules()
    elif page == "🔒 Commit":
        show_commit_page(api_url)
    elif page == "🔓 Reveal":
        show_reveal_page(api_url)
    elif page == "🏆 Results":
        show_results_page(api_url)

def show_rules():
    """Display game rules and instructions"""
    st.header("📖 Game Rules")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### How to Play
        
        The **Beauty Contest** is a classic game theory experiment:
        
        1. **Choose a number** between 0 and 100
        2. The **target** is 2/3 (66.67%) of the class average
        3. The student(s) **closest to the target** wins!
        
        ---
        
        ### Game Phases
        
        #### 🔒 Phase 1: Commit (Before Deadline)
        - Choose your number and a secret nonce
        - Submit a cryptographic hash (commitment)
        - Your choice is hidden from others
        - **Deadline:** November 30, 2025 23:59:59 CET
        
        #### 🔓 Phase 2: Reveal (In Class)
        - Reveal your number and nonce
        - The system verifies your commitment
        - No changes allowed after committing!
        - **Opens:** October 22, 2025 00:00:00 CET
        
        #### 🏆 Phase 3: Results
        - View class statistics
        - See the leaderboard
        - Check who won!
        
        ---
        
        ### Strategy Tips
        
        🤔 **What would a rational player do?**
        
        - If everyone picks randomly (average = 50), target = 33.33
        - But if everyone thinks this way and picks 33, target = 22.22
        - But if everyone thinks *that* way and picks 22, target = 14.67
        - ...and so on!
        
        The **Nash equilibrium** is actually **0** (everyone picks 0).
        
        But in reality, not everyone reasons this deeply. The winner is often
        someone who correctly guesses the "level of reasoning" of the class.
        """)
    
    with col2:
        st.info("""
        ### 📊 Key Formula
        
        **Target = 2/3 × Average**
        
        where Average is calculated
        from all valid submissions.
        """)
        
        st.success("""
        ### 🎯 Example
        
        If 10 students submit:
        - Numbers: 50, 40, 30, 25, 20, 15, 10, 5, 0, 0
        - Average = 19.5
        - Target = 2/3 × 19.5 = **13.0**
        - Winner: Student with **15**
          (closest to 13.0)
        """)
        
        st.warning("""
        ### ⚠️ Important
        
        - Keep your nonce **secret**
        - Write down your preimage
        - You need it to reveal!
        - No changes after commit
        """)

def show_commit_page(api_url):
    """Display commit phase interface"""
    st.header("🔒 Commit Phase")
    
    # Check if commit is open
    if not is_commit_open():
        st.error("❌ Commit window is CLOSED!")
        st.info(f"Commit deadline was: November 30, 2025 23:59:59 CET")
        return
    
    st.success("✅ Commit window is OPEN!")
    
    # Time remaining
    time_left = COMMIT_DEADLINE_UTC - now_utc()
    days_left = time_left.days
    hours_left = time_left.seconds // 3600
    st.info(f"⏰ Time remaining: {days_left} days, {hours_left} hours")
    
    st.markdown("""
    ---
    ### Instructions
    
    1. Enter your University ID
    2. Choose a number between 0 and 100
    3. Create a secret nonce (password)
    4. Click "Generate Commitment"
    5. **Save your preimage** - you'll need it to reveal!
    """)
    
    # Input form
    with st.form("commit_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            uni_id = st.text_input(
                "University ID",
                placeholder="e.g., student123",
                help="Your unique identifier"
            )
            
            number = st.number_input(
                "Your Number",
                min_value=ALLOWED_MIN,
                max_value=ALLOWED_MAX,
                value=50,
                step=1,
                help="Choose between 0 and 100"
            )
        
        with col2:
            nonce = st.text_input(
                "Secret Nonce",
                type="password",
                placeholder="Create a secret password",
                help="Keep this safe - you'll need it to reveal!"
            )
            
            st.info("💡 Tip: Use a memorable but unique phrase")
        
        submitted = st.form_submit_button("🔒 Generate Commitment", use_container_width=True)
    
    if submitted:
        # Validation
        if not uni_id or not uni_id.strip():
            st.error("❌ University ID is required!")
            return
        
        if not nonce or not nonce.strip():
            st.error("❌ Nonce is required!")
            return
        
        if not (ALLOWED_MIN <= number <= ALLOWED_MAX):
            st.error(f"❌ Number must be between {ALLOWED_MIN} and {ALLOWED_MAX}!")
            return
        
        # Generate commitment
        preimage = f"{uni_id.strip()}|{number}|{nonce.strip()}"
        commit_hash = sha256(preimage)
        
        # Display commitment
        st.success("✅ Commitment generated successfully!")
        
        st.markdown("### 📋 Your Commitment")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.code(commit_hash, language=None)
            st.caption("Commitment Hash")
        
        with col2:
            st.code(preimage, language=None)
            st.caption("⚠️ SAVE THIS! You need it to reveal!")
        
        # Submit to API
        st.markdown("---")
        
        if st.button("📤 Submit to Blockchain", use_container_width=True):
            with st.spinner("Submitting..."):
                try:
                    payload = {
                        "kind": "commit",
                        "uni_id": uni_id.strip(),
                        "commit": commit_hash
                    }
                    
                    response = requests.post(api_url, json=payload, timeout=15)
                    
                    if response.status_code == 200:
                        st.success(f"✅ Success! Server response: {response.text}")
                        st.balloons()
                    else:
                        st.error(f"❌ Error: {response.status_code} - {response.text}")
                
                except Exception as e:
                    st.error(f"❌ Network error: {str(e)}")

def show_reveal_page(api_url):
    """Display reveal phase interface"""
    st.header("🔓 Reveal Phase")
    
    # Check if reveal is open
    if not is_reveal_open():
        st.warning("⏳ Reveal window is NOT open yet!")
        st.info("Reveal opens: October 22, 2025 00:00:00 CET")
        return
    
    st.success("✅ Reveal window is OPEN!")
    
    st.markdown("""
    ---
    ### Instructions
    
    1. Enter the **same** information you committed
    2. Your University ID
    3. Your number (0-100)
    4. Your secret nonce
    5. Click "Reveal" to verify and submit
    
    ⚠️ **Important:** All values must match exactly what you committed!
    """)
    
    # Input form
    with st.form("reveal_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            uni_id = st.text_input(
                "University ID",
                placeholder="e.g., student123",
                help="Must match your commit"
            )
            
            number = st.number_input(
                "Your Number",
                min_value=ALLOWED_MIN,
                max_value=ALLOWED_MAX,
                value=50,
                step=1,
                help="Must match your commit"
            )
        
        with col2:
            nonce = st.text_input(
                "Secret Nonce",
                type="password",
                placeholder="Your secret password",
                help="Must match your commit"
            )
            
            st.warning("⚠️ Values must match exactly!")
        
        submitted = st.form_submit_button("🔓 Reveal & Submit", use_container_width=True)
    
    if submitted:
        # Validation
        if not uni_id or not uni_id.strip():
            st.error("❌ University ID is required!")
            return
        
        if not nonce or not nonce.strip():
            st.error("❌ Nonce is required!")
            return
        
        if not (ALLOWED_MIN <= number <= ALLOWED_MAX):
            st.error(f"❌ Number must be between {ALLOWED_MIN} and {ALLOWED_MAX}!")
            return
        
        # Show what will be revealed
        preimage = f"{uni_id.strip()}|{number}|{nonce.strip()}"
        commit_hash = sha256(preimage)
        
        st.info(f"🔍 Your commitment hash: `{commit_hash}`")
        
        # Submit to API
        with st.spinner("Submitting reveal..."):
            try:
                payload = {
                    "kind": "reveal",
                    "uni_id": uni_id.strip(),
                    "number": number,
                    "nonce": nonce.strip()
                }
                
                response = requests.post(api_url, json=payload, timeout=15)
                
                if response.status_code == 200:
                    st.success(f"✅ Success! Server response: {response.text}")
                    st.balloons()
                    st.info("🎯 Check the Results page to see how you did!")
                else:
                    st.error(f"❌ Error: {response.status_code} - {response.text}")
            
            except Exception as e:
                st.error(f"❌ Network error: {str(e)}")

def show_results_page(api_url):
    """Display results and leaderboard"""
    st.header("🏆 Results & Leaderboard")
    
    # Fetch data button
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()
    
    st.markdown("---")
    
    try:
        # Fetch commits and reveals
        commits_url = f"{api_url}?table=commits"
        reveals_url = f"{api_url}?table=reveals"
        
        with st.spinner("Loading data..."):
            commits_raw = get_csv_data(commits_url)
            reveals_raw = get_csv_data(reveals_url)
        
        if not commits_raw or not reveals_raw:
            st.warning("⚠️ No data available yet. Submit some commits and reveals first!")
            return
        
        # Process data (simplified version of merge logic)
        commits = {}
        for r in commits_raw:
            uid = (r.get("uni_id") or "").strip()
            ch = (r.get("commit") or "").strip()
            ts = (r.get("timestamp_utc") or "").strip()
            if uid and ch:
                commits.setdefault(uid, []).append({
                    "timestamp_utc": ts,
                    "ts_parsed": parse_ts(ts),
                    "commit": ch
                })
        
        reveals = {}
        for r in reveals_raw:
            uid = (r.get("uni_id") or "").strip()
            num = (r.get("number") or "").strip()
            nonce = (r.get("nonce") or "").strip()
            ts = (r.get("timestamp_utc") or "").strip()
            if uid and num and nonce:
                reveals.setdefault(uid, []).append({
                    "timestamp_utc": ts,
                    "ts_parsed": parse_ts(ts),
                    "number_raw": num,
                    "nonce": nonce
                })
        
        # Verify and score
        verified_data = []
        for uid, rlist in reveals.items():
            rlist_sorted = sorted(rlist, key=lambda x: (x["ts_parsed"] or datetime.min))
            latest_rev = rlist_sorted[-1]
            ts_rev = latest_rev["ts_parsed"] or datetime.min
            
            try:
                num = int(latest_rev["number_raw"])
            except:
                continue
            
            # Find matching commit
            cands = []
            for c in commits.get(uid, []):
                ts_c = c["ts_parsed"] or datetime.min
                if ts_c <= ts_rev:
                    cands.append(c)
            cands.sort(key=lambda x: (x["ts_parsed"] or datetime.min))
            chosen_commit = cands[-1] if cands else None
            
            if chosen_commit and (ALLOWED_MIN <= num <= ALLOWED_MAX):
                preimage = f"{uid}|{num}|{latest_rev['nonce']}"
                if sha256(preimage) == chosen_commit["commit"]:
                    verified_data.append((uid, num))
        
        if not verified_data:
            st.warning("⚠️ No verified submissions yet!")
            return
        
        # Calculate results
        numbers = [n for _, n in verified_data]
        avg_val = mean(numbers)
        target = K_FACTOR * avg_val
        
        # Calculate distances
        results = []
        for uid, num in verified_data:
            distance = abs(num - target)
            results.append({
                "University ID": uid,
                "Number": num,
                "Distance from Target": round(distance, 4)
            })
        
        results_df = pd.DataFrame(results).sort_values("Distance from Target")
        
        # Display statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Participants", len(verified_data))
        
        with col2:
            st.metric("Class Average", f"{avg_val:.2f}")
        
        with col3:
            st.metric("Target (2/3 avg)", f"{target:.2f}")
        
        with col4:
            winner = results_df.iloc[0]
            st.metric("Winner's Number", int(winner["Number"]))
        
        # Display winners
        st.markdown("---")
        st.subheader("🥇 Winners")
        
        min_distance = results_df["Distance from Target"].min()
        winners_df = results_df[results_df["Distance from Target"] == min_distance]
        
        for idx, row in winners_df.iterrows():
            st.success(f"🏆 **{row['University ID']}** chose **{int(row['Number'])}** (distance: {row['Distance from Target']:.4f})")
        
        # Display full leaderboard
        st.markdown("---")
        st.subheader("📊 Full Leaderboard")
        
        # Format the dataframe for display
        display_df = results_df.copy()
        display_df["Rank"] = range(1, len(display_df) + 1)
        display_df = display_df[["Rank", "University ID", "Number", "Distance from Target"]]
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )
        
        # Distribution chart
        st.markdown("---")
        st.subheader("📈 Number Distribution")
        
        chart_data = pd.DataFrame({
            "Number Chosen": numbers
        })
        
        st.bar_chart(chart_data["Number Chosen"].value_counts().sort_index())
        
        # Statistics
        st.markdown("---")
        st.subheader("📊 Statistics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Minimum", min(numbers))
            st.metric("Maximum", max(numbers))
        
        with col2:
            st.metric("Median", sorted(numbers)[len(numbers)//2])
            st.metric("Range", max(numbers) - min(numbers))
        
        with col3:
            import statistics
            st.metric("Std Dev", f"{statistics.stdev(numbers):.2f}" if len(numbers) > 1 else "N/A")
            st.metric("Target", f"{target:.2f}")
    
    except Exception as e:
        st.error(f"❌ Error loading results: {str(e)}")
        st.info("Make sure the API URL is correct and data is available.")

# Run the app
if __name__ == "__main__":
    main()
