import streamlit as st
from app import run_agent, SYSTEM_PROMPT

st.set_page_config(page_title="AI Assistant - Weather & Currency", page_icon="🤖", layout="centered")

# ---------- SIDEBAR ----------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4712/4712109.png", width=80)
    st.title("🤖 Multi-Tool AI")
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.write("This AI agent can check live weather for any city and convert currencies using real-time exchange rates.")
    st.markdown("---")
    st.markdown("### 💡 Example Queries")
    st.markdown("**🌦️ Weather**")
    st.code("What's the weather in Hyderabad?")
    st.code("Weather in London")
    st.markdown("**💱 Currency**")
    st.code("Convert 100 USD to INR")
    st.code("Convert 50 EUR to GBP")
    st.code("Convert 200 JPY to USD")
    st.markdown("---")
    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.rerun()
    st.markdown("---")
    st.caption("Built with ❤️ using Groq + Streamlit")

# ---------- HEADER ----------
st.markdown(
    """
    <div style="text-align:center; padding: 10px 0;">
        <h1>🤖 AI Assistant — Weather & Currency</h1>
        <p style="color:gray;">Ask me about weather or currency conversion, e.g. <i>'Weather in Hyderabad'</i> or <i>'Convert 100 USD to INR'</i></p>
    </div>
    """,
    unsafe_allow_html=True
)

# ---------- SESSION STATE ----------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------- DISPLAY CHAT HISTORY ----------
for entry in st.session_state.chat_history:
    with st.chat_message(entry["role"]):
        st.markdown(entry["content"])

# ---------- USER INPUT ----------
query = st.chat_input("Ask about weather or currency (e.g. Convert 50 EUR to GBP)")

if query:
    with st.chat_message("user"):
        st.markdown(query)
    st.session_state.chat_history.append({"role": "user", "content": query})

    # ---------- LOADING ANIMATION ----------
    with st.chat_message("assistant"):
        placeholder = st.empty()
        placeholder.markdown(
            """
            <div style="display:flex; align-items:center; gap:8px;">
                <img src="https://media.giphy.com/media/3oEjI6SIIHBdRxXI40/giphy.gif" width="40">
                <span style="color:gray;">Thinking and fetching data...</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        final_output, steps_log, st.session_state.messages = run_agent(
            query, st.session_state.messages
        )

        placeholder.empty()

        with st.expander("🧠 Agent reasoning"):
            for step in steps_log:
                if step.get("step") == "plan":
                    st.write(f"🧠 Plan: {step.get('content')}")
                elif step.get("step") == "action":
                    st.write(f"🛠️ Action: {step.get('function')} → input: {step.get('input')}")
                elif step.get("step") == "observe":
                    st.write(f"👁️ Observation: {step.get('output')}")

        st.markdown(final_output)

    st.session_state.chat_history.append({"role": "assistant", "content": final_output})

# ---------- FOOTER ----------
st.markdown(
    """
    <hr>
    <div style="text-align:center; color:gray; font-size:13px; padding: 10px 0;">
        © 2026 AI Assistant • Weather (wttr.in) + Currency (ExchangeRate API) • Powered by Groq
    </div>
    """,
    unsafe_allow_html=True
)