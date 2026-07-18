"""
OrbitGuide — Cosmic-themed How-To App
Standalone Streamlit app. Part of the App Universe.

Curated step-by-step guides across everyday categories (home, tech,
cooking, car, life admin). Search + category filters. Checkable steps
with progress tracking persisted to JSON.
"""

import streamlit as st
import json
import os

st.set_page_config(page_title="OrbitGuide", page_icon="🧭", layout="wide", initial_sidebar_state="expanded")

PROGRESS_FILE = "orbit_guide_progress.json"

THEMES = {
    "Nebula Purple": {"primary": "#a78bfa", "secondary": "#f472b6", "accent": "#818cf8"},
    "Aurora Green":  {"primary": "#34d399", "secondary": "#a3e635", "accent": "#22d3ee"},
    "Solar Flare":   {"primary": "#fb923c", "secondary": "#f87171", "accent": "#fbbf24"},
    "Deep Space":    {"primary": "#60a5fa", "secondary": "#818cf8", "accent": "#38bdf8"},
    "Rose Comet":    {"primary": "#fb7185", "secondary": "#f472b6", "accent": "#e879f9"},
}

GUIDES = [
    {"id": "unclog-drain", "title": "Unclog a Slow Bathroom Drain", "category": "Home", "time": "15 min",
     "steps": ["Remove the drain cover/stopper by hand or with a screwdriver.",
               "Use a flashlight to check for visible hair or debris and pull it out with gloved fingers or a drain snake.",
               "Pour a kettle of boiling water down the drain to loosen residue.",
               "Mix 1/2 cup baking soda with 1/2 cup vinegar, pour down the drain, and let it fizz for 10 minutes.",
               "Flush with more boiling or hot tap water.",
               "Test the drain — if still slow, repeat once before considering a plumber."]},
    {"id": "reset-router", "title": "Fix Slow Wi-Fi at Home", "category": "Tech", "time": "10 min",
     "steps": ["Restart your router and modem — unplug both, wait 30 seconds, plug the modem in first, then the router.",
               "Check how many devices are connected and disconnect ones you're not using.",
               "Move the router to a central, elevated location away from walls and metal objects.",
               "Log into your router's admin page and check for firmware updates.",
               "Switch your Wi-Fi channel if you're in a crowded building (routers often auto-select, but manual can help).",
               "If still slow, run a speed test and compare to your plan's advertised speed."]},
    {"id": "boil-egg", "title": "Boil the Perfect Egg", "category": "Cooking", "time": "12 min",
     "steps": ["Place eggs in a single layer in a saucepan and cover with cold water by about 1 inch.",
               "Bring water to a rolling boil over high heat.",
               "Once boiling, remove from heat, cover, and let sit: 6 min for soft-boiled, 9 min for jammy, 12 min for hard-boiled.",
               "While waiting, prepare an ice bath in a bowl.",
               "Transfer eggs to the ice bath for at least 5 minutes to stop cooking.",
               "Peel starting from the wider end, under running water if needed."]},
    {"id": "jump-start-car", "title": "Jump-Start a Car", "category": "Car", "time": "10 min",
     "steps": ["Park the working car close to the dead one without them touching, both in park/neutral with engines off.",
               "Connect the red (positive) clamp to the dead battery's positive terminal, then the other red clamp to the working battery's positive terminal.",
               "Connect the black (negative) clamp to the working battery's negative terminal.",
               "Connect the final black clamp to an unpainted metal surface on the dead car's engine block (not the battery) to avoid sparks near the battery.",
               "Start the working car and let it run for a few minutes.",
               "Try starting the dead car. If it starts, let it run 15-20 minutes before removing clamps in reverse order."]},
    {"id": "file-taxes-basics", "title": "Organize Documents for Filing Taxes", "category": "Life Admin", "time": "30 min",
     "steps": ["Gather income documents: W-2s, 1099s, and any freelance/side income records.",
               "Collect deduction records: mortgage interest statements, charitable donation receipts, medical expenses.",
               "Pull last year's tax return for reference.",
               "Note any life changes (marriage, new dependents, home purchase) that may affect filing status or credits.",
               "Decide whether to file yourself with software or work with a preparer based on complexity.",
               "Set a calendar reminder a week before the deadline to file with buffer time."]},
    {"id": "clean-cast-iron", "title": "Clean and Season a Cast Iron Pan", "category": "Cooking", "time": "15 min",
     "steps": ["While the pan is still warm, rinse with hot water (avoid soap for well-seasoned pans).",
               "Scrub off stuck food with a stiff brush or non-metal scraper.",
               "Dry the pan completely with a towel, then heat it on the stove for 1-2 minutes to evaporate any remaining moisture.",
               "Apply a very thin layer of neutral oil (like vegetable or flaxseed) with a paper towel, wiping off excess.",
               "Let it cool completely before storing in a dry place."]},
    {"id": "backup-phone", "title": "Back Up Your Phone Before an Update", "category": "Tech", "time": "20 min",
     "steps": ["Connect your phone to Wi-Fi and plug it into power.",
               "iPhone: go to Settings > [Your Name] > iCloud > iCloud Backup and tap 'Back Up Now'.",
               "Android: go to Settings > Google > Backup and ensure it's toggled on, then tap 'Back up now'.",
               "Confirm the backup completed by checking the 'last backup' timestamp.",
               "Optionally connect to a computer for a local backup as a second safety net.",
               "Once confirmed, proceed with your software update."]},
    {"id": "remove-wine-stain", "title": "Remove a Fresh Red Wine Stain", "category": "Home", "time": "10 min",
     "steps": ["Blot (don't rub) the stain immediately with a clean cloth to absorb excess wine.",
               "Sprinkle a generous layer of salt directly on the stain to help draw out the liquid.",
               "Let the salt sit for a few minutes, then rinse the fabric with cold water from the back of the stain.",
               "Apply a mix of dish soap and hydrogen peroxide (test on a hidden spot first) and gently work it in.",
               "Rinse again with cold water and check if the stain is gone before drying — heat will set any remaining stain.",
               "Repeat if needed, then launder as usual."]},
    {"id": "change-tire", "title": "Change a Flat Tire", "category": "Car", "time": "25 min",
     "steps": ["Pull over to a flat, stable surface away from traffic and turn on hazard lights.",
               "Apply the parking brake and place wheel wedges if available.",
               "Loosen the lug nuts slightly (counterclockwise) before jacking up the car.",
               "Position the jack under the vehicle's frame near the flat tire and raise it until the tire is off the ground.",
               "Fully remove the lug nuts and the flat tire.",
               "Mount the spare, hand-tighten the lug nuts, lower the car, then fully tighten the nuts in a star pattern.",
               "Drive to a service station soon — spare tires aren't meant for long-term use."]},
    {"id": "negotiate-salary", "title": "Prepare to Negotiate a Salary Offer", "category": "Life Admin", "time": "40 min",
     "steps": ["Research market salary ranges for the role using sites like Levels.fyi, Glassdoor, or Payscale.",
               "List your key achievements and how they map to the role's responsibilities.",
               "Decide your target number, your minimum acceptable number, and any non-salary items you value (PTO, remote work, signing bonus).",
               "Practice saying your ask out loud or with a friend so it doesn't feel new in the moment.",
               "In the conversation, let them share the offer first, then respond with your counter and rationale.",
               "Get the final agreement in writing before resigning from any current role."]},
    {"id": "descale-coffee-maker", "title": "Descale a Coffee Maker", "category": "Home", "time": "45 min",
     "steps": ["Mix equal parts water and white vinegar (or a descaling solution) and fill the reservoir.",
               "Run a brew cycle halfway, then stop and let the solution sit in the machine for 30-60 minutes.",
               "Resume and finish the brew cycle.",
               "Discard the vinegar-water mixture from the carafe.",
               "Run 2-3 cycles of plain water through the machine to rinse out any residual vinegar taste.",
               "Wipe down the exterior and any removable parts before your next regular brew."]},
    {"id": "prep-job-interview", "title": "Prepare for a Job Interview", "category": "Life Admin", "time": "1 hr",
     "steps": ["Research the company's mission, recent news, and the specific team you're interviewing with.",
               "Review the job description and prepare 2-3 stories (using the STAR method) that show relevant skills.",
               "Prepare 3-5 thoughtful questions to ask the interviewer about the role or team.",
               "Do a mock run of your 'tell me about yourself' answer out loud, keeping it under 2 minutes.",
               "Plan your outfit and test your tech (camera/mic) if it's a virtual interview.",
               "Get a good night's sleep and arrive/log in 5-10 minutes early."]},
]

