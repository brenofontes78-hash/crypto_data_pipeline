import pytest
import requests

from a_extract import extract_data


class RespostaFalsa:
    def __init__(self, dados):
        self._dados = dados

    def raise_for_status(self):
        pass

    def json(self):
        return self._dados


class SessaoFalsa:
    def __init__(self, respostas):
        self._respostas = list(respostas)
        self.chamadas = 0

    def get(self, *args, **kwargs):
        self.chamadas += 1
        resposta = self._respostas.pop(0)
        if isinstance(resposta, Exception):
            raise resposta
        return resposta


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    monkeypatch.setattr("a_extract.time.sleep", lambda segundos: None)


def test_extrai_dados_da_api():

    sessao = SessaoFalsa([RespostaFalsa([{"id": "bitcoin"}])])

    assert extract_data(sessao=sessao) == [{"id": "bitcoin"}]
    assert sessao.chamadas == 1


def test_tenta_novamente_apos_falha_temporaria():

    sessao = SessaoFalsa(
        [
            requests.ConnectionError("falha"),
            RespostaFalsa([{"id": "bitcoin"}]),
        ]
    )

    assert extract_data(sessao=sessao) == [{"id": "bitcoin"}]
    assert sessao.chamadas == 2


def test_desiste_apos_tres_falhas():

    sessao = SessaoFalsa([requests.ConnectionError("falha")] * 3)

    with pytest.raises(requests.ConnectionError):
        extract_data(sessao=sessao)

    assert sessao.chamadas == 3


def test_lista_vazia_gera_erro():

    sessao = SessaoFalsa([RespostaFalsa([])])

    with pytest.raises(ValueError, match="vazia"):
        extract_data(sessao=sessao)
