import json
import logging
from json import JSONDecodeError
from pathlib import Path

log = logging.getLogger(__name__)


def load_json(path: Path) -> dict:
    if not path.exists():
        log.error('JSON file not found: %s', path)
        raise FileNotFoundError(f'JSON file not found: {path}')
    try:
        with path.open(encoding='utf-8') as f:
            return json.load(f)
    except JSONDecodeError as e:
        log.error('Invalid JSON in %s: %s', path, e)
        raise
