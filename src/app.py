
import streamlit as st
import re
from main_workflow import compiled

st.set_page_config(page_title="Vacation Planner AI", page_icon="🌍")
st.title("🌴 Vacation Planner Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "retry_count" not in st.session_state:
    st.session_state.retry_count = 0

def extract_budget(text):
    match = re.search(r'(\$?)(\d{2,6})', text)
    return int(match.group(2)) if match else 1000  # default if not found

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Where do you want to go, and what's your budget?")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Planning your trip..."):
            budget = extract_budget(user_input)
            result = compiled.invoke({
                "input": user_input,
                "budget": budget,
                "retry_count": st.session_state.retry_count
            })

            reply = result.get("output") or result.get("message", "Something went wrong.")
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})

            if not result.get("confirmed"):
                st.session_state.retry_count += 1
