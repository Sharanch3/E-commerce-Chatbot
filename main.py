from pathlib import Path
import streamlit as st
from router import router
from faq import ingest_data, faq_chain
from sql import sql_chain



FAQS_PATH = Path(__file__).parent / "resources/faq_data.csv"

ingest_data(path= FAQS_PATH)


def ask(query):

    route = router(query).name

    if route == "faq":
        return faq_chain(query= query)
    
    elif route == "sql":
        return sql_chain(query)

    else:
        return f"Route {route} not implemented yet."



st.set_page_config(
    page_title="E-commerce chatbot",
    page_icon="🤖",
    layout="centered"
)
st.title("🤖 E-commerce chatbot")




if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []


for messages in st.session_state["chat_history"]:
    with st.chat_message(messages['role']):
        st.markdown(messages['content'])



user_input = st.chat_input(placeholder="Ask anything...")


if user_input:

    st.session_state["chat_history"].append({'role':'user', 'content': user_input})
    with st.chat_message('user'):
        st.markdown(user_input)


    response = ask(query= user_input)
    with st.chat_message('assistant'):
        st.markdown(response)
        
    st.session_state["chat_history"].append({'role':'assistant', 'content': response})

    



