# CLAUDE.md - Beauty Contest App

> Comprehensive guide for AI assistants working on the Decentralized Beauty Contest application

## Project Overview

This is a **Streamlit-based web application** for conducting a "Beauty Contest" game theory experiment, used in NEOMA Business School's MSc Fintech & DeFi program. The game demonstrates Nash equilibrium concepts where students:

1. **Commit** to a number (0-100) using cryptographic hashing (commit-reveal scheme)
2. **Reveal** their number during class
3. **Win** if they're closest to 2/3 of the class average

### Key Concept
This implements a **blockchain-inspired commit-reveal pattern** without actual blockchain:
- Students create SHA256 hash commitments (prevents later changes)
- Reveals are verified against original commitments
- Winner is determined algorithmically

---

## Codebase Structure

```
Beauty-Contest-App/
├── beauty_contest_app.py    # Main Streamlit application (single file)
├── README.md                 # Basic project description
├── CLAUDE.md                 # This file - AI assistant guide
└── .git/                     # Git repository
```

**Architecture Pattern:** Single-file monolithic application
- No separate modules or packages
- All logic contained in `beauty_contest_app.py`
- External API backend (Google Apps Script) handles data persistence

---

## Technology Stack

### Core Dependencies
```python
streamlit           # Web UI framework (v1.x compatible)
hashlib            # SHA256 hashing (Python stdlib)
requests           # HTTP client for API calls
pandas             # Data manipulation and display
datetime           # Timestamp handling (timezone-aware)
statistics         # Statistical calculations (mean, stdev)
csv                # CSV parsing from API
io                 # In-memory CSV processing
```

### External Services
- **Google Apps Script API** - Backend for storing commits/reveals
  - Default endpoint: `https://script.google.com/macros/s/...`
  - Accepts POST (commit/reveal) and GET (CSV export)

---

## Key Components

### 1. Configuration Constants (Lines 26-33)
```python
K_FACTOR = 2/3                    # Target = 2/3 of average
ALLOWED_MIN, ALLOWED_MAX = 0, 100 # Valid number range
COMMIT_DEADLINE_UTC               # When commits close
REVEAL_OPEN_UTC                   # When reveals open
DEFAULT_API                       # Google Apps Script endpoint
```

**IMPORTANT:** Dates appear inconsistent (Nov 30, 2025 deadline vs Oct 21 reveal open). This likely needs correction in future edits.

### 2. Core Functions

#### Cryptographic Functions
- `sha256(s: str) -> str` (Line 36) - Generates commitment hashes
  - Format: SHA256 of `"{uni_id}|{number}|{nonce}"`
  - Example: `student123|42|mySecret` → hash

#### Time Management
- `now_utc()` (Line 40) - Current UTC time
- `is_commit_open()` (Line 44) - Check if commits allowed
- `is_reveal_open()` (Line 48) - Check if reveals allowed
- `parse_ts(ts: str)` (Line 52) - Parse ISO timestamps

#### Data Fetching
- `get_csv_data(url: str)` (Line 59) - Fetch/parse CSV from API
  - Returns list of dicts
  - 20-second timeout
  - Error handling with user-facing messages

### 3. Page Components

#### Navigation Structure (Line 116+)
```
Main App (main())
├── 📖 Rules (show_rules)        # Game instructions
├── 🔒 Commit (show_commit_page) # Submit commitments
├── 🔓 Reveal (show_reveal_page) # Reveal numbers
└── 🏆 Results (show_results_page) # Leaderboard
```

#### Commit Phase (Line 248)
- **Input:** uni_id, number (0-100), nonce (secret)
- **Process:** Generate preimage → SHA256 hash → Display → Submit
- **Output:** Commitment hash + preimage (user must save!)
- **API Call:** POST with `{"kind": "commit", "uni_id": ..., "commit": ...}`

#### Reveal Phase (Line 365)
- **Input:** Same uni_id, number, nonce as commit
- **Process:** Reconstruct preimage → Submit to API
- **Verification:** Server checks hash matches earlier commit
- **API Call:** POST with `{"kind": "reveal", "uni_id": ..., "number": ..., "nonce": ...}`

#### Results Phase (Line 464)
- **Fetches:** Commits CSV + Reveals CSV from API
- **Processing:**
  1. Merge commits/reveals by uni_id
  2. Verify reveals match commits (SHA256 check)
  3. Calculate average of valid numbers
  4. Calculate target (2/3 × average)
  5. Rank by distance from target
