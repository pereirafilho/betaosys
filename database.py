import sqlite3
import os

DB_PATH = "betao_obra.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1) Planeamento Semanal
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS planeamento (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data_semana DATE,
        tipo_betao TEXT,
        volume_previsto REAL,
        local_obra TEXT,
        observacoes TEXT
    )
    ''')

    # 2) Registo de Caminhões
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS caminhoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_guia TEXT,
        placa_veiculo TEXT,
        hora_saida_central TEXT,
        hora_chegada_obra TEXT,
        hora_inicio_descarga TEXT,
        hora_fim_descarga TEXT,
        hora_slump TEXT,
        valor_slump REAL,
        temp_betao REAL,
        temp_ambiente REAL,
        observacoes TEXT,
        data_registo DATE DEFAULT CURRENT_DATE
    )
    ''')

    # 3) Controlo de Amostras (Provetes)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS amostras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_amostra TEXT UNIQUE,
        data_moldagem DATE,
        volume_associado REAL,
        qtd_cubos INTEGER,
        data_ensaio_7d DATE,
        data_ensaio_28d DATE
    )
    ''')

    # 4) Controlo de Tanque
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tanque (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data DATE,
        temp_agua REAL,
        observacoes TEXT
    )
    ''')

    # 5) Registo de Ponto
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ponto (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data DATE DEFAULT CURRENT_DATE,
        hora_entrada TEXT,
        inicio_almoco TEXT,
        fim_almoco TEXT,
        hora_saida TEXT,
        localizacao TEXT
    )
    ''')

    # 6) Registo de Fotos
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS fotos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        caminho_arquivo TEXT,
        data_registo DATE DEFAULT CURRENT_DATE,
        descricao TEXT,
        relacao_id INTEGER,
        relacao_tipo TEXT -- 'caminhao', 'obra', etc.
    )
    ''')

    conn.commit()
    conn.close()

def get_connection():
    return sqlite3.connect(DB_PATH)

if __name__ == "__main__":
    init_db()
    print("Base de dados inicializada com sucesso.")
