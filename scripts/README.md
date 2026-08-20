> Crypto Data Pipeline

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
➞ Sobre

Este projeto simula um cenário onde uma empresa precisa coletar dados de criptomoedas de uma API diariamente e armazená-los em um banco de dados para análise.

O pipeline automatiza esse processo, evitando a necessidade de realizar a extração e o carregamento dos dados manualmente.

> 𝗘𝘅𝘁𝗿𝗮𝗰𝘁 → 𝗧𝗿𝗮𝗻𝘀𝗳𝗼𝗿𝗺 → 𝗟𝗼𝗮𝗱

Os dados são extraídos da API pública da CoinGecko, passam por seleção e padronização utilizando Python e Pandas e depois são carregados no PostgreSQL.

Durante o processo, são selecionadas as informações necessárias para análise, como preço, capitalização de mercado, volume negociado e variação de preço, além do registro da data e hora da coleta.

Após o carregamento, os dados ficam disponíveis para consultas SQL e análise através de um dashboard no Power BI.

O projeto utiliza uma automação simples através de um arquivo `.bat` para facilitar sua execução no Windows. Futuramente planejo melhorar utilizando ferramentas de agendamento e orquestração.

O objetivo é demonstrar, na prática, como um pipeline ETL pode automatizar a coleta de dados de uma API e disponibilizá-los de forma estruturada para análise.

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
- Git
- GitHub

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Dashboard

Dashboard desenvolvido no Power BI para análise dos dados de criptomoedas coletados durante uma semana.

O dashboard apresenta informações como:

- Preço atual
- Capitalização de mercado
- Volume negociado em 24 horas
- Variação de preço em 24 horas
- Evolução do preço ao longo do período
- Filtro por criptomoeda
- Filtro por data

![Dashboard de criptomoedas](dashboard/dashboard_preview.png)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Como Executar

Instale as dependências:

pip install -r requirements.txt

Renomeie o `.env.example` para `.env` e preencha as informações de conexão com o PostgreSQL.

Execute o pipeline:

python scripts/main.py

Também é possível executar pelo `executar_pipeline.bat`.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

➞ Autor

Breno