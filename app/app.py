import streamlit as st


home_page = st.Page("home_page.py", title="Sabe Jogar? - Home" )
chat_page = st.Page("chat_page.py", title="Sabe Jogar? - Chat")

pg = st.navigation([home_page, chat_page], position="hidden")
pg.run()
