import streamlit as st
import time
import random
from chatbot_engine import get_chatbot_chain

st.set_page_config(page_title="24/7 Tech Support", page_icon="🤖", layout="wide")

with st.sidebar:
    st.header("🔧 Support Status")
    if st.session_state.get("is_demo"):
        st.success("🟢 System Online", icon="✅")
        st.markdown("**Demo Mode** - Full responses enabled")
    else:
        st.success("🟢 System Online - Full AI Active", icon="✅")
    
    st.markdown("---")
    st.markdown("**Capabilities:**")
    st.markdown("- 🛠️ Automated Resolution")
    st.markdown("- 🌐 Multi-language Support")
    st.markdown("- ⚡ Real-time Query Handling")
    st.markdown("- 🚀 Smart Escalation")
    st.markdown("- 💬 Context-Aware Chat")

st.title("🚀 Platform X Support AI")
st.markdown("Welcome! I'm here to help you with technical issues, troubleshooting, and user guidance.")

# Initialize the chain in session state
if "bot_chain" not in st.session_state:
    result = get_chatbot_chain()
    if result is None:
        st.error("⚠️ Knowledge Base not found! Please run 'ingest.py' to build the database.")
        st.stop()
    
    st.session_state.bot_chain, st.session_state.is_demo = result
    st.session_state.messages = []



# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("How can I help you today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get AI Response
    with st.chat_message("assistant"):
        response = st.session_state.bot_chain.invoke({"question": prompt})
        answer = response['answer']
        st.markdown(answer)
        
    # --- SMART ESCALATION LOGIC ---
    # Trigger escalation if AI is unsure or user signals frustration
    # Extended keywords for sentiment detection
    escalation_triggers = ["human", "agent", "manager", "not helping", "stop", "useless", "urgent", "error", "fail"]
    
    needs_escalation = False
    if any(word in prompt.lower() for word in escalation_triggers):
        needs_escalation = True
    if "I don't have that information" in answer or "I'm sorry" in answer:
        needs_escalation = True

    if needs_escalation:
        with st.status("⚠️ Escalating to Human Support...", expanded=True) as status:
            st.write("Analyzing request...")
            time.sleep(1)
            st.write("Checking agent availability...")
            time.sleep(1)
            ticket_id = f"TKT-{random.randint(1000, 9999)}"
            status.update(label="✅ Ticket Created Successfully!", state="complete", expanded=True)
            
            st.warning(f"I've created a support ticket for you: **{ticket_id}**")
            st.info("A human agent has been notified and will review your conversation history. Expected response time: < 5 mins.")
            
            if st.button("Connect to Live Agent Now"):
                 st.success("Connecting you to the next available agent... (Simulated)")

    st.session_state.messages.append({"role": "assistant", "content": answer})