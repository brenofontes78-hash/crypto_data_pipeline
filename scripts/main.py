import os
import time
import logging

from a_extract import extract_data
from b_transform import transform_data
from c_load import load_data


os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


def main():

    inicio = time.perf_counter()

    try:
        logging.info("Iniciando execução do pipeline.")

        logging.info("Iniciando etapa de extração.")
        data = extract_data()
        logging.info(f"Extração concluída. Registros extraídos: {len(data)}")

        logging.info("Iniciando etapa de transformação.")
        data = transform_data(data)
        logging.info(
            f"Transformação concluída. Registros para carregar: {len(data)}"
        )

        logging.info("Iniciando etapa de carregamento.")
        load_data(data)
        logging.info(
            f"Carregamento concluído. Registros carregados: {len(data)}"
        )

        tempo_total = time.perf_counter() - inicio

        logging.info(
            f"Pipeline executado com sucesso em {tempo_total:.2f} segundos."
        )

    except Exception as e:
        tempo_total = time.perf_counter() - inicio

        logging.exception(
            f"Falha na execução do pipeline após "
            f"{tempo_total:.2f} segundos: {e}"
        )

        raise


if __name__ == "__main__":
    main()