- **Display:** Winner, leaderboard, statistics, charts

---

## Development Workflows

### Running the Application

```bash
# Install dependencies (if requirements.txt exists)
pip install streamlit pandas requests

# Run locally
streamlit run beauty_contest_app.py

# Access at http://localhost:8501
```

### Testing the Commit-Reveal Flow

1. **Test Commit:**
   - Go to Commit page
   - Enter: `test_student`, number `50`, nonce `secret123`
   - Expected hash: `sha256("test_student|50|secret123")`
   - Save the preimage string!

2. **Test Reveal:**
   - Go to Reveal page
   - Enter exact same values
   - Should verify successfully

3. **Test Results:**
   - Go to Results page
   - Should see test_student in leaderboard

### Deployment

**Streamlit Cloud:**
```bash
# No special config needed - just connect GitHub repo
# Streamlit will detect beauty_contest_app.py automatically
```

**Manual Deployment:**
```bash
# Docker
FROM python:3.11-slim
COPY beauty_contest_app.py /app/
RUN pip install streamlit pandas requests
CMD ["streamlit", "run", "/app/beauty_contest_app.py"]
```

---

## Code Conventions

### Style Guidelines
1. **Docstrings:** Only for main functions (not all functions)
2. **Type Hints:** Minimal usage (only where helpful)
3. **Imports:** Standard lib → Third party → Local (none here)
4. **Line Length:** Generally under 100 characters
5. **Naming:**
   - Functions: `snake_case`
   - Constants: `UPPER_SNAKE_CASE`
   - Variables: `snake_case`

### Streamlit Patterns Used
```python
# Page config (must be first Streamlit command)
st.set_page_config(...)

# Custom CSS injection
st.markdown("<style>...</style>", unsafe_allow_html=True)

# Sidebar navigation
with st.sidebar:
    page = st.radio(...)

# Form submission (prevents reruns on each input)
with st.form("form_name"):
    # inputs...
    submitted = st.form_submit_button(...)
```

### Error Handling Pattern
```python
try:
    # API call or processing
except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    return  # Stop execution
```

---

## Important Constants & Configuration

### Time Configuration
```python
# Lines 29-30
COMMIT_DEADLINE_UTC = datetime(2025, 11, 30, 22, 59, 59, tzinfo=timezone.utc)
REVEAL_OPEN_UTC = datetime(2025, 10, 21, 22, 0, 0, tzinfo=timezone.utc)
```

**WARNING:** These dates are inconsistent (reveal opens BEFORE commit deadline). Verify intended dates before production use.

### API Endpoints
```python
# Line 33
DEFAULT_API = "https://script.google.com/macros/s/.../exec"

# Usage patterns:
commits_url = f"{api_url}?table=commits"  # GET commits CSV
reveals_url = f"{api_url}?table=reveals"  # GET reveals CSV
# POST to api_url with JSON payload
```

### Game Parameters
```python
K_FACTOR = 2/3              # Target = 2/3 of average
ALLOWED_MIN, ALLOWED_MAX = 0, 100  # Valid number range
```

---

## Common Tasks

### 1. Change Game Dates
**File:** `beauty_contest_app.py`
**Lines:** 29-30

```python
# Update these constants
COMMIT_DEADLINE_UTC = datetime(2026, 1, 15, 23, 59, 59, tzinfo=timezone.utc)
REVEAL_OPEN_UTC = datetime(2026, 1, 16, 0, 0, 0, tzinfo=timezone.utc)
```

**Also update sidebar captions** (Lines 151-152)

### 2. Change Target Formula
**Current:** Winner closest to 2/3 of average
**To change:** Modify `K_FACTOR` (Line 27)

```python
K_FACTOR = 3/4  # Now target is 3/4 of average
```

**Also update:** Rules text (Lines 175, 222), sidebar subtitle (Line 119)

### 3. Add API Authentication
**Current:** No authentication on API calls
**To add:**

```python
# In get_csv_data() and API POST sections
headers = {"Authorization": f"Bearer {API_KEY}"}
requests.get(url, headers=headers, timeout=20)
```

### 4. Add Input Validation
**Example:** Require specific uni_id format

