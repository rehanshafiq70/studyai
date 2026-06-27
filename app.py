import streamlit as st
import anthropic
import json
from datetime import date

st.set_page_config(page_title="StudyAI",page_icon="🎓",layout="wide")

st.markdown("""<style>
[data-testid="stSidebar"]{background:linear-gradient(180deg,#1E1B4B,#13111F)}
[data-testid="stSidebar"] *{color:rgba(255,255,255,0.85)!important}
.stButton>button{border-radius:10px!important;font-weight:600!important}
.stButton>button[kind="primary"]{background:linear-gradient(135deg,#6366F1,#4F46E5)!important;border:none!important;color:white!important}
#MainMenu,footer,header{visibility:hidden}
</style>""",unsafe_allow_html=True)

for k,v in {"logged_in":False,"username":"","page":"🏠 Dashboard","chat_history":[],
"chat_subject":"General","mcq_questions":[],"mcq_answers":{},"mcq_submitted":False,
"quiz_questions":[],"quiz_current":0,"quiz_score":0,"quiz_done":False,"quiz_results":[],
"last_summary":"","pdf_analysis":"","planner_result":None,
"planner_rows":[{"subject":"","date":"","hours":2}]}.items():
    if k not in st.session_state:st.session_state[k]=v

def get_client():
    key=st.secrets.get("ANTHROPIC_API_KEY","")
    if not key:
        st.error("API key nahi mili!");st.stop()
    return anthropic.Anthropic(api_key=key)

def ask_claude(messages,system,max_tokens=1500):
    r=get_client().messages.create(model="claude-sonnet-4-6",max_tokens=max_tokens,system=system,messages=messages)
    return r.content[0].text

if not st.session_state.logged_in:
    _,c,_=st.columns([1,1.2,1])
    with c:
        st.markdown("<div style='text-align:center;padding:30px 0'><div style='font-size:3rem'>🎓</div><h1 style='color:#1E1B4B'>StudyAI</h1><p style='color:#64748B'>AI Student Assistant</p></div>",unsafe_allow_html=True)
        t1,t2=st.tabs(["Sign In","Sign Up"])
        with t1:
            em=st.text_input("Email",key="l_em");pw=st.text_input("Password",type="password",key="l_pw")
            if st.button("Sign In 🚀",type="primary",use_container_width=True):
                if em and pw:st.session_state.logged_in=True;st.session_state.username=em.split("@")[0].title();st.rerun()
                else:st.error("Email aur password daalo")
        with t2:
            nm=st.text_input("Name",key="s_nm");em2=st.text_input("Email",key="s_em");pw2=st.text_input("Password",type="password",key="s_pw")
            if st.button("Sign Up ✨",type="primary",use_container_width=True):
                if nm and em2 and pw2:st.session_state.logged_in=True;st.session_state.username=nm.split()[0];st.rerun()
                else:st.error("Sab fields bharo")
    st.stop()

with st.sidebar:
    st.markdown(f"<div style='padding:10px 0 16px'><div style='font-size:1.1rem;font-weight:700'>🎓 StudyAI</div><div style='opacity:.5;font-size:.75rem'>AI Learning Assistant</div></div><div style='background:rgba(255,255,255,.07);border-radius:10px;padding:10px;margin-bottom:14px'>👤 <b>{st.session_state.username}</b></div>",unsafe_allow_html=True)
    pages=["🏠 Dashboard","💬 AI Chat","📝 Summarizer","❓ MCQ Generator","🏆 Quiz Mode","📅 Study Planner","📄 PDF Analysis"]
    page=st.radio("Nav",pages,index=pages.index(st.session_state.page),label_visibility="collapsed")
    st.session_state.page=page
    st.divider()
    if st.button("⎋ Sign Out",use_container_width=True):
        [st.session_state.pop(k) for k in list(st.session_state.keys())];st.rerun()

