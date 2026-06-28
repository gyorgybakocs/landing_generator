import logging
from abc import ABC
from dataclasses import dataclass
from pathlib import Path

from config import config
from json_loader import load_json

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class LandingBuildOptions:
    source_path: Path
    css_path: Path
    js_path: Path
    output_path: Path
    output_type: str = "single"


class BaseGenerator(ABC):
    def __init__(self, options: LandingBuildOptions):
        self.landing_data = None
        self.options = options

        self.source_path = options.source_path
        self.css_path = options.css_path
        self.js_path = options.js_path
        self.output_type = options.output_type
        self.output_path = options.output_path

        log.debug(
            'BaseGenerator init complete | src=%s css=%s js=%s output=%s',
            self.source_path, self.css_path, self.js_path, self.output_path
        )

    def run(self) -> None:
        log.debug('Generator run started | output=%s', self.output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.landing_data = self.load_data()

    def load_data(self) -> dict:
        log.debug('Loading landing data: %s', self.source_path)
        data = load_json(self.source_path)
        log.debug('Landing data loaded | sections=%d', len(data.get('sections', [])))
        return data