from app import (app)
from llm import (data_chat)
import streamlit as st

st.set_page_config(
    page_title='DataPilot',
    page_icon=':material/analytics:',
    layout='wide',
)

pg = st.navigation([
    st.Page(app, title="Painel", icon=":material/space_dashboard:", default=True),
    st.Page(data_chat, title="Converse com os dados", icon=":material/forum:"),
])
pg.run()