if page=="🏠 Dashboard":
    st.markdown(f"## Welcome, {st.session_state.username} 👋")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("💬 Chats","12","+3");c2.metric("📝 Summaries","8","+1")
    c3.metric("🏆 Quizzes","5","+2");c4.metric("📄 PDFs","3","all time")
    st.markdown("---")
    l,r=st.columns(2)
    with l:
        st.markdown("### 📊 Progress")
        for s,p,c in [("Biology",75,"#10B981"),("Mathematics",60,"#6366F1"),("CS",90,"#F59E0B"),("Physics",45,"#EC4899")]:
            st.markdown(f"<div style='display:flex;justify-content:space-between;font-size:.85rem'><span>{s}</span><span style='color:#64748B'>{p}%</span></div><div style='background:#E2E8F0;border-radius:99px;height:7px;margin-bottom:10px'><div style='width:{p}%;background:{c};height:7px;border-radius:99px'></div></div>",unsafe_allow_html=True)
    with r:
        st.markdown("### ⚡ Quick Actions")
        for icon,label,nav in [("💬","AI Chat","💬 AI Chat"),("📝","Summarize","📝 Summarizer"),("❓","MCQs","❓ MCQ Generator"),("🏆","Quiz","🏆 Quiz Mode"),("📅","Planner","📅 Study Planner"),("📄","PDF","📄 PDF Analysis")]:
            if st.button(f"{icon} {label}",use_container_width=True):st.session_state.page=nav;st.rerun()

elif page=="💬 AI Chat":
    st.markdown("## 💬 AI Chat")
    subjs=["General","Biology","Bioinformatics","Computer Science","Mathematics","Physics","English"]
    cols=st.columns(len(subjs))
    for col,s in zip(cols,subjs):
        with col:
            if st.button(s,key=f"sb_{s}",type="primary" if st.session_state.chat_subject==s else "secondary",use_container_width=True):
                st.session_state.chat_subject=s
    st.markdown("---")
    if not st.session_state.chat_history:
        st.info("Hi! I'm your AI study assistant 🎓 Ask me anything!")
    for m in st.session_state.chat_history:
        with st.chat_message("assistant" if m["role"]=="assistant" else "user"):
            st.write(m["content"])
    with st.form("cf",clear_on_submit=True):
        inp=st.text_area("Question",height=80,label_visibility="collapsed",placeholder=f"Ask a {st.session_state.chat_subject} question...")
        c1,c2=st.columns([3,1])
        with c1:send=st.form_submit_button("Send ➤",type="primary",use_container_width=True)
        with c2:clr=st.form_submit_button("Clear",use_container_width=True)
    if clr:st.session_state.chat_history=[];st.rerun()
    if send and inp.strip():
        st.session_state.chat_history.append({"role":"user","content":inp.strip()})
        with st.spinner("Thinking..."):
            reply=ask_claude([{"role":m["role"],"content":m["content"]} for m in st.session_state.chat_history[-10:]],f"You are an expert {st.session_state.chat_subject} tutor. Be clear and educational.")
        st.session_state.chat_history.append({"role":"assistant","content":reply});st.rerun()

elif page=="📝 Summarizer":
    st.markdown("## 📝 Summarizer")
    txt=st.text_area("Paste notes",height=200,placeholder="Paste your notes here...")
    c1,c2=st.columns([2,1])
    with c1:go=st.button("✨ Summarize",type="primary",use_container_width=True,disabled=not txt.strip())
    with c2:
        if st.button("Clear",use_container_width=True):st.session_state.last_summary="";st.rerun()
    if go and txt.strip():
        with st.spinner("Summarizing..."):
            st.session_state.last_summary=ask_claude([{"role":"user","content":f"Summarize:\n\n{txt}"}],"Summarize academic notes with: 1)Main Topic 2)Key Points 3)Definitions 4)Insights 5)Summary")
    if st.session_state.last_summary:
        st.markdown("---");st.markdown("#### Summary")
        st.markdown(f"<div style='background:white;border:1px solid #E2E8F0;border-radius:12px;padding:20px;line-height:1.7'>{st.session_state.last_summary.replace(chr(10),'<br>')}</div>",unsafe_allow_html=True)
        st.download_button("⬇ Download",st.session_state.last_summary,"summary.txt","text/plain")

