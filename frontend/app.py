import streamlit as st
import requests
import uuid
import plotly.graph_objects as go

st.set_page_config(
    page_title="Retail AI Assistant",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# 🎨 HEADER
# =========================

st.markdown("""
# 🛒 Retail AI Assistant  
AI-powered Retail Intelligence Dashboard
""")

# =========================
# 🧠 SESSION INIT
# =========================

if "sessions" not in st.session_state:
    st.session_state.sessions = {}

if "current_session" not in st.session_state:
    sid = str(uuid.uuid4())
    st.session_state.current_session = sid
    st.session_state.sessions[sid] = {
        "messages": [],
        "title": "New Chat"
    }

# =========================
# 📌 SIDEBAR (IMPROVED)
# =========================

with st.sidebar:
    st.markdown("## 💬 Chat History")

    if st.button("➕ New Chat", use_container_width=True):
        sid = str(uuid.uuid4())
        st.session_state.current_session = sid
        st.session_state.sessions[sid] = {
            "messages": [],
            "title": "New Chat"
        }
        st.rerun()

    st.markdown("---")

    for sid in list(st.session_state.sessions.keys()):
        chat = st.session_state.sessions[sid]
        is_active = sid == st.session_state.current_session

        label = f"🟢 {chat['title']}" if is_active else chat["title"]

        col1, col2 = st.columns([5, 1])

        with col1:
            if st.button(label, key=f"chat_{sid}", use_container_width=True):
                st.session_state.current_session = sid
                st.rerun()

        with col2:
            if st.button("✕", key=f"del_{sid}"):
                del st.session_state.sessions[sid]

                if not st.session_state.sessions:
                    new_sid = str(uuid.uuid4())
                    st.session_state.sessions[new_sid] = {
                        "messages": [],
                        "title": "New Chat"
                    }
                    st.session_state.current_session = new_sid
                else:
                    st.session_state.current_session = list(
                        st.session_state.sessions.keys()
                    )[0]

                st.rerun()

# =========================
# 📑 TABS
# =========================

tab_chat, tab_insight, tab_compare = st.tabs(
    ["💬 Chat Assistant", "📊 Insights", "🔍 Compare Reports"]
)

# =========================
# 💬 CHAT TAB (FIXED UX)
# =========================

with tab_chat:
    st.markdown("### 📂 Upload Document")

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        key="chat_upload"
    )

    if uploaded_file and st.button("📤 Process Document"):
        with st.spinner("Processing document..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
            res = requests.post("http://localhost:8000/upload-pdf", files=files)

            try:
                st.success(res.json()["message"])
            except:
                st.error("Upload failed")

    st.markdown("---")

    session = st.session_state.sessions[
        st.session_state.current_session
    ]
    messages = session["messages"]

    # Display chat
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Input (fixed bottom)
    query = st.chat_input("Ask anything about your retail data...")

    if query:
        messages.append({"role": "user", "content": query})

        if session["title"] == "New Chat":
            session["title"] = query[:40] + "..."

        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):

                res = requests.get(
                    "http://localhost:8000/query",
                    params={"q": query}
                )

                try:
                    data = res.json()
                    answer = data.get("report", "No response")
                except:
                    answer = "⚠️ Backend error"

                placeholder = st.empty()
                streamed = ""

                for ch in answer:
                    streamed += ch
                    placeholder.markdown(streamed)

        messages.append({"role": "assistant", "content": answer})
        st.rerun()

    # Download
    if messages:
        last_answer = next(
            (m["content"] for m in reversed(messages)
             if m["role"] == "assistant"),
            ""
        )

        if last_answer:
            st.download_button(
                "📥 Download Response",
                data=last_answer,
                file_name="Retail_AI_Report.txt",
                use_container_width=True
            )

# =========================
# 📊 INSIGHTS TAB
# =========================

with tab_insight:
    st.markdown("### 📊 Business Insights")

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        key="insight_upload"
    )

    if uploaded_file and st.button("🚀 Generate Insights"):
        with st.spinner("Analyzing..."):

            files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
            requests.post("http://localhost:8000/upload-pdf", files=files)

            res = requests.get(
                "http://localhost:8000/query",
                params={"q": "Analyze and give business insights"}
            )

            try:
                st.success("Insights Generated")
                st.markdown(res.json().get("report", "No insights"))
            except:
                st.error("Failed")

# =========================
# 🔍 COMPARE TAB
# =========================

with tab_compare:
    st.markdown("### 🔍 Compare Retail Reports")

    col1, col2 = st.columns(2)

    with col1:
        file1 = st.file_uploader("First PDF", type=["pdf"], key="cmp1")

    with col2:
        file2 = st.file_uploader("Second PDF", type=["pdf"], key="cmp2")

    if file1 and file2 and st.button("📊 Run Comparison"):

        with st.spinner("Analyzing..."):

            files = {
                "file1": (file1.name, file1.getvalue()),
                "file2": (file2.name, file2.getvalue())
            }

            res = requests.post(
                "http://localhost:8000/compare-pdf",
                files=files
            )

            try:
                data = res.json()

                m1 = data.get("metrics", {}).get("file1", {})
                m2 = data.get("metrics", {}).get("file2", {})

                st.markdown("## 📈 Metrics")

                c1, c2, c3, c4 = st.columns(4)

                c1.metric("Revenue 1", m1.get("revenue", "0"))
                c2.metric("Revenue 2", m2.get("revenue", "0"))
                c3.metric("Orders 1", m1.get("orders", "0"))
                c4.metric("Orders 2", m2.get("orders", "0"))

                def safe_int(v):
                    try:
                        return int(str(v).replace(",", ""))
                    except:
                        return 0

                rev1 = safe_int(m1.get("revenue"))
                rev2 = safe_int(m2.get("revenue"))
                ord1 = safe_int(m1.get("orders"))
                ord2 = safe_int(m2.get("orders"))

                fig = go.Figure()

                fig.add_trace(go.Bar(x=["File1", "File2"], y=[rev1, rev2], name="Revenue"))
                fig.add_trace(go.Bar(x=["File1", "File2"], y=[ord1, ord2], name="Orders"))

                fig.update_layout(title="Comparison Dashboard", barmode="group")

                st.plotly_chart(fig, use_container_width=True)

                st.markdown("## 🤖 AI Analysis")
                st.write(data.get("result", "No analysis"))

            except:
                st.error("Comparison failed")
                st.write(res.text)
