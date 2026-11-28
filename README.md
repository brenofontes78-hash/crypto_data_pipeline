> Crypto Data Pipeline

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Sobre

Pipeline ETL em Python que coleta preços de criptomoedas na API pública da CoinGecko, padroniza os dados com Pandas e grava cada coleta no PostgreSQL.

O pipeline consulta Bitcoin, Ethereum e Solana em reais, seleciona as informações usadas na análise e registra o instante da coleta em UTC. As execuções formam uma série temporal pronta para consultas SQL e para o dashboard no Power BI.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Fluxo

1. **Extract** — requisição à API da CoinGecko com `User-Agent` próprio, timeout de 10 segundos e até 3 tentativas com espera exponencial entre elas.
2. **Transform** — seleção das colunas, conversão numérica, descarte de linhas sem dados de mercado e registro do instante da coleta em UTC.
3. **Load** — criação da tabela quando necessário e gravação com `ON CONFLICT`, usando `(moeda_id, data_extracao)` como chave primária.

Cada etapa fica em um módulo próprio dentro de `scripts/`. Os logs são gravados em `logs/pipeline.log` e no terminal. Uma falha é registrada com traceback e interrompe o processo com código de saída diferente de zero.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Estrutura do repositório

```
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

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Modelo de dados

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

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Regras de tratamento

- **Extração:** até 3 tentativas em caso de erro de rede ou resposta HTTP inválida, com espera de 2 e 4 segundos. Resposta vazia é tratada como erro.
- **Colunas:** a resposta precisa conter `id`, `symbol`, `name`, `current_price`, `market_cap`, `total_volume` e `price_change_percentage_24h`. A ausência de qualquer uma interrompe o pipeline.
- **Tipos:** as quatro colunas numéricas passam por `pd.to_numeric` com `errors="coerce"`.
- **Linhas inválidas:** registros sem preço, capitalização ou volume são descartados e contabilizados no log.
- **Variação ausente:** preenchida com `0.0`.
- **Data:** registrada com `datetime.now(UTC)` e gravada como `TIMESTAMPTZ`.
- **Duplicatas:** a mesma moeda na mesma coleta aparece uma única vez.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Tecnologias

- Python
- Pandas
- Requests
- SQLAlchemy
- PostgreSQL
- SQL
- Power BI
- python-dotenv
- pytest
- Git e GitHub

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Como executar

Pré-requisitos: Python 3.12 ou superior e um banco PostgreSQL acessível.

Instale as dependências:

```
pip install -r requirements.txt
```

Copie `.env.example` para `.env` e preencha as variáveis de conexão:

```
DB_USER=postgres
DB_PASSWORD=sua_senha
DB_HOST=localhost
DB_PORT=5432
DB_NAME=meubanco
```

Execute o pipeline:

```
python scripts/main.py
```

No Windows, `executar_pipeline.bat` executa o mesmo comando a partir da pasta do projeto.

Cada execução grava uma nova coleta. Rodar o pipeline diariamente produz a série temporal usada pelo dashboard.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Testes

```
pip install -r requirements-dev.txt
python -m pytest
```

A suíte cobre a extração com retry, a validação da resposta, a transformação das colunas, o descarte de linhas inválidas, o fuso UTC, a gravação idempotente em banco, a validação das variáveis de ambiente e a propagação de falhas no `main`.

```
19 passed
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Dashboard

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

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Autor

Breno