elif page=="❓ MCQ Generator":
    st.markdown("## ❓ MCQ Generator")
    if not st.session_state.mcq_questions:
        txt=st.text_area("Paste notes",height=180,placeholder="Paste study material...")
        cnt=st.select_slider("Questions",[3,5,8,10,15],value=5)
        if st.button("🎯 Generate",type="primary",disabled=not txt.strip()):
            with st.spinner("Generating..."):
                raw=ask_claude([{"role":"user","content":f"MCQs from:\n\n{txt}"}],f"Generate {cnt} MCQs. ONLY JSON array: [{{\"q\":\"...\",\"options\":[\"A\",\"B\",\"C\",\"D\"],\"answer\":0}}]")
                st.session_state.mcq_questions=json.loads(raw.replace("```json","").replace("```","").strip())
                st.session_state.mcq_answers={};st.session_state.mcq_submitted=False;st.rerun()
    else:
        qs=st.session_state.mcq_questions;sub=st.session_state.mcq_submitted;ans=st.session_state.mcq_answers
        if st.button("← Back"):st.session_state.mcq_questions=[];st.rerun()
        for i,q in enumerate(qs):
            st.markdown(f"**Q{i+1}. {q['q']}**")
            for j,opt in enumerate(q["options"]):
                lb=f"{chr(65+j)}. {opt}"
                if sub:
                    if j==q["answer"]:st.success(f"✓ {lb}")
                    elif ans.get(i)==j:st.error(f"✗ {lb}")
                    else:st.write(f"  {lb}")
                else:
                    if st.button(lb,key=f"m{i}{j}"):st.session_state.mcq_answers[i]=j;st.rerun()
            if not sub and ans.get(i) is not None:st.info(f"Selected: {chr(65+ans[i])}. {q['options'][ans[i]]}")
            st.divider()
        if not sub:
            if st.button(f"Submit ({len(ans)}/{len(qs)})",type="primary",disabled=len(ans)<len(qs)):
                st.session_state.mcq_submitted=True;st.rerun()
        else:
            sc=sum(1 for i,q in enumerate(qs) if ans.get(i)==q["answer"]);pct=round(sc/len(qs)*100)
            col="#10B981" if pct>=60 else "#EF4444"
            st.markdown(f"<div style='text-align:center;padding:24px;background:{col}10;border:1px solid {col}30;border-radius:16px'><div style='font-size:2.5rem;font-weight:700;color:{col}'>{sc}/{len(qs)}</div><div style='font-size:1.1rem'>{'🎉 Excellent!' if pct>=80 else '👍 Good!' if pct>=60 else '📚 Keep studying!'} {pct}%</div></div>",unsafe_allow_html=True)
            if st.button("🔄 Try Again",type="primary"):st.session_state.mcq_questions=[];st.session_state.mcq_submitted=False;st.rerun()

