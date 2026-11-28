import logging
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

logger = logging.getLogger(__name__)

load_dotenv()

VARIAVEIS_OBRIGATORIAS = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")

DDL_TABELA = """
CREATE TABLE IF NOT EXISTS precos_crypto (
    moeda_id TEXT NOT NULL,
    simbolo TEXT NOT NULL,
    nome TEXT NOT NULL,
    preco_brl DOUBLE PRECISION NOT NULL,
    market_cap DOUBLE PRECISION NOT NULL,
    volume_24h DOUBLE PRECISION NOT NULL,
    variacao_24h DOUBLE PRECISION,
    data_extracao TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (moeda_id, data_extracao)
)
"""

SQL_UPSERT = """
INSERT INTO precos_crypto (
    moeda_id,
    simbolo,
    nome,
    preco_brl,
    market_cap,
    volume_24h,
    variacao_24h,
    data_extracao
) VALUES (
    :moeda_id,
    :simbolo,
    :nome,
    :preco_brl,
    :market_cap,
    :volume_24h,
    :variacao_24h,
    :data_extracao
)
ON CONFLICT (moeda_id, data_extracao) DO UPDATE SET
    simbolo = EXCLUDED.simbolo,
    nome = EXCLUDED.nome,
    preco_brl = EXCLUDED.preco_brl,
    market_cap = EXCLUDED.market_cap,
    volume_24h = EXCLUDED.volume_24h,
    variacao_24h = EXCLUDED.variacao_24h
"""


def montar_url_conexao() -> URL:

    ausentes = [nome for nome in VARIAVEIS_OBRIGATORIAS if not os.getenv(nome)]

    if ausentes:
        raise RuntimeError("Variáveis ausentes no .env: " + ", ".join(ausentes))

    return URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
    )


def load_data(data: pd.DataFrame, engine=None) -> None:

    if data is None or data.empty:
        raise ValueError("Nenhum dado para carregar no banco.")

    engine_proprio = engine is None

    if engine_proprio:
        engine = create_engine(montar_url_conexao(), pool_pre_ping=True)

    registros = data.astype(object).where(pd.notna(data), None).to_dict("records")

    for registro in registros:
        for chave, valor in registro.items():
            if isinstance(valor, pd.Timestamp):
                registro[chave] = valor.to_pydatetime()

    try:
        with engine.begin() as conexao:
            conexao.execute(text(DDL_TABELA))
            conexao.execute(text(SQL_UPSERT), registros)

        logger.info(
            "Carregamento concluído: %s registro(s) em precos_crypto.",
            len(registros),
        )

    except Exception:
        logger.exception("Falha no carregamento para o PostgreSQL.")
        raise

    finally:
        if engine_proprio:
            engine.dispose()
