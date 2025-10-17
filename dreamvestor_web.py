import json
import streamlit as st
from pathlib import Path
import time

# -------------------------
# Page Config & Theme
# -------------------------
st.set_page_config(page_title="Dreamvestor", layout="wide", initial_sidebar_state="collapsed")

# -------------------------
# Loading Screen
# -------------------------
with st.container():
    st.markdown("<h1 style='text-align:center;margin-bottom:6px;'>Dreamvestor</h1>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center;color:#6b7280;margin-bottom:12px;'>Explore 45+ career paths • Roadmaps • Salary range • Popularity</div>", unsafe_allow_html=True)
    load_placeholder = st.empty()
    with load_placeholder.container():
        with st.spinner("Preparing Dreamvestor..."):
            for _ in range(3):
                time.sleep(1)
load_placeholder.empty()

# -------------------------
# CSS tweaks
# -------------------------
st.markdown("""
<style>
div[data-testid="stTextInput"] input {height:44px; font-size:16px;}
.card {border:1px solid rgba(0,0,0,0.06); padding:12px; border-radius:8px; margin-bottom:8px;}
.meta {color:#6b7280; font-size:13px; margin-top:4px;}
</style>
""", unsafe_allow_html=True)

# -------------------------
# Load Careers Data
# -------------------------
DATA_PATH = Path(__file__).parent / "careers.json"

@st.cache_data
def load_careers(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

careers = load_careers(DATA_PATH)
fields = sorted({c["field"] for c in careers})

# -------------------------
# Top controls
# -------------------------
st.markdown("## Find a career")
search_col, field_col, sort_col = st.columns([5,2,1])
query = search_col.text_input("Search (title, keywords, roadmap steps)")
selected_field = field_col.selectbox("Field", ["All fields"] + fields)
sort_by = sort_col.selectbox("Sort by", ["Relevance", "Popularity (high→low)"])

# -------------------------
# Filtering
# -------------------------
def matches(career, q, field):
    q = q.lower().strip()
    if field != "All fields" and career["field"] != field:
        return False
    if not q:
        return True
    hay = " ".join([career["name"], career["description"], " ".join(career["roadmap"])]).lower()
    return all(tok in hay for tok in q.split())

filtered = [c for c in careers if matches(c, query, selected_field)]

# Sorting
def salary_high_end(s):
    try:
        parts = s.replace("₹","").replace("LPA","").split("-")
        hi = float(parts[-1])
        return hi
    except:
        return 0

if sort_by.startswith("Popularity"):
    filtered.sort(key=lambda x: {"Low":1,"Medium":2,"High":3}.get(x.get("popularity","Low"),1), reverse=True)
elif sort_by.startswith("Salary"):
    filtered.sort(key=lambda x: salary_high_end(x.get("salary_range","0")), reverse=True)

# -------------------------
# Layout: Left list, Right details
# -------------------------
left_col, right_col = st.columns([3,5])

if "selected_id" not in st.session_state:
    st.session_state.selected_id = None

with left_col:
    st.markdown(f"**Results — {len(filtered)}**")
    for idx, career in enumerate(filtered):
        card_key = f"open_{idx}"
        st.markdown(f"<div class='card'><strong>{career['name']}</strong><div class='meta'>{career['field']} • {career['salary_range']} • Popularity: {career['popularity']}</div></div>", unsafe_allow_html=True)
        if st.button("Open", key=card_key):
            st.session_state.selected_id = idx

with right_col:
    if st.session_state.selected_id is None:
        st.markdown("### Select a career to see details")
        st.write("Click 'Open' on any career in the left column to view its description, roadmap, and salary.")
    else:
        sel = filtered[st.session_state.selected_id]
        st.markdown(f"## {sel['name']}")
        st.markdown(f"**Field:** {sel['field']}")
        st.markdown(f"**Salary range:** {sel['salary_range']}")
        st.markdown(f"**Popularity:** {sel['popularity']}")
        st.markdown("### Description")
        st.write(sel["description"])
        if sel.get("roadmap"):
            st.markdown("### Roadmap")
            for i, step in enumerate(sel["roadmap"], start=1):
                st.markdown(f"{i}. {step}")