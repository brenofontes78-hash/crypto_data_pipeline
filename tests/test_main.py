import pandas as pd
import pytest

import main


def test_pipeline_executa_etapas_em_ordem(monkeypatch):

    chamadas = []
    dados = [{"id": "bitcoin"}]
    dataframe = pd.DataFrame({"moeda_id": ["bitcoin"]})

    monkeypatch.setattr(main, "extract_data", lambda: dados)
    monkeypatch.setattr(
        main, "transform_data", lambda data: chamadas.append("transform") or dataframe
    )
    monkeypatch.setattr(main, "load_data", lambda df: chamadas.append("load"))

    main.main()

    assert chamadas == ["transform", "load"]


def test_falha_na_extracao_e_propagada(monkeypatch):

    def explodir():
        raise RuntimeError("falha na extracao")

    monkeypatch.setattr(main, "extract_data", explodir)
    monkeypatch.setattr(main, "load_data", lambda df: None)

    with pytest.raises(RuntimeError, match="falha na extracao"):
        main.main()


def test_falha_na_carga_e_propagada(monkeypatch):

    def explodir(df):
        raise RuntimeError("falha na carga")

    monkeypatch.setattr(main, "extract_data", lambda: [{"id": "bitcoin"}])
    monkeypatch.setattr(main, "transform_data", lambda data: pd.DataFrame({"x": [1]}))
    monkeypatch.setattr(main, "load_data", explodir)

    with pytest.raises(RuntimeError, match="falha na carga"):
        main.main()