elif page=="🏆 Quiz Mode":
    st.markdown("## 🏆 Quiz Mode")
    if st.session_state.quiz_done:
        sc=st.session_state.quiz_score;tot=len(st.session_state.quiz_questions);pct=round(sc/tot*100) if tot else 0
        col="#10B981" if pct>=60 else "#EF4444"
        st.markdown(f"<div style='text-align:center;padding:32px;background:{col}10;border:2px solid {col}30;border-radius:16px'><div style='font-size:3rem;font-weight:700;color:{col}'>{sc}/{tot}</div><div style='font-size:1.3rem'>{'🌟 Outstanding!' if pct>=80 else '👍 Good work!' if pct>=60 else '💪 Keep going!'}</div><div style='color:#64748B'>{pct}%</div></div>",unsafe_allow_html=True)
        st.markdown("### Review")
        for i,r in enumerate(st.session_state.quiz_results):
            with st.expander(f"{'✅' if r['correct'] else '❌'} Q{i+1}: {r['q'][:60]}"):
                st.write(f"Your: {r['selected_text']}");st.write(f"Correct: {r['correct_text']}")
                if r.get("explanation"):st.info(f"💡 {r['explanation']}")
        c1,c2=st.columns(2)
        with c1:
            if st.button("🔄 Retry",type="primary",use_container_width=True):
                st.session_state.quiz_questions=[];st.session_state.quiz_current=0;st.session_state.quiz_score=0;st.session_state.quiz_done=False;st.session_state.quiz_results=[];st.rerun()
        with c2:
            if st.button("🆕 New",use_container_width=True):st.session_state.quiz_questions=[];st.session_state.quiz_done=False;st.rerun()
    elif not st.session_state.quiz_questions:
        c1,c2=st.columns(2)
        with c1:subj=st.selectbox("Subject",["Biology","Bioinformatics","Computer Science","Mathematics","Physics","English"])
        with c2:diff=st.select_slider("Difficulty",["Easy","Medium","Hard"],value="Medium")
        if st.button("🏆 Start Quiz",type="primary",use_container_width=True):
            with st.spinner("Preparing..."):
                raw=ask_claude([{"role":"user","content":f"{diff} {subj} quiz"}],f"Generate 5 {diff} {subj} MCQs. ONLY JSON: [{{\"q\":\"...\",\"options\":[\"A\",\"B\",\"C\",\"D\"],\"answer\":0,\"explanation\":\"...\"}}]")
                st.session_state.quiz_questions=json.loads(raw.replace("```json","").replace("```","").strip())
                st.session_state.quiz_current=0;st.session_state.quiz_score=0;st.session_state.quiz_done=False;st.session_state.quiz_results=[];st.rerun()
    else:
        qs=st.session_state.quiz_questions;cur=st.session_state.quiz_current;q=qs[cur]
        st.progress(int(cur/len(qs)*100))
        st.markdown(f"**{cur+1}/{len(qs)}** &nbsp; Score: **{st.session_state.quiz_score}**")
        st.markdown(f"### {q['q']}")
        sk=f"qs_{cur}"
        if sk not in st.session_state:
            for j,opt in enumerate(q["options"]):
                if st.button(f"{chr(65+j)}. {opt}",key=f"qo{cur}{j}",use_container_width=True):
                    st.session_state[sk]=j
                    if j==q["answer"]:st.session_state.quiz_score+=1
                    st.session_state.quiz_results.append({"q":q["q"],"correct":j==q["answer"],"selected_text":q["options"][j],"correct_text":q["options"][q["answer"]],"explanation":q.get("explanation","")});st.rerun()
        else:
            sel=st.session_state[sk]
            for j,opt in enumerate(q["options"]):
                if j==q["answer"]:st.success(f"✓ {chr(65+j)}. {opt}")
                elif j==sel:st.error(f"✗ {chr(65+j)}. {opt}")
                else:st.write(f"  {chr(65+j)}. {opt}")
            if q.get("explanation"):st.info(f"💡 {q['explanation']}")
            if st.button("Next →" if cur+1<len(qs) else "Results 🏆",type="primary"):
                if cur+1>=len(qs):st.session_state.quiz_done=True
                else:st.session_state.quiz_current+=1
                st.rerun()

