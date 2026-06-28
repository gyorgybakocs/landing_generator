import logging
import sys
from datetime import datetime

from config import config


def setup_logging() -> logging.Logger:
    run_id = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    log_dir = config.logs_dir / run_id
    log_dir.mkdir(parents=True, exist_ok=True)

    fmt = logging.Formatter(
        fmt='%(asctime)s.%(msecs)03d [%(levelname)-7s] %(name)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
    )

    process_handler = logging.FileHandler(log_dir / 'process.log', encoding='utf-8')
    process_handler.setLevel(logging.DEBUG)
    process_handler.setFormatter(fmt)

    error_handler = logging.FileHandler(log_dir / 'error.log', encoding='utf-8')
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(fmt)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(fmt)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    root.addHandler(process_handler)
    root.addHandler(error_handler)
    root.addHandler(console_handler)

    return logging.getLogger('consumer')
