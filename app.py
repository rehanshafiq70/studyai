import streamlit as st
import anthropic
import json
from datetime import date

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StudyAI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #1E1B4B 0%, #13111F 100%); }
[data-testid="stSidebar"] * { color: rgba(255,255,255,0.85) !important; }
.stButton > button { border-radius: 10px !important; font-weight: 600 !important; }
.stButton > button[kind="primary"] { background: linear-gradient(135deg,#6366F1,#4F46E5) !important; border:none !important; color:white !important; }
.stTextArea textarea, .stTextInput input { border-radius: 10px !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }
div.stMetric { background: white; border: 1px solid #E2E8F0; border-radius: 16px; padding: 16px !important; }
</style>
""", unsafe_allow_html=True)

# ── SESSION DEFAULTS ──────────────────────────────────────────────────────────
for k, v in {
    "logged_in": False,
    "username": "",
    "page": "🏠 Dashboard",
    "chat_history": [],
    "chat_subject": "General",
    "mcq_questions": [],
    "mcq_answers": {},
    "mcq_submitted": False,
    "quiz_questions": [],
    "quiz_current": 0,
    "quiz_score": 0,
    "quiz_done": False,
    "quiz_results": [],
    "last_summary": "",
    "pdf_analysis": "",
    "planner_result": None,
    "planner_rows": [{"subject": "", "date": "", "hours": 2}],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── API CLIENT ────────────────────────────────────────────────────────────────
def get_client():
    key = st.secrets.get("ANTHROPIC_API_KEY", "")
    if not key:
        st.error("🔑 API key nahi mili. Streamlit Secrets mein ANTHROPIC_API_KEY daalo.")
        st.stop()
    return anthropic.Anthropic(api_key=key)

def ask_claude(messages, system, max_tokens=1500):
    client = get_client()
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=max_tokens,
        system=system,
        messages=messages,
    )
    return resp.content[0].text

# ── AUTH ──────────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    c1, c2, c3 = st.columns([1, 1.2, 1])
    with c2:
        st.markdown("""
        <div style='text-align:center;padding:40px 0 20px;'>
            <div style='width:70px;height:70px;border-radius:50%;
                background:linear-gradient(135deg,#6366F1,#EC4899);
                margin:0 auto 14px;display:flex;align-items:center;
                justify-content:center;font-size:2rem;'>🎓</div>
            <h1 style='color:#1E1B4B;margin:0;'>StudyAI</h1>
            <p style='color:#64748B;'>AI-Powered Student Assistant</p>
        </div>
        """, unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["Sign In", "Sign Up"])
        with tab1:
            em = st.text_input("Email", placeholder="student@example.com", key="li_em")
            pw = st.text_input("Password", type="password", key="li_pw")
            if st.button("Sign In 🚀", type="primary", use_container_width=True):
                if em and pw:
                    st.session_state.logged_in = True
                    st.session_state.username = em.split("@")[0].title()
                    st.rerun()
                else:
                    st.error("Email aur password daalo.")
        with tab2:
            nm = st.text_input("Full Name", placeholder="Ahmed Khan", key="su_nm")
            em2 = st.text_input("Email", placeholder="student@example.com", key="su_em")
            pw2 = st.text_input("Password", type="password", key="su_pw")
            if st.button("Create Account ✨", type="primary", use_container_width=True):
                if nm and em2 and pw2:
                    st.session_state.logged_in = True
                    st.session_state.username = nm.split()[0]
                    st.rerun()
                else:
                    st.error("Sab fields bharo.")
    st.stop()

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style='padding:8px 0 16px;'>
        <div style='display:flex;align-items:center;gap:10px;'>
            <div style='width:40px;height:40px;border-radius:50%;
                background:linear-gradient(135deg,#6366F1,#EC4899);
                display:flex;align-items:center;justify-content:center;font-size:1.3rem;'>🎓</div>
            <div>
                <div style='font-size:1.1rem;font-weight:700;'>StudyAI</div>
                <div style='font-size:0.72rem;opacity:0.5;'>AI Learning Assistant</div>
            </div>
        </div>
    </div>
    <div style='background:rgba(255,255,255,0.07);border-radius:12px;padding:12px;margin-bottom:16px;'>
        <div style='display:flex;align-items:center;gap:10px;'>
            <div style='width:36px;height:36px;border-radius:50%;
                background:linear-gradient(135deg,#6366F1,#EC4899);
                display:flex;align-items:center;justify-content:center;
                font-weight:700;font-size:0.9rem;color:white;'>
                {st.session_state.username[0].upper()}
            </div>
            <div>
                <div style='font-weight:600;font-size:0.875rem;'>{st.session_state.username}</div>
                <div style='font-size:0.72rem;opacity:0.5;'>Student</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    pages = [
        "🏠 Dashboard", "💬 AI Chat", "📝 Summarizer",
        "❓ MCQ Generator", "🏆 Quiz Mode", "📅 Study Planner", "📄 PDF Analysis"
    ]
    page = st.radio("Navigation", pages,
                    index=pages.index(st.session_state.page),
                    label_visibility="collapsed")
    st.session_state.page = page
    st.divider()
    if st.button("⎋ Sign Out", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Dashboard":
    st.markdown(f"## Welcome back, {st.session_state.username} 👋")
    st.caption("Your AI-powered learning overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💬 Chat Sessions", "12", "+3 today")
    c2.metric("📝 Summaries", "8", "+1 today")
    c3.metric("🏆 Quizzes Done", "5", "+2 this week")
    c4.metric("📄 PDFs Analyzed", "3", "All time")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Subject Progress")
        for subj, pct, color in [
            ("Biology", 75, "#10B981"),
            ("Mathematics", 60, "#6366F1"),
            ("Computer Science", 90, "#F59E0B"),
            ("Physics", 45, "#EC4899"),
        ]:
            st.markdown(f"""
            <div style='display:flex;justify-content:space-between;font-size:0.85rem;margin-bottom:4px;'>
                <span style='font-weight:500;'>{subj}</span>
                <span style='color:#64748B;'>{pct}%</span>
            </div>
            <div style='background:#E2E8F0;border-radius:99px;height:8px;margin-bottom:12px;'>
                <div style='width:{pct}%;background:{color};height:8px;border-radius:99px;'></div>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.markdown("### 🕐 Recent Activity")
        for icon, label, score, color, time in [
            ("🏆", "Biology Quiz", "8/10", "#10B981", "2h ago"),
            ("📝", "Physics Notes", "Done", "#6366F1", "5h ago"),
            ("❓", "Math MCQs", "15 Qs", "#F59E0B", "1d ago"),
            ("💬", "CS Help Session", "Chat", "#EC4899", "2d ago"),
        ]:
            st.markdown(f"""
            <div style='display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid #F1F5F9;'>
                <div style='width:38px;height:38px;border-radius:10px;background:{color}20;
                    display:flex;align-items:center;justify-content:center;font-size:1rem;'>{icon}</div>
                <div style='flex:1;'>
                    <div style='font-weight:500;font-size:0.875rem;'>{label}</div>
                    <div style='color:#64748B;font-size:0.75rem;'>{time}</div>
                </div>
                <span style='font-size:0.78rem;font-weight:600;color:{color};
                    background:{color}15;padding:3px 9px;border-radius:99px;'>{score}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ⚡ Quick Actions")
    qa = st.columns(6)
    actions = [
        ("💬", "AI Chat", "💬 AI Chat"),
        ("📝", "Summarize", "📝 Summarizer"),
        ("❓", "MCQ Gen", "❓ MCQ Generator"),
        ("🏆", "Quiz", "🏆 Quiz Mode"),
        ("📅", "Planner", "📅 Study Planner"),
        ("📄", "PDF", "📄 PDF Analysis"),
    ]
    for col, (icon, label, nav) in zip(qa, actions):
        with col:
            if st.button(f"{icon}\n{label}", use_container_width=True):
                st.session_state.page = nav
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# AI CHAT
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "💬 AI Chat":
    st.markdown("## 💬 AI Chat Assistant")
    st.caption("Ask anything about your subjects")

    subjects = ["General", "Biology", "Bioinformatics", "Computer Science",
                "Mathematics", "Physics", "English"]
    cols = st.columns(len(subjects))
    for col, s in zip(cols, subjects):
        with col:
            if st.button(s, key=f"s_{s}",
                         type="primary" if st.session_state.chat_subject == s else "secondary",
                         use_container_width=True):
                st.session_state.chat_subject = s

    st.markdown("---")

    if not st.session_state.chat_history:
        st.markdown("""
        <div style='background:#F8FAFC;border:1px solid #E2E8F0;border-radius:16px;
            padding:14px 18px;margin-bottom:10px;max-width:80%;'>
            Hi! I'm your AI study assistant 🎓<br>Select a subject and ask me anything!
        </div>""", unsafe_allow_html=True)

    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            st.markdown(f"""
            <div style='background:#F8FAFC;border:1px solid #E2E8F0;border-radius:16px 16px 16px 4px;
                padding:12px 16px;margin:6px 0;max-width:82%;font-size:0.9rem;line-height:1.6;'>
                🤖 {msg["content"].replace(chr(10),"<br>")}
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,#6366F1,#4F46E5);color:white;
                border-radius:16px 16px 4px 16px;padding:12px 16px;margin:6px 0;
                max-width:82%;margin-left:auto;font-size:0.9rem;'>
                {msg["content"]}
            </div>""", unsafe_allow_html=True)

    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_area("Message", height=80,
            placeholder=f"Ask a {st.session_state.chat_subject} question...",
            label_visibility="collapsed")
        c1, c2 = st.columns([3, 1])
        with c1:
            send = st.form_submit_button("Send ➤", type="primary", use_container_width=True)
        with c2:
            clear = st.form_submit_button("Clear 🗑", use_container_width=True)

    if clear:
        st.session_state.chat_history = []
        st.rerun()

    if send and user_input.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_input.strip()})
        with st.spinner("Thinking..."):
            sys = f"You are an expert {st.session_state.chat_subject} tutor. Be clear and educational. Use examples."
            msgs = [{"role": m["role"], "content": m["content"]}
                    for m in st.session_state.chat_history[-10:]]
            reply = ask_claude(msgs, sys)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# SUMMARIZER
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📝 Summarizer":
    st.markdown("## 📝 Notes Summarizer")
    st.caption("Paste your notes and get an instant AI summary")

    text = st.text_area("Paste notes here", height=200,
        placeholder="Paste textbook content, lecture notes, or any study material here...")

    c1, c2 = st.columns([2, 1])
    with c1:
        go = st.button("✨ Summarize", type="primary", use_container_width=True,
                       disabled=not text.strip())
    with c2:
        if st.button("Clear", use_container_width=True):
            st.session_state.last_summary = ""
            st.rerun()

    if go and text.strip():
        with st.spinner("Generating summary..."):
            sys = """You are an expert at summarizing academic notes. Create a clear structured summary with:
1. 📚 MAIN TOPIC
2. 🔑 KEY POINTS (bullet list)
3. 📖 IMPORTANT DEFINITIONS
4. 💡 KEY INSIGHTS
5. 📝 BRIEF SUMMARY"""
            st.session_state.last_summary = ask_claude(
                [{"role": "user", "content": f"Summarize:\n\n{text}"}], sys)

    if st.session_state.last_summary:
        st.markdown("---")
        st.markdown("#### 📋 Summary")
        c1, c2 = st.columns([4, 1])
        with c1:
            st.markdown(f"""<div style='background:white;border:1px solid #E2E8F0;
                border-radius:16px;padding:20px;line-height:1.7;font-size:0.9rem;'>
                {st.session_state.last_summary.replace(chr(10), "<br>")}
                </div>""", unsafe_allow_html=True)
        with c2:
            st.download_button("⬇ Download", st.session_state.last_summary,
                "summary.txt", "text/plain", use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# MCQ GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "❓ MCQ Generator":
    st.markdown("## ❓ MCQ Generator")
    st.caption("Generate practice questions from your notes")

    if not st.session_state.mcq_questions:
        text = st.text_area("Paste notes to generate MCQs", height=180,
            placeholder="Paste your study material here...")
        c1, c2 = st.columns([2, 1])
        with c1:
            count = st.select_slider("Number of questions", [3, 5, 8, 10, 15], value=5)
        with c2:
            go = st.button("🎯 Generate MCQs", type="primary",
                           use_container_width=True, disabled=not text.strip())

        if go and text.strip():
            with st.spinner("Generating questions..."):
                sys = f"""Generate exactly {count} MCQs. Return ONLY valid JSON array, no markdown.
Format: [{{"q":"question","options":["A","B","C","D"],"answer":0}}]
answer is index (0-3) of correct option."""
                raw = ask_claude([{"role": "user", "content": f"Generate MCQs from:\n\n{text}"}], sys)
                clean = raw.replace("```json", "").replace("```", "").strip()
                st.session_state.mcq_questions = json.loads(clean)
                st.session_state.mcq_answers = {}
                st.session_state.mcq_submitted = False
                st.rerun()
    else:
        qs = st.session_state.mcq_questions
        submitted = st.session_state.mcq_submitted
        answers = st.session_state.mcq_answers

        if st.button("← Back / New MCQs"):
            st.session_state.mcq_questions = []
            st.session_state.mcq_submitted = False
            st.rerun()

        for i, q in enumerate(qs):
            st.markdown(f"**Q{i+1}. {q['q']}**")
            for j, opt in enumerate(q["options"]):
                label = f"{chr(65+j)}. {opt}"
                if submitted:
                    if j == q["answer"]:
                        st.success(f"✓ {label}")
                    elif answers.get(i) == j:
                        st.error(f"✗ {label}")
                    else:
                        st.write(f"　{label}")
                else:
                    if st.button(label, key=f"mcq_{i}_{j}"):
                        st.session_state.mcq_answers[i] = j
                        st.rerun()
            if not submitted and answers.get(i) is not None:
                st.info(f"✔ Selected: {chr(65+answers[i])}. {q['options'][answers[i]]}")
            st.divider()

        if not submitted:
            answered = len(answers)
            if st.button(f"Submit ({answered}/{len(qs)} answered)",
                         type="primary", disabled=answered < len(qs)):
                st.session_state.mcq_submitted = True
                st.rerun()
        else:
            score = sum(1 for i, q in enumerate(qs) if answers.get(i) == q["answer"])
            pct = round(score / len(qs) * 100)
            color = "#10B981" if pct >= 60 else "#EF4444"
            emoji = "🎉" if pct >= 80 else "👍" if pct >= 60 else "📚"
            st.markdown(f"""
            <div style='text-align:center;padding:24px;background:{color}10;
                border:1px solid {color}30;border-radius:16px;'>
                <div style='font-size:2.5rem;font-weight:700;color:{color};'>{score}/{len(qs)}</div>
                <div style='font-size:1.2rem;margin-top:8px;'>{emoji} {pct}%</div>
                <div style='color:#64748B;margin-top:4px;'>
                    {"Excellent!" if pct>=80 else "Good job!" if pct>=60 else "Keep studying!"}
                </div>
            </div>""", unsafe_allow_html=True)
            if st.button("🔄 Try Again", type="primary"):
                st.session_state.mcq_questions = []
                st.session_state.mcq_submitted = False
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# QUIZ MODE
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🏆 Quiz Mode":
    st.markdown("## 🏆 Quiz Mode")
    st.caption("Test your knowledge with AI-generated quizzes")

    if st.session_state.quiz_done:
        score = st.session_state.quiz_score
        total = len(st.session_state.quiz_questions)
        pct = round(score / total * 100) if total else 0
        color = "#10B981" if pct >= 60 else "#EF4444"
        st.markdown(f"""
        <div style='text-align:center;padding:32px;background:{color}10;
            border:2px solid {color}30;border-radius:16px;'>
            <div style='font-size:3rem;font-weight:700;color:{color};'>{score}/{total}</div>
            <div style='font-size:1.4rem;margin-top:8px;'>
                {"Outstanding! 🌟" if pct>=80 else "Good work! 👍" if pct>=60 else "Keep going! 💪"}
            </div>
            <div style='color:#64748B;margin-top:4px;'>You scored {pct}%</div>
        </div>""", unsafe_allow_html=True)

        st.markdown("### 📋 Review Answers")
        for i, r in enumerate(st.session_state.quiz_results):
            icon = "✅" if r["correct"] else "❌"
            with st.expander(f"{icon} Q{i+1}: {r['q'][:70]}"):
                st.write(f"**Your answer:** {r['selected_text']}")
                st.write(f"**Correct answer:** {r['correct_text']}")
                if r.get("explanation"):
                    st.info(f"💡 {r['explanation']}")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔄 Retry", type="primary", use_container_width=True):
                st.session_state.quiz_questions = []
                st.session_state.quiz_current = 0
                st.session_state.quiz_score = 0
                st.session_state.quiz_done = False
                st.session_state.quiz_results = []
                st.rerun()
        with c2:
            if st.button("🆕 New Quiz", use_container_width=True):
                st.session_state.quiz_questions = []
                st.session_state.quiz_done = False
                st.rerun()

    elif not st.session_state.quiz_questions:
        c1, c2 = st.columns(2)
        with c1:
            subject = st.selectbox("Subject", ["Biology", "Bioinformatics", "Computer Science",
                                               "Mathematics", "Physics", "English"])
        with c2:
            difficulty = st.select_slider("Difficulty", ["Easy", "Medium", "Hard"], value="Medium")

        if st.button("🏆 Start Quiz (5 Questions)", type="primary", use_container_width=True):
            with st.spinner("Preparing quiz..."):
                sys = f"""Generate exactly 5 {difficulty} MCQs about {subject}.
Return ONLY valid JSON: [{{"q":"...","options":["A","B","C","D"],"answer":0,"explanation":"brief explanation"}}]"""
                raw = ask_claude([{"role": "user", "content": f"Create {difficulty} {subject} quiz"}], sys)
                clean = raw.replace("```json", "").replace("```", "").strip()
                st.session_state.quiz_questions = json.loads(clean)
                st.session_state.quiz_current = 0
                st.session_state.quiz_score = 0
                st.session_state.quiz_done = False
                st.session_state.quiz_results = []
                st.rerun()
    else:
        qs = st.session_state.quiz_questions
        cur = st.session_state.quiz_current
        q = qs[cur]
        pct_done = cur / len(qs) * 100

        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"**Question {cur+1} of {len(qs)}**")
        with c2:
            st.markdown(f"**Score: {st.session_state.quiz_score}/{cur}**")

        st.progress(int(pct_done))
        st.markdown(f"### Q{cur+1}. {q['q']}")

        sel_key = f"quiz_sel_{cur}"
        if sel_key not in st.session_state:
            for j, opt in enumerate(q["options"]):
                if st.button(f"{chr(65+j)}. {opt}", key=f"qopt_{cur}_{j}",
                             use_container_width=True):
                    st.session_state[sel_key] = j
                    correct = j == q["answer"]
                    if correct:
                        st.session_state.quiz_score += 1
                    st.session_state.quiz_results.append({
                        "q": q["q"],
                        "correct": correct,
                        "selected_text": q["options"][j],
                        "correct_text": q["options"][q["answer"]],
                        "explanation": q.get("explanation", ""),
                    })
                    st.rerun()
        else:
            sel = st.session_state[sel_key]
            for j, opt in enumerate(q["options"]):
                if j == q["answer"]:
                    st.success(f"✓ {chr(65+j)}. {opt}")
                elif j == sel:
                    st.error(f"✗ {chr(65+j)}. {opt}")
                else:
                    st.write(f"　{chr(65+j)}. {opt}")
            if q.get("explanation"):
                st.info(f"💡 {q['explanation']}")
            label = "Next Question →" if cur + 1 < len(qs) else "See Results 🏆"
            if st.button(label, type="primary"):
                if cur + 1 >= len(qs):
                    st.session_state.quiz_done = True
                else:
                    st.session_state.quiz_current += 1
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# STUDY PLANNER
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📅 Study Planner":
    st.markdown("## 📅 Study Planner")
    st.caption("Enter your exams and get a personalized schedule")

    subjects_list = ["Biology", "Bioinformatics", "Computer Science",
                     "Mathematics", "Physics", "English"]
    colors = ["#6366F1", "#10B981", "#F59E0B", "#EC4899", "#3B82F6", "#8B5CF6"]

    for i, row in enumerate(st.session_state.planner_rows):
        c1, c2, c3, c4 = st.columns([3, 2, 1, 0.5])
        with c1:
            opts = ["Select..."] + subjects_list
            idx = opts.index(row["subject"]) if row["subject"] in opts else 0
            s = st.selectbox("Subject", opts, index=idx, key=f"pl_s_{i}",
                             label_visibility="collapsed" if i > 0 else "visible")
            st.session_state.planner_rows[i]["subject"] = "" if s == "Select..." else s
        with c2:
            d = st.date_input("Date", key=f"pl_d_{i}",
                              label_visibility="collapsed" if i > 0 else "visible",
                              min_value=date.today())
            st.session_state.planner_rows[i]["date"] = str(d)
        with c3:
            h = st.number_input("Hrs", 1, 10, row["hours"], key=f"pl_h_{i}",
                                label_visibility="collapsed" if i > 0 else "visible")
            st.session_state.planner_rows[i]["hours"] = h
        with c4:
            if i > 0 and st.button("✕", key=f"pl_rm_{i}"):
                st.session_state.planner_rows.pop(i)
                st.rerun()

    c1, c2 = st.columns([1, 2])
    with c1:
        if st.button("+ Add Subject"):
            st.session_state.planner_rows.append({"subject": "", "date": "", "hours": 2})
            st.rerun()
    with c2:
        valid = [r for r in st.session_state.planner_rows if r["subject"] and r["date"]]
        if st.button("📅 Generate Plan", type="primary", use_container_width=True,
                     disabled=not valid):
            with st.spinner("Creating schedule..."):
                today = str(date.today())
                sys = f"""Create a study schedule. Return ONLY valid JSON:
{{"schedule":[{{"date":"YYYY-MM-DD","day":"Monday","tasks":[{{"subject":"...","topic":"...","hours":1,"priority":"high|medium|low"}}]}}],
"tips":["tip1"],"overview":"brief"}}
Plan from {today} until last exam."""
                prompt = "Study plan for:\n" + "\n".join(
                    f"- {r['subject']}: Exam {r['date']}, {r['hours']}h/day" for r in valid)
                raw = ask_claude([{"role": "user", "content": prompt}], sys, 2000)
                clean = raw.replace("```json", "").replace("```", "").strip()
                st.session_state.planner_result = json.loads(clean)
                st.rerun()

    if st.session_state.planner_result:
        plan = st.session_state.planner_result
        st.divider()
        if plan.get("overview"):
            st.info(plan["overview"])
        for tip in plan.get("tips", []):
            st.markdown(f"💡 {tip}")

        subj_color = {r["subject"]: colors[i % len(colors)]
                      for i, r in enumerate(valid) if r["subject"]}
        st.markdown("### 📆 Schedule")
        for day in plan.get("schedule", [])[:14]:
            with st.expander(f"**{day.get('day','')}** — {day.get('date','')}"):
                for task in day.get("tasks", []):
                    color = subj_color.get(task.get("subject", ""), "#6366F1")
                    pri = task.get("priority", "medium")
                    pri_color = "#EF4444" if pri=="high" else "#F59E0B" if pri=="medium" else "#10B981"
                    st.markdown(f"""
                    <div style='display:flex;align-items:center;gap:10px;padding:8px 0;
                        border-bottom:1px solid #F1F5F9;'>
                        <div style='width:10px;height:10px;border-radius:50%;
                            background:{color};flex-shrink:0;'></div>
                        <div style='flex:1;font-size:0.875rem;'>
                            <strong>{task.get("topic","")}</strong>
                            <span style='color:#64748B;'> · {task.get("subject","")} · {task.get("hours",1)}h</span>
                        </div>
                        <span style='font-size:0.72rem;font-weight:600;color:{pri_color};
                            background:{pri_color}15;padding:2px 8px;border-radius:99px;'>{pri}</span>
                    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PDF ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📄 PDF Analysis":
    st.markdown("## 📄 PDF Analysis")
    st.caption("Upload a PDF and extract key concepts and insights")

    uploaded = st.file_uploader("Upload PDF", type=["pdf"],
        help="Text-based PDFs only (not scanned images)")

    if uploaded:
        st.markdown(f"""
        <div style='background:rgba(99,102,241,0.07);border:1px solid rgba(99,102,241,0.2);
            border-radius:12px;padding:12px;display:flex;align-items:center;gap:10px;margin-bottom:12px;'>
            <span style='font-size:1.5rem;'>📄</span>
            <div>
                <div style='font-weight:600;'>{uploaded.name}</div>
                <div style='color:#64748B;font-size:0.78rem;'>{round(uploaded.size/1024, 1)} KB</div>
            </div>
        </div>""", unsafe_allow_html=True)

        if st.button("🔍 Analyze PDF", type="primary", use_container_width=True):
            with st.spinner("Reading and analyzing PDF..."):
                import base64
                b64 = base64.standard_b64encode(uploaded.read()).decode("utf-8")
                sys = """Analyze this academic document and provide:
1. 📚 MAIN TOPIC
2. 🔑 KEY CONCEPTS (list)
3. 📖 IMPORTANT DEFINITIONS
4. 💡 KEY POINTS
5. ⚠️ IMPORTANT FACTS/FORMULAS
6. 📝 SUMMARY"""
                client = get_client()
                resp = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1500,
                    system=sys,
                    messages=[{"role": "user", "content": [
                        {"type": "document", "source": {
                            "type": "base64",
                            "media_type": "application/pdf",
                            "data": b64
                        }},
                        {"type": "text", "text": "Analyze this document."}
                    ]}]
                )
                st.session_state.pdf_analysis = resp.content[0].text

    if st.session_state.pdf_analysis:
        st.divider()
        st.markdown("#### 📋 Analysis Result")
        c1, c2 = st.columns([4, 1])
        with c1:
            st.markdown(f"""
            <div style='background:white;border:1px solid #E2E8F0;border-radius:16px;
                padding:20px;line-height:1.7;font-size:0.9rem;'>
                {st.session_state.pdf_analysis.replace(chr(10), "<br>")}
            </div>""", unsafe_allow_html=True)
        with c2:
            st.download_button("⬇ Save", st.session_state.pdf_analysis,
                "analysis.txt", "text/plain", use_container_width=True)