```python
# In show_commit_page(), after uni_id input
import re
if not re.match(r'^[a-zA-Z0-9_]+$', uni_id):
    st.error("❌ University ID must be alphanumeric!")
    return
```

### 5. Export Results as CSV
**Add after leaderboard display (Line 600):**

```python
csv = results_df.to_csv(index=False)
st.download_button(
    label="📥 Download Results CSV",
    data=csv,
    file_name="beauty_contest_results.csv",
    mime="text/csv"
)
```

### 6. Add Multiple Rounds
**Current:** Single game
**To implement:**
- Add `round_id` field to commits/reveals
- Filter results by selected round
- Add round selector in sidebar

---

## API Integration

### Google Apps Script Backend

**Expected API Behavior:**

#### POST /exec (Commit)
```json
{
  "kind": "commit",
  "uni_id": "student123",
  "commit": "abc123..."
}
```
**Response:** HTTP 200 with success message

#### POST /exec (Reveal)
```json
{
  "kind": "reveal",
  "uni_id": "student123",
  "number": 42,
  "nonce": "secret"
}
```
**Response:** HTTP 200 with success message

#### GET /exec?table=commits
**Response:** CSV format
```csv
uni_id,commit,timestamp_utc
student123,abc123...,2025-11-30T20:00:00Z
```

#### GET /exec?table=reveals
**Response:** CSV format
```csv
uni_id,number,nonce,timestamp_utc
student123,42,secret,2025-12-01T10:00:00Z
```

### Data Verification Logic (Line 514-538)

**Process:**
1. For each reveal, find all commits from same uni_id
2. Filter commits to only those BEFORE reveal timestamp
3. Use latest valid commit
4. Reconstruct preimage: `"{uni_id}|{number}|{nonce}"`
5. Verify: `sha256(preimage) == commit_hash`
6. Only verified entries count toward results

---

## Security Considerations

### 1. Commit-Reveal Scheme
**Purpose:** Prevent students from seeing others' choices before committing

**Vulnerabilities:**
- **Server trust:** Students must trust server doesn't reveal commits early
- **Nonce reuse:** Using same nonce across games reveals pattern
- **Rainbow tables:** Not relevant (personalized with uni_id)

### 2. Input Validation
**Current validation:**
- Number range: 0-100 ✅
- Required fields: uni_id, nonce ✅
- Type checking: int conversion for numbers ✅

