import streamlit as st
import google.generativeai as genai
import json

def init_gemini():
    """Initializes the Gemini model using Streamlit secrets."""
    if "GEMINI_API_KEY" in st.secrets:
        genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
        return genai.GenerativeModel("gemini-2.0-pro")
    else:
        st.warning("GEMINI_API_KEY not found in secrets. AI features disabled.")
        return None

def render_gemini_chat(page_name: str, filters: dict, metrics_summary: dict):
    """
    Renders the Gemini chat UI at the bottom of the page and handles the conversation.
    """
    st.markdown("---")
    with st.expander("Ask AI Analyst 🤖", expanded=False):
        model = init_gemini()
        if not model:
            return

        # Initialize chat history for this specific page if not exists
        history_key = f"chat_history_{page_name}"
        if history_key not in st.session_state:
            st.session_state[history_key] = []

        # Display history
        for message in st.session_state[history_key]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        user_query = st.chat_input(f"Ask AI about the metrics on the {page_name} page...")
        if user_query:
            # Add user msg to state and show
            st.session_state[history_key].append({"role": "user", "content": user_query})
            with st.chat_message("user"):
                st.markdown(user_query)

            # Build context prompt
            history_text = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in st.session_state[history_key][:-1]])
            
            prompt = f"""
            You are RetailPulse AI, a senior data analyst embedded inside an e-commerce analytics dashboard.
            You have access to the following current dashboard context:
            Page: {page_name}
            Filters Active: {json.dumps(filters)}
            Current Metrics Summary: {json.dumps(metrics_summary)}
            
            Answer the user's question concisely and precisely using the context above.
            If the question requires a number, state the number explicitly.
            If the question asks for a recommendation, provide one specific, actionable recommendation.
            Do not hallucinate data not present in the context.
            
            Conversation so far:
            {history_text}
            
            User question: {user_query}
            """

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        response = model.generate_content(prompt)
                        st.markdown(response.text)
                        st.session_state[history_key].append({"role": "assistant", "content": response.text})
                    except Exception as e:
                        st.error(f"Error communicating with AI: {e}")
