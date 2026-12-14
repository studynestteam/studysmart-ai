import streamlit as st
import pandas as pd
from datetime import date, timedelta, time

st.set_page_config(page_title="StudySmart AI", page_icon="📚", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#f8f7ff 0%,#f3f8ff 55%,#fbfaff 100%);}
.block-container {padding-top:2rem; max-width:1200px;}
.hero {background:linear-gradient(115deg,#6d63c8,#719bdc);padding:2.1rem 2.2rem;border-radius:24px;color:white;margin-bottom:1.2rem;box-shadow:0 12px 35px #6d63c826;}
.hero h1 {font-family:'Manrope',sans-serif;font-size:2.35rem;margin:0 0 .4rem 0;color:white;}
.hero p {font-size:1.05rem;margin:0;color:#f4f2ff;}
.pill {display:inline-block;background:#ffffff2c;border:1px solid #ffffff55;padding:6px 12px;border-radius:30px;font-size:.8rem;margin-bottom:12px;}
.panel {background:white;border:1px solid #ecebfa;border-radius:18px;padding:18px 20px;box-shadow:0 5px 18px #302c6410;margin-bottom:12px;}
.small-muted {color:#73738b;font-size:.9rem;}
.team {background:#fff;border:1px solid #e8e6f8;border-radius:15px;padding:15px;text-align:center;}
.team b {color:#4c4a78;}
div[data-testid="stMetric"] {background:white;padding:15px;border:1px solid #ecebfa;border-radius:15px;}
.stButton>button {border-radius:12px;border:0;background:#6d63c8;color:white;font-weight:700;padding:.65rem 1rem;}
.stButton>button:hover {background:#554bb0;color:white;}
</style>
""", unsafe_allow_html=True)

if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "generated" not in st.session_state:
    st.session_state.generated = False
if "plan" not in st.session_state:
    st.session_state.plan = pd.DataFrame()

st.markdown("""
<div class="hero">
  <div class="pill">✦ YOUR PERSONAL AI STUDY COMPANION</div>
  <h1>StudySmart AI</h1>
  <p>Plan smarter. Study better. Make every study session count.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### Welcome to your smarter study routine")
st.write("Create a study plan based on your subjects, exam date, available hours and the topics you want to focus on. Your plan adjusts its priorities to give extra attention to challenging subjects.")

team = ["Ishmeet", "Jasleen", "Amrit", "Dhwani", "Falak"]
cols = st.columns(5)
for col, name in zip(cols, team):
    with col:
        st.markdown(f'<div class="team">🌷<br><b>{name}</b></div>', unsafe_allow_html=True)
st.caption("Project team")

tab1, tab2, tab3, tab4 = st.tabs(["🏠 Dashboard", "🪄 Create my plan", "📈 Progress tracker", "💡 Study tips"])

with tab1:
    st.markdown("#### Your study dashboard")
    done = sum(1 for t in st.session_state.tasks if t["Done"])
    total = len(st.session_state.tasks)
    c1,c2,c3 = st.columns(3)
    c1.metric("Tasks completed", f"{done}/{total}" if total else "0")
    c2.metric("Subjects in your plan", len(st.session_state.plan["Subject"].unique()) if not st.session_state.plan.empty else "0")
    c3.metric("Plan status", "Ready" if st.session_state.generated else "Not generated")
    st.markdown('<div class="panel"><b>How it works</b><br><span class="small-muted">1. Enter your subjects and topics. 2. Tell us your available study time and exam date. 3. Generate a balanced timetable. 4. Track your completed sessions.</span></div>', unsafe_allow_html=True)
    if st.session_state.generated and not st.session_state.plan.empty:
        st.markdown("#### Your latest timetable")
        st.dataframe(st.session_state.plan, use_container_width=True, hide_index=True)

with tab2:
    st.markdown("#### Tell us about your studies")
    with st.form("planner_form"):
        student = st.text_input("Student name", placeholder="Enter your name")
        exam_date = st.date_input("Next examination date", value=date.today()+timedelta(days=14), min_value=date.today())
        daily_hours = st.slider("How many hours can you study each day?", 1, 12, 4)
        st.markdown("##### Add your subjects")
        st.caption("Enter one subject per line in the first box. Use the same order in the next two boxes.")
        subject_text = st.text_area("Subjects (one per line)", "Accountancy\nEconomics\nBusiness Studies\nEnglish")
        weak_text = st.text_area("Subjects you find difficult (one per line)", "Accountancy")
        strong_text = st.text_area("Subjects you feel confident in (one per line)", "English")
        topics_text = st.text_area("Topics or chapters to cover (optional; one per line, in subject order)", "Partnership Accounts\nNational Income\nMarketing Management\nReading Comprehension")
        submitted = st.form_submit_button("✨ Generate my personalised timetable", use_container_width=True)

    if submitted:
        subjects = [x.strip() for x in subject_text.splitlines() if x.strip()]
        weak = {x.strip().lower() for x in weak_text.splitlines() if x.strip()}
        strong = {x.strip().lower() for x in strong_text.splitlines() if x.strip()}
        topics = [x.strip() for x in topics_text.splitlines() if x.strip()]
        if not subjects:
            st.error("Please enter at least one subject.")
        else:
            days_left = max(1, (exam_date-date.today()).days)
            # Allocate daily time using simple explainable priority rules.
            weights = []
            for s in subjects:
                w = 1.0
                if s.lower() in weak: w += 1.2
                if s.lower() in strong: w -= 0.35
                w += max(0, 14-days_left) / 28
                weights.append(max(0.35, w))
            total_weight = sum(weights)
            minutes = [daily_hours*60*w/total_weight for w in weights]
            # Round to 15-minute blocks while keeping at least one block per subject when feasible.
            blocks = [max(15, int(round(m/15))*15) for m in minutes]
            # Correct rounding difference against the largest allocation.
            difference = daily_hours*60 - sum(blocks)
            blocks[weights.index(max(weights))] += difference
            blocks = [max(15, b) for b in blocks]
            rows=[]
            start = 16*60
            cursor = start
            for i, subject in enumerate(subjects):
                duration = blocks[i]
                if cursor + duration > 22*60:
                    cursor = 8*60
                start_time = time(cursor//60, cursor%60).strftime("%I:%M %p")
                end_cursor = cursor + duration
                end_time = time((end_cursor//60)%24, end_cursor%60).strftime("%I:%M %p")
                if subject.lower() in weak: focus = "Priority practice"
                elif subject.lower() in strong: focus = "Quick revision"
                else: focus = "Learn + practise"
                topic = topics[i] if i < len(topics) else "Choose a chapter"
                rows.append({"Time": f"{start_time} – {end_time}", "Subject": subject, "Suggested focus": focus, "Topic / chapter": topic, "Duration (min)": duration})
                cursor = end_cursor + 15
            st.session_state.plan = pd.DataFrame(rows)
            st.session_state.tasks = [{"Task": f'{r["Subject"]}: {r["Topic / chapter"]}', "Done": False} for r in rows]
            st.session_state.generated = True
            st.session_state.student = student or "Student"
            st.session_state.exam_date = exam_date
            st.success(f"Your study plan is ready, {st.session_state.student}! Exam countdown: {days_left} day(s).")
            st.dataframe(st.session_state.plan, use_container_width=True, hide_index=True)
            st.info("Planning method: subjects marked difficult receive extra time; confident subjects receive a shorter revision slot. This is a rule-based AI-style recommendation prototype, not a trained machine-learning model.")

with tab3:
    st.markdown("#### Keep track of your learning")
    if not st.session_state.tasks:
        st.info("Generate a timetable first. Your study tasks will appear here.")
    else:
        st.write("Tick a task after completing it.")
        for i, task in enumerate(st.session_state.tasks):
            st.session_state.tasks[i]["Done"] = st.checkbox(task["Task"], value=task["Done"], key=f"task_{i}")
        completed = sum(t["Done"] for t in st.session_state.tasks)
        total = len(st.session_state.tasks)
        percent = int(completed/total*100) if total else 0
        st.progress(percent/100, text=f"{percent}% completed")
        st.metric("Completed study sessions", f"{completed} of {total}")
        if completed == total:
            st.success("Excellent work! You completed every task in this plan.")

with tab4:
    st.markdown("#### Small habits that make studying easier")
    tips = [
        ("Start with one clear goal", "Decide which chapter or task you want to finish before beginning."),
        ("Use focused study sessions", "Study for a manageable period, then take a short break."),
        ("Practise active recall", "Close your book and try to explain the topic in your own words."),
        ("Revise regularly", "Return to earlier topics instead of leaving all revision until the exam."),
        ("Keep your plan flexible", "If a task takes longer than expected, adjust the next session calmly.")
    ]
    for title, body in tips:
        st.markdown(f'<div class="panel"><b>✦ {title}</b><br><span class="small-muted">{body}</span></div>', unsafe_allow_html=True)

st.divider()
st.markdown("<div style='text-align:center;color:#77758f;padding:8px'>Made with care by Ishmeet • Jasleen • Amrit • Dhwani • Falak<br>StudySmart AI | AI-Based Smart Study Planner for Students</div>", unsafe_allow_html=True)