CATEGORIES = sorted(set(g["category"] for g in GUIDES))

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_progress(progress):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f)

if "progress" not in st.session_state:
    st.session_state.progress = load_progress()
if "theme" not in st.session_state:
    st.session_state.theme = "Nebula Purple"
if "open_guide" not in st.session_state:
    st.session_state.open_guide = None

t = THEMES[st.session_state.theme]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Outfit', sans-serif; }}
.stApp {{ background: radial-gradient(ellipse at top, #1a1333 0%, #0a0715 50%, #050308 100%); background-attachment: fixed; }}
.stApp::before {{
    content: ""; position: fixed; top:0; left:0; width:100%; height:100%;
    background-image: radial-gradient(2px 2px at 20% 30%, white, transparent),
        radial-gradient(2px 2px at 60% 70%, white, transparent),
        radial-gradient(1px 1px at 80% 10%, white, transparent),
        radial-gradient(1px 1px at 40% 90%, white, transparent),
        radial-gradient(1px 1px at 90% 50%, white, transparent);
    background-size: 300px 300px; opacity: 0.4; pointer-events: none; z-index: 0;
}}
h1, h2, h3 {{ color: white !important; font-weight: 700 !important; }}
.hero {{ text-align: center; padding: 1rem 0 0.5rem; }}
.hero h1 {{ font-size: 2.4rem; background: linear-gradient(135deg, {t['primary']}, {t['secondary']});
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin-bottom: 0.2rem; }}
.hero p {{ color: rgba(255,255,255,0.6); font-size: 0.95rem; }}
.glass-card {{ background: rgba(255,255,255,0.05); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px; padding: 1.2rem 1.4rem; margin-bottom: 1rem; transition: all .25s ease; cursor: pointer; }}
.glass-card:hover {{ border-color: {t['primary']}88; transform: translateY(-3px); box-shadow: 0 8px 24px rgba(0,0,0,0.4); }}
.guide-title {{ font-size: 1.1rem; font-weight: 700; color: white; margin-bottom: 0.3rem; }}
.pill {{ display: inline-block; background: {t['primary']}22; color: {t['primary']}; border: 1px solid {t['primary']}55;
    border-radius: 999px; padding: 0.15rem 0.7rem; font-size: 0.72rem; font-weight: 600; margin-right: 0.4rem; }}
section[data-testid="stSidebar"] {{ background: rgba(10,7,21,0.9); backdrop-filter: blur(10px); }}
.stTextInput input, .stSelectbox div[data-baseweb="select"] {{
    background: rgba(255,255,255,0.07) !important; color: white !important; border-radius: 10px !important;
    -webkit-text-fill-color: white !important; }}
.stButton button {{ background: linear-gradient(135deg, {t['primary']}, {t['secondary']}) !important; color: white !important;
    border: none !important; border-radius: 10px !important; font-weight: 600 !important; }}
.stProgress > div > div {{ background: linear-gradient(135deg, {t['primary']}, {t['secondary']}) !important; }}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 🎨 Theme")
    st.session_state.theme = st.selectbox("Color theme", list(THEMES.keys()),
                                           index=list(THEMES.keys()).index(st.session_state.theme))
    st.markdown("---")
    st.markdown("### 🔍 Filter Guides")
    search = st.text_input("Search", placeholder="e.g. tire, wifi, egg...", label_visibility="collapsed")
    selected_categories = st.multiselect("Categories", CATEGORIES)
    st.markdown("---")
    st.markdown(f"**{len(GUIDES)}** guides across **{len(CATEGORIES)}** categories")

st.markdown("""
<div class="hero"><h1>🧭 OrbitGuide</h1><p>Clear, step-by-step instructions for everyday problems.</p></div>
""", unsafe_allow_html=True)

filtered = GUIDES
if search:
    s = search.lower()
    filtered = [g for g in filtered if s in g["title"].lower() or s in g["category"].lower()
                or any(s in step.lower() for step in g["steps"])]
if selected_categories:
    filtered = [g for g in filtered if g["category"] in selected_categories]

if st.session_state.open_guide:
    guide = next((g for g in GUIDES if g["id"] == st.session_state.open_guide), None)
    if guide:
        if st.button("← Back to all guides"):
            st.session_state.open_guide = None
            st.rerun()

        st.markdown(f"## {guide['title']}")
        st.markdown(f'<span class="pill">{guide["category"]}</span><span class="pill">⏱ {guide["time"]}</span>', unsafe_allow_html=True)
        st.markdown("")

        done_steps = st.session_state.progress.get(guide["id"], [])
        completed_count = len([s for s in done_steps if s])
        st.progress(completed_count / len(guide["steps"]) if guide["steps"] else 0)
        st.caption(f"{completed_count} of {len(guide['steps'])} steps complete")

        for i, step in enumerate(guide["steps"]):
            checked = i in done_steps
            new_checked = st.checkbox(f"**Step {i+1}:** {step}", value=checked, key=f"{guide['id']}_step_{i}")
            if new_checked != checked:
                current = set(st.session_state.progress.get(guide["id"], []))
                if new_checked:
                    current.add(i)
                else:
                    current.discard(i)
                st.session_state.progress[guide["id"]] = sorted(current)
                save_progress(st.session_state.progress)
                st.rerun()

        if completed_count == len(guide["steps"]) and guide["steps"]:
            st.success("🎉 All steps complete! Nice work.")
            if st.button("Reset progress"):
                st.session_state.progress[guide["id"]] = []
                save_progress(st.session_state.progress)
                st.rerun()
else:
    if not filtered:
        st.info("No guides match your search. Try a different term or clear filters.")
    else:
        cols = st.columns(3)
        for i, g in enumerate(filtered):
            done_steps = st.session_state.progress.get(g["id"], [])
            progress_pct = len(done_steps) / len(g["steps"]) if g["steps"] else 0
            with cols[i % 3]:
                st.markdown(f"""
                <div class="glass-card">
                    <div class="guide-title">{g['title']}</div>
                    <span class="pill">{g['category']}</span><span class="pill">⏱ {g['time']}</span>
                </div>
                """, unsafe_allow_html=True)
                if progress_pct > 0:
                    st.progress(progress_pct)
                if st.button("Open guide →", key=f"open_{g['id']}", use_container_width=True):
                    st.session_state.open_guide = g["id"]
                    st.rerun()

st.markdown("---")
st.caption("OrbitGuide · Part of the App Universe · Guides are general instructions — use judgment and consult a professional for anything involving electrical work, structural repairs, or safety risks.")
