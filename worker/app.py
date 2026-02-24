import streamlit as st
import pandas as pd
import os
import time
from sqlalchemy import create_engine

st.set_page_config(layout="wide")
st.title("🖥️ Monitoramento do Worker (IDP Demo)")

# Conecta no Banco
DB_URL = os.getenv("DATABASE_URL")
engine = create_engine(DB_URL)

st.markdown("""
Esta tela simula o usuário final. Enquanto você olha, o **Worker** está rodando no background coletando dados e gerando arquivos.
""")

col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Dados em Tempo Real (Postgres)")
    st.caption("O Worker insere dados aqui a cada 3s")
    
    if st.button("Atualizar Tabela"):
        try:
            df = pd.read_sql("SELECT * FROM sensores ORDER BY id DESC LIMIT 10", engine)
            st.dataframe(df)
        except Exception as e:
            st.warning("Aguardando Worker criar tabela...")
            st.error(e)

with col2:
    st.subheader("📁 Arquivos de IA (Volume Compartilhado)")
    st.caption("O Worker gera um arquivo aqui a cada 15s")
    
    file_path = "/app/models/status_ia.txt"
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            st.success(f.read())
            st.info("O App conseguiu ler o arquivo gerado pelo Worker!")
    else:
        st.info("Aguardando Worker gerar arquivo...")

# Auto-refresh simples para demonstração
time.sleep(1)