import os
import json
import pandas as pd
import streamlit as st

from openrouter import OpenRouter
from metrics import *
from app import *

from dotenv import load_dotenv

def build_data_context(df: pd.DataFrame) -> dict[str, object]:
  receita_mensal = receita_por_mes(df).to_dict(orient='records')
  return {
    'pedidos_concluidos': len(pedidos_concluidos(df)),
    'receita_total': float(receita_total(df)),
    'total_pedidos': total_pedidos(df),
    'produtos_vendidos': produtos_vendidos(df),
    'clientes_unicos': clientes_unicos(df),
    'ticket_medio': float(ticket_medio(df)),
    'taxa_cancelamento': taxa_cancelamento(df),
    'receita_mensal': receita_mensal,
    'receita_media_por_cliente': float(receita_media_por_cliente(df)),
    'produto_mais_vendido': produto_mais_vendido(df),
    'produto_menos_vendido': produto_menos_vendido(df),
  }

def build_prompt(pergunta: str, data_context: dict[str, object]) -> str:  
  data = json.dumps(data_context, ensure_ascii=False, default=_json_default)
  return f"""
  Você é um especialista em análise de dados de uma empresa de ecommerce.
  Você receberá uma pergunta e um contexto de dados.
  Você deve analisar o contexto de dados e responder a pergunta.
  A pergunta é:
  {pergunta}
  Os dados contextuais são os seguintes:
  {data}
  Responda de forma clara e objetiva, utilizando markdown para formatar a resposta.
  """

def ask_openrouter(pergunta: str, df: pd.DataFrame) -> str:
  # Carregar variáveis do arquivo .env
  _ = load_dotenv()
  # Recuperar chave da API
  OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
  if not OPENROUTER_API_KEY:
    return 'Defina OPENROUTER_API_KEY para conversar com os dados.'
    # Recuperar modelo
  OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")
  if not OPENROUTER_MODEL:
    return 'Defina OPENROUTER_MODEL para conversar com os dados.'

  try:
    with OpenRouter(api_key=OPENROUTER_API_KEY) as client:
      response = client.chat.send(
        model=OPENROUTER_MODEL,
        messages=[
          {
            'role': 'user',
            'content': build_prompt(pergunta, build_data_context(df)),
          }
        ]
      )
    content = response.choices[0].message.content
    if isinstance(content, str):
      return content
    return 'O modelo não retornou uma resposta válida, Tente novamente.'
  except Exception as exc:
    print(exc)
    return 'Não foi Possivel conectar ao OpenRouter. Tente novamente.'

def _json_default(value: object) -> str:
    if hasattr(value, "item"):
        return value.item()
    return str(value)

def data_chat():
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p { font-size: 1.15rem; line-height: 1.7; }
        [data-testid="stChatInput"] textarea { font-size: 1.1rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados no painel.")

    messages = st.session_state.setdefault("data_chat_messages", [])

    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.write(message["content"])

    if pergunta := st.chat_input("Faça uma pergunta sobre os dados", submit_mode="disable"):
        messages.append({"role": "user", "content": pergunta})

        with st.chat_message("user"):
            st.write(pergunta)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                resposta = ask_openrouter(pergunta, load_data())
            st.write(resposta)
        messages.append({'role': 'assistant', 'content': resposta, 'avatar': ':material/robot_2:'})