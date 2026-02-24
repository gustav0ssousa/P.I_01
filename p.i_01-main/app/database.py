import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base

# --- CONFIGURAÇÃO DA CONEXÃO ---
# Tenta pegar a URL do ambiente (Docker), senão usa um padrão local (fallback)
# No Docker Compose definimos: postgresql://user:password@db:5432/idp_database
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/idp_database")

# Cria o motor de conexão com o Banco
# 'pool_pre_ping=True' ajuda a reconectar se a conexão cair
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Cria a fábrica de sessões
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para os modelos (tabelas)
Base = declarative_base()

# --- MODELO DA TABELA (SCHEMA) ---
class DocumentoDB(Base):
    __tablename__ = "documentos_processados"

    id = Column(Integer, primary_key=True, index=True)
    nome_arquivo = Column(String, index=True)
    data_processamento = Column(DateTime, default=datetime.now)
    
    # Colunas de Dados Extraídos
    tipo_documento = Column(String)
    partes = Column(Text)          # Texto longo para nomes das empresas
    valor = Column(String)         # String para facilitar formatação (R$)
    risco = Column(String)
    
    # Auditoria Completa (Salva o JSON inteiro aqui dentro)
    dados_json_bruto = Column(Text)

# --- FUNÇÕES AUXILIARES (CRUD) ---

def criar_tabelas():
    """
    Cria as tabelas no banco de dados se elas não existirem.
    É chamado automaticamente pelo engine.py.
    """
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Tabela de banco de dados verificada/criada com sucesso.")
    except Exception as e:
        print(f"⚠️ Aviso: O banco de dados ainda pode estar iniciando. Erro: {e}")

def salvar_documento(nome_arquivo_original, dados_dict):
    """
    Salva um novo documento processado no histórico.
    Recebe: nome do arquivo e o dicionário de dados da IA.
    Retorna: O ID do documento salvo.
    """
    db = SessionLocal()
    try:
        # Prepara o objeto para salvar
        # Convertemos o dict para string JSON para salvar no campo 'dados_json_bruto'
        novo_doc = DocumentoDB(
            nome_arquivo=nome_arquivo_original,
            tipo_documento=dados_dict.get("tipo_documento", "Desconhecido"),
            partes=str(dados_dict.get("partes_contratantes", "")),
            valor=str(dados_dict.get("valor_causa_contrato", "0,00")),
            risco=dados_dict.get("risco_juridico", "N/A"),
            dados_json_bruto=json.dumps(dados_dict, ensure_ascii=False)
        )
        
        # Comita no banco
        db.add(novo_doc)
        db.commit()
        db.refresh(novo_doc) # Atualiza para pegar o ID gerado
        
        return novo_doc.id
        
    except Exception as e:
        print(f"❌ Erro ao salvar no banco de dados: {e}")
        db.rollback() # Desfaz se der erro
        return None
    finally:
        db.close() # Fecha a conexão sempre

def listar_todos():
    """
    Busca todo o histórico para exibir no Dashboard.
    Ordena do mais recente para o mais antigo.
    """
    db = SessionLocal()
    try:
        # Busca todos os registros ordenados por ID decrescente
        docs = db.query(DocumentoDB).order_by(DocumentoDB.id.desc()).all()
        return docs
    except Exception as e:
        print(f"⚠️ Erro ao ler banco de dados: {e}")
        return []
    finally:
        db.close()