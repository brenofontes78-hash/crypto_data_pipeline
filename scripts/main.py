import logging
import time
from pathlib import Path

from a_extract import extract_data
from b_transform import transform_data
from c_load import load_data

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGS_DIR = PROJECT_ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOGS_DIR / "pipeline.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


def main() -> None:

    inicio = time.perf_counter()

    try:
        logger.info("Iniciando pipeline de criptomoedas.")

        data = extract_data()
        data = transform_data(data)
        load_data(data)

    except Exception:
        logger.exception("Pipeline interrompido.")
        raise

    logger.info(f"Pipeline concluído em {time.perf_counter() - inicio:.2f}s.")


if __name__ == "__main__":
    main()
