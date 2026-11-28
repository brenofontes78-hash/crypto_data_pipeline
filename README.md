# Crypto Data Pipeline

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Pandas 3.0](https://img.shields.io/badge/pandas-3.0-150458.svg)](https://pandas.pydata.org/)

Pipeline ETL em Python que coleta preços de criptomoedas na API pública da CoinGecko, padroniza os dados com Pandas e grava cada coleta no PostgreSQL.

O pipeline consulta Bitcoin, Ethereum e Solana em reais, seleciona as informações usadas na análise e registra o instante da coleta em UTC. As execuções formam uma série temporal pronta para consultas SQL e para o dashboard no Power BI.

## Sumário

- [Arquitetura](#arquitetura)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Modelo de dados](#modelo-de-dados)
- [Regras de tratamento](#regras-de-tratamento)
- [Stack](#stack)
- [Como executar](#como-executar)
- [Testes](#testes)
- [Dashboard](#dashboard)
- [Autor](#autor)

## Arquitetura

```mermaid
flowchart LR
    A[API CoinGecko] --> B[Extract<br/>a_extract.py]
    B --> C[Transform<br/>b_transform.py]
    C --> D[Load<br/>c_load.py]
    D --> E[(PostgreSQL<br/>precos_crypto)]
    E --> F[SQL]
    E --> G[Power BI]
```

Cada etapa fica em um módulo próprio dentro de `scripts/`. Os logs são gravados em `logs/pipeline.log` e no terminal. Uma falha é registrada com traceback e interrompe o processo com código de saída diferente de zero.

## Estrutura do repositório

```text
crypto-data-pipeline/
├── dashboard/
│   ├── dashboard_crypto.pbix
│   └── dashboard_preview.png
├── scripts/
│   ├── a_extract.py
│   ├── b_transform.py
│   ├── c_load.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_extract.py
│   ├── test_transform.py
│   ├── test_load.py
│   └── test_main.py
├── .env.example
├── .gitignore
├── executar_pipeline.bat
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Modelo de dados

Tabela `precos_crypto` no PostgreSQL:

| Coluna | Tipo | Descrição |
|---|---|---|
| `moeda_id` | `TEXT` | Identificador da moeda na CoinGecko |
| `simbolo` | `TEXT` | Símbolo da moeda |
| `nome` | `TEXT` | Nome da moeda |
| `preco_brl` | `DOUBLE PRECISION` | Preço em reais |
| `market_cap` | `DOUBLE PRECISION` | Capitalização de mercado em reais |
| `volume_24h` | `DOUBLE PRECISION` | Volume negociado nas últimas 24 horas |
| `variacao_24h` | `DOUBLE PRECISION` | Variação percentual em 24 horas |
| `data_extracao` | `TIMESTAMPTZ` | Instante da coleta em UTC |

A chave primária é composta por `(moeda_id, data_extracao)`. O carregamento usa `ON CONFLICT ... DO UPDATE`, então repetir a carga da mesma coleta atualiza os valores em vez de duplicar linhas.

## Regras de tratamento

- **Extração:** até 3 tentativas em caso de erro de rede ou resposta HTTP inválida, com espera de 2 e 4 segundos. Resposta vazia é tratada como erro.
- **Colunas:** a resposta precisa conter `id`, `symbol`, `name`, `current_price`, `market_cap`, `total_volume` e `price_change_percentage_24h`. A ausência de qualquer uma interrompe o pipeline.
- **Tipos:** as quatro colunas numéricas passam por `pd.to_numeric` com `errors="coerce"`.
- **Linhas inválidas:** registros sem preço, capitalização ou volume são descartados e contabilizados no log.
- **Variação ausente:** preenchida com `0.0`.
- **Data:** registrada com `datetime.now(UTC)` e gravada como `TIMESTAMPTZ`.
- **Duplicatas:** a mesma moeda na mesma coleta aparece uma única vez.
- **Carga:** a tabela é criada quando não existe e a gravação é idempotente por `(moeda_id, data_extracao)`.

Cada execução grava uma nova coleta de 3 moedas, com 8 colunas e nenhum valor nulo. Rodar o pipeline diariamente produz a série temporal usada pelo dashboard.

## Stack

| Tecnologia | Utilização |
|---|---|
| Python | Desenvolvimento do pipeline |
| Requests | Consumo da API CoinGecko |
| Pandas | Limpeza e padronização |
| SQLAlchemy | Conexão e carga no PostgreSQL |
| PostgreSQL | Persistência dos dados |
| python-dotenv | Leitura das variáveis de ambiente |
| pytest | Testes automatizados |
| Power BI | Análise e visualização |

As versões estão fixadas em `requirements.txt` e `requirements-dev.txt`.

## Como executar

Pré-requisitos: Python 3.11 ou superior e um banco PostgreSQL acessível.

Instale as dependências:

```bash
pip install -r requirements.txt
```

Copie `.env.example` para `.env` e preencha as variáveis de conexão:

```bash
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_HOST=localhost
DB_PORT=5432
DB_NAME=meubanco
```

Execute o pipeline:

```bash
python scripts/main.py
```

No Windows, `executar_pipeline.bat` executa o mesmo comando a partir da pasta do projeto.

Cada execução grava uma nova coleta. Rodar o pipeline diariamente produz a série temporal usada pelo dashboard.

## Testes

```bash
pip install -r requirements-dev.txt
python -m pytest
```

A suíte cobre a extração com retry, a validação da resposta, a transformação das colunas, o descarte de linhas inválidas, o fuso UTC, a gravação idempotente em banco, a validação das variáveis de ambiente e a propagação de falhas no `main`.

```text
19 passed
```

## Dashboard

Dashboard no Power BI construído sobre a tabela `precos_crypto`, com dados coletados ao longo de uma semana.

![Dashboard de criptomoedas](dashboard/dashboard_preview.png)

O painel apresenta:

- Preço atual
- Capitalização de mercado
- Volume negociado em 24 horas
- Variação de preço em 24 horas
- Evolução do preço ao longo do período
- Filtro por criptomoeda
- Filtro por data

## Autor

Breno Fontes