elif page=="📅 Study Planner":
    st.markdown("## 📅 Study Planner")
    sl=["Biology","Bioinformatics","Computer Science","Mathematics","Physics","English"]
    for i,row in enumerate(st.session_state.planner_rows):
        c1,c2,c3,c4=st.columns([3,2,1,.5])
        with c1:
            opts=["Select..."]+sl;idx=opts.index(row["subject"]) if row["subject"] in opts else 0
            s=st.selectbox("Subj",opts,index=idx,key=f"ps{i}",label_visibility="collapsed" if i>0 else "visible")
            st.session_state.planner_rows[i]["subject"]="" if s=="Select..." else s
        with c2:
            d=st.date_input("Date",key=f"pd{i}",label_visibility="collapsed" if i>0 else "visible",min_value=date.today())
            st.session_state.planner_rows[i]["date"]=str(d)
        with c3:
            h=st.number_input("Hrs",1,10,row["hours"],key=f"ph{i}",label_visibility="collapsed" if i>0 else "visible")
            st.session_state.planner_rows[i]["hours"]=h
        with c4:
            if i>0 and st.button("✕",key=f"pr{i}"):st.session_state.planner_rows.pop(i);st.rerun()
    c1,c2=st.columns([1,2])
    with c1:
        if st.button("+ Add"):st.session_state.planner_rows.append({"subject":"","date":"","hours":2});st.rerun()
    with c2:
        vl=[r for r in st.session_state.planner_rows if r["subject"] and r["date"]]
        if st.button("📅 Generate Plan",type="primary",use_container_width=True,disabled=not vl):
            with st.spinner("Planning..."):
                raw=ask_claude([{"role":"user","content":"Plan:\n"+"\n".join(f"- {r['subject']}: Exam {r['date']}, {r['hours']}h/day" for r in vl)}],f"Study schedule from {date.today()}. ONLY JSON: {{\"schedule\":[{{\"date\":\"YYYY-MM-DD\",\"day\":\"Mon\",\"tasks\":[{{\"subject\":\"x\",\"topic\":\"x\",\"hours\":1,\"priority\":\"high\"}}]}}],\"tips\":[\"tip\"],\"overview\":\"brief\"}}",2000)
                st.session_state.planner_result=json.loads(raw.replace("```json","").replace("```","").strip());st.rerun()
    if st.session_state.planner_result:
        plan=st.session_state.planner_result
        st.divider()
        if plan.get("overview"):st.info(plan["overview"])
        for tip in plan.get("tips",[]):st.markdown(f"💡 {tip}")
        for day in plan.get("schedule",[])[:14]:
            with st.expander(f"**{day.get('day','')}** — {day.get('date','')}"):
                for t in day.get("tasks",[]):
                    pc="#EF4444" if t.get("priority")=="high" else "#F59E0B" if t.get("priority")=="medium" else "#10B981"
                    st.markdown(f"<div style='padding:6px 0;border-bottom:1px solid #F1F5F9;font-size:.875rem'><b>{t.get('topic','')}</b> · {t.get('subject','')} · {t.get('hours',1)}h <span style='color:{pc};float:right'>{t.get('priority','')}</span></div>",unsafe_allow_html=True)

elif page=="📄 PDF Analysis":
    st.markdown("## 📄 PDF Analysis")
    up=st.file_uploader("Upload PDF",type=["pdf"])
    if up:
        st.info(f"📄 {up.name} ({round(up.size/1024,1)} KB)")
        if st.button("🔍 Analyze",type="primary",use_container_width=True):
            with st.spinner("Analyzing..."):
                import base64
                b64=base64.standard_b64encode(up.read()).decode()
                resp=get_client().messages.create(model="claude-sonnet-4-6",max_tokens=1500,system="Extract: 1)Main Topic 2)Key Concepts 3)Definitions 4)Key Points 5)Important Facts 6)Summary",messages=[{"role":"user","content":[{"type":"document","source":{"type":"base64","media_type":"application/pdf","data":b64}},{"type":"text","text":"Analyze."}]}])
                st.session_state.pdf_analysis=resp.content[0].text
    if st.session_state.pdf_analysis:
        st.divider()
        st.markdown(f"<div style='background:white;border:1px solid #E2E8F0;border-radius:12px;padding:20px;line-height:1.7'>{st.session_state.pdf_analysis.replace(chr(10),'<br>')}</div>",unsafe_allow_html=True)
        st.download_button("⬇ Save",st.session_state.pdf_analysis,"analysis.txt","text/plain")
