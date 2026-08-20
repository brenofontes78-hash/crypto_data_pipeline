import requests


URL = "https://api.coingecko.com/api/v3/coins/markets"

PARAMETROS = {
    "vs_currency": "brl",
    "ids": "bitcoin,ethereum,solana",
    "order": "market_cap_desc",
    "per_page": 100,
    "page": 1,
    "sparkline": "false"
}


def extract_data():
    resposta = requests.get(
        URL,
        params=PARAMETROS,
        timeout=10
    )

    resposta.raise_for_status()

    return resposta.json()