import streamlit as st
import os
import sys
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from engine import executar_ocr, extrair_entidades_juridicas, gerar_minuta_word, salvar_compliance
from database import listar_todos, criar_tabelas

# --- INICIALIZAÇÃO ---
st.set_page_config(page_title="IDP Jurídico", page_icon="⚖️", layout="wide")
criar_tabelas() # <--- Garante que o banco existe

st.title("⚖️ Sistema de Processamento Inteligente de Documentos (IDP)")

# --- UPLOAD ---
st.sidebar.header("Upload")
arquivo_upload = st.sidebar.file_uploader("Carregue seu PDF", type=["pdf"])

if arquivo_upload is not None:
    # Caminho absoluto dentro do container
    pasta_temp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "temp")
    os.makedirs(pasta_temp, exist_ok=True)
    caminho_pdf = os.path.join(pasta_temp, "temp_upload.pdf")
    
    with open(caminho_pdf, "wb") as f:
        f.write(arquivo_upload.getbuffer())
    
    st.sidebar.success("Arquivo carregado!")
    
    if st.sidebar.button("🔍 Iniciar Análise"):
        with st.spinner('Processando...'):
            
            # 1. OCR
            texto = executar_ocr(caminho_pdf)
            
            if texto and "ERRO TÉCNICO" not in texto:
                # 2. IA e Extração
                dados = extrair_entidades_juridicas(texto)
                
                # 3. Gerar arquivos
                pasta_assets = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
                template = os.path.join(pasta_assets, "template_juridico.docx")
                
                gerar_minuta_word(dados, template)
                salvar_compliance(dados) # Salva no banco e log
                
                # 4. Exibir Resultados
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Dados Extraídos")
                    st.json(dados)
                    
                with col2:
                    st.subheader("Histórico (Banco de Dados)")
                    try:
                        docs = listar_todos()
                        if docs:
                            dados_tabela = []
                            for d in docs[:5]: # Mostra os 5 últimos
                                dados_tabela.append({
                                    "ID": d.id,
                                    "Tipo": d.tipo_documento,
                                    "Valor": d.valor
                                })
                            st.dataframe(dados_tabela)
                        else:
                            st.info("Banco vazio. Processe o primeiro documento!")
                    except Exception as e:
                        st.error(f"Erro de conexão com banco: {e}")

                # Botão Download
                caminho_docx = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "minutas", "Analise_Final.docx")
                if os.path.exists(caminho_docx):
                    with open(caminho_docx, "rb") as f:
                        st.download_button("📥 Baixar Minuta", f, "Minuta.docx")
            
            else:
                st.error(f"Falha técnica: {texto}")