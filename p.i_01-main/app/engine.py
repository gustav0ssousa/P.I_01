import os
import sys
import shutil
import platform
import cv2
import hashlib
import json
import re
import numpy as np
import pytesseract
from datetime import datetime
from pdf2image import convert_from_path
from PIL import Image
from docx import Document

# --- IMPORTS ---
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from ml_model import ClassificadorIDP
from database import salvar_documento

# --- CAMINHOS ---
DIR_APP = os.path.dirname(os.path.abspath(__file__))
DIR_RAIZ = os.path.dirname(DIR_APP)
PASTA_DATA = os.path.join(DIR_RAIZ, "data")
PASTA_LOGS = os.path.join(PASTA_DATA, "logs")
PASTA_MINUTAS = os.path.join(PASTA_DATA, "minutas")

os.makedirs(PASTA_LOGS, exist_ok=True)
os.makedirs(PASTA_MINUTAS, exist_ok=True)

# --- CONFIGURAÇÃO OCR ---
sistema = platform.system()
if sistema == "Windows":
    POPPLER_BIN = r"C:\Program Files\poppler-23.08.0\Library\bin"
    TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(TESSERACT_EXE):
        pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE
else:
    POPPLER_BIN = None
    TESSERACT_EXE = "tesseract"

def preprocessar_imagem(pil_image):
    # Processamento leve para não travar o Docker
    img_cv = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return Image.fromarray(binary)

def executar_ocr(pdf_path):
    try:
        paginas = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_BIN)
        texto = ""
        for p in paginas:
            img = preprocessar_imagem(p)
            texto += pytesseract.image_to_string(img, lang='por')
        
        # DEBUG: Mostra no terminal o que o OCR leu (ajuda a corrigir regex)
        print("\n--- TEXTO LIDO PELO OCR ---\n")
        print(texto[:500]) 
        print("\n---------------------------\n")
        
        return texto
    except Exception as e:
        return f"ERRO TÉCNICO: {str(e)}"

def extrair_entidades_juridicas(texto):
    # 1. IA Classificadora
    clf = ClassificadorIDP()
    tipo = clf.classificar_documento(texto)
    
    # 2. Limpeza
    texto_limpo = texto.replace('\n', ' ').replace('  ', ' ')
    
    dados = {
        "tipo_documento": tipo,
        "partes_contratantes": "Identificação Pendente",
        "valor_causa_contrato": "0,00",
        "risco_juridico": "Baixo"
    }

    # 3. REGEX OTIMIZADO (Mais flexível)
    
    # Busca Empresas (LTDA, S.A com ou sem pontos)
    # Explicação: S\.?A\.? aceita "S.A.", "S.A", "SA", etc.
    match_empresas = re.findall(r'([A-Z\s\.]+(?:LTDA|S\.?A\.?|EIRELI))', texto_limpo)
    if match_empresas:
        # Remove duplicatas e pega os 2 primeiros
        partes = list(set(match_empresas))
        dados["partes_contratantes"] = " e ".join(partes[:2])

    # Busca Valor (R$ XX.XXX,XX)
    valores = re.findall(r'(\d{1,3}(?:\.\d{3})*,\d{2})', texto_limpo)
    if valores:
        dados["valor_causa_contrato"] = valores[-1]

    # Risco
    if "CONTRATO" in tipo.upper():
        dados["risco_juridico"] = "Médio (Revisão Necessária)"

    return dados

def gerar_minuta_word(dados, template_path):
    if not os.path.exists(template_path):
        print("Template não encontrado.")
        return
    
    try:
        doc = Document(template_path)
        mapa = {
            "{{TIPO_DOC}}": dados["tipo_documento"],
            "{{PARTES}}": dados["partes_contratantes"],
            "{{VALOR}}": dados["valor_causa_contrato"],
            "{{RISCO}}": dados["risco_juridico"]
        }
        for p in doc.paragraphs:
            for k, v in mapa.items():
                if k in p.text:
                    p.text = p.text.replace(k, str(v))
        
        saida = os.path.join(PASTA_MINUTAS, "Analise_Final.docx")
        doc.save(saida)
    except Exception as e:
        print(f"Erro ao gerar Word: {e}")

def salvar_compliance(dados):
    # CORREÇÃO DO ERRO doc_id: Define a variável ANTES de usar
    doc_id = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]
    
    try:
        # Salva no Banco
        salvar_documento(f"doc_{doc_id}.pdf", dados)
        
        # Salva Log JSON
        nome_log = os.path.join(PASTA_LOGS, f"db_log_{doc_id}.json")
        with open(nome_log, "w", encoding='utf-8') as f:
            json.dump(dados, f, indent=4, ensure_ascii=False)
            
    except Exception as e:
        print(f"Erro ao salvar compliance: {e}")