**Missing validation:**
- uni_id format (could be SQL injection if backend isn't safe)
- Nonce length/complexity
- Rate limiting on submissions

### 3. API Security
**Current:** No authentication, public endpoint
**Risks:**
- Anyone can submit commits/reveals
- No rate limiting
- Potential for spam/manipulation

**Recommendations:**
- Add API key authentication
- Implement rate limiting
- Validate uni_id against enrollment list

### 4. Timestamp Manipulation
**Mitigation:** Server-side timestamps (not client-provided)
- App doesn't send timestamps, server generates them
- Prevents backdating commits

---

## Testing Guidelines

### Manual Test Cases

#### Test Case 1: Valid Commit-Reveal Flow
```
1. Commit: uni_id="test1", number=50, nonce="secret"
2. Verify hash displayed
3. Save preimage
4. Reveal with same values
5. Expected: Success message, appears in results
```

#### Test Case 2: Invalid Reveal (Wrong Nonce)
```
1. Commit: uni_id="test2", number=30, nonce="abc"
2. Reveal: uni_id="test2", number=30, nonce="xyz"
3. Expected: Server rejects (hash mismatch)
```

#### Test Case 3: Invalid Reveal (Changed Number)
```
1. Commit: uni_id="test3", number=40, nonce="abc"
2. Reveal: uni_id="test3", number=50, nonce="abc"
3. Expected: Server rejects (hash mismatch)
```

#### Test Case 4: Results Calculation
```
Given reveals: [10, 20, 30, 40, 50]
Expected:
- Average = 30
- Target = 20 (2/3 × 30)
- Winner = student with 20
```

### Edge Cases to Test
1. Empty database (no commits/reveals)
2. Commits without reveals
3. Reveals without matching commits
4. Multiple commits from same user (uses latest)
5. Concurrent submissions
6. Special characters in uni_id or nonce
7. Very large/small numbers

---

## Troubleshooting

### Common Issues

#### 1. "Error fetching data"
**Cause:** API endpoint unreachable or wrong URL
**Fix:**
- Check API URL in sidebar
- Test endpoint in browser: `{API_URL}?table=commits`
- Verify Google Apps Script is deployed as web app

#### 2. "No verified submissions yet"
**Cause:** Hash mismatch between commit and reveal
**Fix:**
- Ensure exact same uni_id, number, nonce in reveal
- Check for trailing spaces in inputs
- Verify commit was submitted successfully first

#### 3. Date/Time Confusion
**Cause:** UTC vs local time zones
**Fix:**
- App uses UTC internally
- Display mentions "CET" but compares against UTC
- Ensure date constants use timezone-aware datetimes

#### 4. Results Not Updating
**Cause:** Streamlit caching or API delay
**Fix:**
- Click "Refresh Data" button
- Hard refresh browser (Ctrl+Shift+R)
- Check API returns updated CSV

---

## Future Enhancements

### Suggested Improvements

1. **Multiple Game Rounds**
   - Add round selection
   - Track rounds in database
   - Compare results across rounds

2. **Admin Dashboard**
   - View all commits in real-time
   - Manual verification tools
   - Export functionality

3. **Better Visualizations**
   - Interactive charts (Plotly)
   - Distribution histograms
   - Strategy analysis (level-k reasoning)

4. **Email Notifications**
   - Confirm commits via email
   - Remind students to reveal
   - Announce winners

5. **Mobile Optimization**
   - Responsive design improvements
   - Touch-friendly forms

6. **Real Blockchain Integration**
   - Ethereum smart contract
   - IPFS for data storage
   - True decentralization

7. **Analytics**
   - Compare with historical data
   - Nash equilibrium convergence
   - Strategy classification

---

## File Modification Guidelines

### When Editing `beauty_contest_app.py`

**DO:**
- Test locally before committing
- Update date constants if game dates change
- Maintain consistent styling (emoji prefixes, etc.)
- Preserve commit-reveal verification logic
- Keep timezone-aware datetime usage

**DON'T:**
- Change hash algorithm (breaks existing commits)
- Remove required fields from forms
- Break API contract (backend compatibility)
- Add dependencies without testing installation
- Ignore error handling for API calls

### Git Workflow

```bash
# Current branch
git branch  # Should show: claude/claude-md-miomqe2v1j2kmywb-01HseYtRZnme7yBdc5erKUfu

# Make changes, then:
git add beauty_contest_app.py
git commit -m "Brief description of changes"
git push -u origin claude/claude-md-miomqe2v1j2kmywb-01HseYtRZnme7yBdc5erKUfu
```

---

## Dependencies & Requirements

### Python Version
**Recommended:** Python 3.9+
**Minimum:** Python 3.7 (for timezone-aware datetimes)

### Creating `requirements.txt`
If deploying to Streamlit Cloud or other platforms:

```txt
streamlit>=1.28.0
pandas>=2.0.0
requests>=2.31.0
```

**Note:** `hashlib`, `datetime`, `statistics`, `csv`, `io` are stdlib (no installation needed)

---

## Quick Reference

### Key Functions to Understand
1. `sha256()` - Line 36 - Hash generation
2. `get_csv_data()` - Line 59 - API data fetching
3. `show_commit_page()` - Line 248 - Commit UI
4. `show_reveal_page()` - Line 365 - Reveal UI
5. `show_results_page()` - Line 464 - Results logic (most complex)

### Important Line Numbers
- Configuration: 18-33
- Time checks: 44-50
- Commit form: 278-363
- Reveal form: 391-462
- Results verification: 514-538
- Winner calculation: 545-560

### Critical Constants
```python
K_FACTOR = 2/3              # Target multiplier
COMMIT_DEADLINE_UTC         # When commits close
REVEAL_OPEN_UTC             # When reveals open
DEFAULT_API                 # Backend endpoint
```

---

## Contact & Support

**For AI Assistants:**
- This codebase is self-contained and well-documented
- Check function docstrings for details
- Test changes locally with `streamlit run`
- Verify API integration before deployment

**For Human Developers:**
- Repository: https://github.com/ThomasA17/Beauty-Contest-App
- Course: NEOMA MSc Fintech & DeFi
- Backend: Google Apps Script (separate repository/deployment)

---

**Last Updated:** 2025-12-02
**Documentation Version:** 1.0
**App Version:** Single-file monolith
