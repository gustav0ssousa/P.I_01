import time
import pandas as pd
import random
import os
from sqlalchemy import create_engine, text
from datetime import datetime

# Pega a conexão das variáveis de ambiente do Docker
DB_URL = os.getenv("DATABASE_URL")
engine = create_engine(DB_URL)

print("👷 WORKER: Iniciando... Aguardando DB...")
time.sleep(5) 

# Cria a tabela se não existir
with engine.connect() as conn:
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS sensores (
            id SERIAL PRIMARY KEY,
            temperatura FLOAT,
            pressao FLOAT,
            modelo_usado VARCHAR(50),
            timestamp TIMESTAMP
        );
    """))
    conn.commit()

# Loop Infinito
ciclos = 0
print("🚀 WORKER: Rodando loop de aquisição...")

while True:
    try:
        # 1. Simula Aquisição de Dados
        temp = round(random.uniform(20.0, 35.0), 2)
        press = round(random.uniform(980.0, 1020.0), 1)
        
        # 2. Salva no Banco
        df = pd.DataFrame([{
            "temperatura": temp, 
            "pressao": press, 
            "modelo_usado": "v1.0", 
            "timestamp": datetime.now()
        }])
        df.to_sql("sensores", engine, if_exists="append", index=False)
        print(f"💾 Dados salvos: {temp}°C | {press}hPa")
        
        # 3. A cada 5 ciclos, simula processamento de IA (cria arquivo)
        if ciclos % 5 == 0:
            timestamp = datetime.now().strftime("%H:%M:%S")
            # Garante que o diretório existe
            os.makedirs("/app/models", exist_ok=True)
            with open("/app/models/status_ia.txt", "w") as f:
                f.write(f"MODELO ATUALIZADO EM: {timestamp}\nStatus: OK")
            print("📁 Arquivo de IA atualizado no volume.")
            
        ciclos += 1
        time.sleep(3) # Espera 3 segundos
        
    except Exception as e:
        print(f"Erro: {e}")
        time.sleep(5)