#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / "app" / "resources" / "css"

THEMES = [
    "anima-green-gold-landing",
    "mint-light",
    "mobile-command-purple-cyan",
    "whitepace-productivity-blue",
]

COMPONENT_FILES = [
    "buttons.css",
    "badge.css",
    "navbar.css",
    "cards.css",
    "forms.css",
    "accordion.css",
    "sections.css",
]

BASE_FILES = [
    "reset.css",
    "core.css",
]


def write_entrypoint(theme: str) -> None:
    path = CSS / f"{theme}.css"
    path.write_text(
        "\n".join([
            '@import "./default.css";',
            "",
            f'@import "./colors/{theme}/colors.css";',
            f'@import "./shapes/{theme}/shapes.css";',
            f'@import "./typography/{theme}/typography.css";',
            f'@import "./spacing/{theme}/spacing.css";',
            "",
        ]),
        encoding="utf-8",
    )


def remove_override_files(theme: str) -> None:
    for name in COMPONENT_FILES:
        path = CSS / "components" / theme / name
        if path.exists():
            path.unlink()

    for name in BASE_FILES:
        path = CSS / "base" / theme / name
        if path.exists():
            path.unlink()


def main() -> None:
    for theme in THEMES:
        write_entrypoint(theme)
        remove_override_files(theme)

    print("Theme CSS refactor complete. Active component API is app/resources/css/default.css.")


if __name__ == "__main__":
    main()
