import os

from dotenv import load_dotenv
from sqlalchemy import create_engine


load_dotenv()


def load_data(data):

    if data.empty:
        raise ValueError("Nenhum dado para carregar no banco.")

    engine = create_engine(
        f"postgresql+psycopg2://"
        f"{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}"
        f"/{os.getenv('DB_NAME')}"
    )

    with engine.begin() as connection:
        data.to_sql(
            name="precos_crypto",
            con=connection,
            if_exists="append",
            index=False
        )