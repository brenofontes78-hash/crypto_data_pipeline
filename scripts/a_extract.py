import logging
import time

import requests

logger = logging.getLogger(__name__)

URL = "https://api.coingecko.com/api/v3/coins/markets"

PARAMETROS = {
    "vs_currency": "brl",
    "ids": "bitcoin,ethereum,solana",
    "order": "market_cap_desc",
    "per_page": 100,
    "page": 1,
    "sparkline": "false",
}

CABECALHOS = {"User-Agent": "crypto-data-pipeline/1.0"}

TENTATIVAS = 3
ESPERA_BASE = 2
TIMEOUT = 10


def extract_data(sessao=None) -> list[dict]:

    sessao = sessao or requests.Session()

    for tentativa in range(1, TENTATIVAS + 1):
        try:
            resposta = sessao.get(
                URL,
                params=PARAMETROS,
                headers=CABECALHOS,
                timeout=TIMEOUT,
            )
            resposta.raise_for_status()
            dados = resposta.json()

        except requests.RequestException as erro:
            if tentativa == TENTATIVAS:
                logger.exception("Extração falhou após %s tentativas.", TENTATIVAS)
                raise

            espera = ESPERA_BASE**tentativa
            logger.warning(
                "Tentativa %s falhou (%s). Nova tentativa em %ss.",
                tentativa,
                erro,
                espera,
            )
            time.sleep(espera)

        else:
            if not isinstance(dados, list) or not dados:
                raise ValueError("A API retornou uma lista vazia.")

            logger.info("Extração concluída: %s moedas.", len(dados))
            return dados
