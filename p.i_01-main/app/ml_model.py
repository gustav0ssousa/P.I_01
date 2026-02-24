import re
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline

# --- DADOS DE TREINAMENTO (Simulando o Dataset mencionado no artigo) ---
DADOS_TREINO = [
    # Categoria: CONTRATO
    ("CONTRATO DE PRESTAÇÃO DE SERVIÇOS. Pelo presente instrumento, a CONTRATANTE...", "Jurídico - Contrato"),
    ("CLÁUSULA PRIMEIRA - DO OBJETO. O presente tem por objetivo...", "Jurídico - Contrato"),
    ("As partes elegem o foro da comarca de Goiânia para dirimir dúvidas.", "Jurídico - Contrato"),
    ("Multa rescisória de 10% sobre o valor total do contrato.", "Jurídico - Contrato"),
    
    # Categoria: PETIÇÃO (Peça Processual)
    ("EXCELENTÍSSIMO SENHOR DOUTOR JUIZ DE DIREITO DA VARA CÍVEL.", "Jurídico - Petição"),
    ("Vem respeitosamente à presença de Vossa Excelência propor a presente AÇÃO.", "Jurídico - Petição"),
    ("Nestes termos, pede deferimento. Valor da causa: R$ 1.000,00.", "Jurídico - Petição"),
    
    # Categoria: NOTA FISCAL / FINANCEIRO
    ("NOTA FISCAL DE SERVIÇOS ELETRÔNICA - NFS-e.", "Financeiro - NF"),
    ("VALOR TOTAL DA NOTA = R$ 500,00. Base de cálculo do ISS.", "Financeiro - NF"),
    ("Discriminação dos serviços: Consultoria em TI. Alíquota 5%.", "Financeiro - NF"),
    
    # Categoria: HOLERITE / RH
    ("RECIBO DE PAGAMENTO DE SALÁRIO. Mensalista.", "RH - Holerite"),
    ("Demonstrativo de Pagamento. Vencimentos e Descontos. INSS.", "RH - Holerite"),
    ("Salário Base. FGTS do mês. Líquido a Receber.", "RH - Holerite"),
]

class ClassificadorIDP:
    def __init__(self):
        self.modelo = None
        
        # Caminho inteligente para a pasta 'models'
        DIR_ATUAL = os.path.dirname(os.path.abspath(__file__))
        DIR_RAIZ = os.path.dirname(DIR_ATUAL)
        self.arquivo_modelo = os.path.join(DIR_RAIZ, "models", "classificador_svm.pkl")

    def treinar_modelo(self):
        print("   -> [IA] Treinando modelo de Machine Learning (TF-IDF + SVM)...")
        textos, labels = zip(*DADOS_TREINO)
        
        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(ngram_range=(1, 2))),
            ('clf', LinearSVC(dual="auto")),
        ])
        
        pipeline.fit(textos, labels)
        self.modelo = pipeline
        
        with open(self.arquivo_modelo, 'wb') as f:
            pickle.dump(pipeline, f)
            
        print("   -> [IA] Modelo treinado e salvo com sucesso.")

    def carregar_modelo(self):
        if os.path.exists(self.arquivo_modelo):
            with open(self.arquivo_modelo, 'rb') as f:
                self.modelo = pickle.load(f)
        else:
            self.treinar_modelo()

    def classificar_documento(self, texto_ocr):
        texto_upper = texto_ocr.upper()
        if "NOTA FISCAL" in texto_upper and "DANFE" in texto_upper:
             return "Financeiro - NF (Via Regra)"
        
        if not self.modelo:
            self.carregar_modelo()
            
        texto_limpo = texto_ocr.replace('\n', ' ')
        categoria_predita = self.modelo.predict([texto_limpo])[0]
        
        return f"{categoria_predita} (Via IA/SVM)"