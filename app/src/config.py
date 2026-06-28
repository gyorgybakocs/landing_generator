import os
from configparser import ConfigParser
from pathlib import Path

_CONFIG_PATH = Path('/app/config/config.cfg')


class AppConfig:
    def __init__(self) -> None:
        if not _CONFIG_PATH.exists():
            raise FileNotFoundError(f'Config file not found: {_CONFIG_PATH}')
        self._cfg = ConfigParser()
        self._cfg.read(_CONFIG_PATH)
        self.figma_token = os.getenv("FIGMA_TOKEN")

    @property
    def landings_dir(self) -> Path:
        return Path(self._cfg['paths']['landings_dir'])

    @property
    def templates_dir(self) -> Path:
        return Path(self._cfg['paths']['templates_dir'])

    @property
    def images_dir(self) -> Path:
        return Path(self._cfg['paths']['images_dir'])

    @property
    def css_dir(self) -> Path:
        return Path(self._cfg['paths']['css_dir'])

    @property
    def js_dir(self) -> Path:
        return Path(self._cfg['paths']['js_dir'])

    @property
    def output_dir(self) -> Path:
        return Path(self._cfg['paths']['output_dir'])

    @property
    def default_output_file(self) -> str:
        return self._cfg['paths']['default_output_file']

    @property
    def output_types(self) -> list[str]:
        return [t.strip() for t in self._cfg['build']['output_types'].split(',')]

    @property
    def default_output_type(self) -> str:
        return self._cfg['build']['default_output_type']

    @property
    def minify(self) -> bool:
        return self._cfg['build'].getboolean('minify')

    @property
    def tailwind_binary(self) -> str:
        return self._cfg['build']['tailwind_binary']

    @property
    def logs_dir(self) -> Path:
        return Path(self._cfg['paths']['logs_dir'])


config = AppConfig()
