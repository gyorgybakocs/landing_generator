import base64
import logging
import os
import re
import subprocess
import tempfile
from pathlib import Path

import minify_html
from jinja2 import Environment, FileSystemLoader

from config import config
from generators.base_generator import BaseGenerator, LandingBuildOptions

log = logging.getLogger(__name__)


class LandingGenerator(BaseGenerator):
    def __init__(self, options: LandingBuildOptions):
        super().__init__(options)
        self._images_dir = config.images_dir / self.source_path.stem
        self._jinja_env = Environment(
            loader=FileSystemLoader(str(config.templates_dir)),
            autoescape=False
        )

    def run(self) -> None:
        super().run()

        css = self._build_css()
        js = self._build_js()

        self._jinja_env.globals['get_css_tag'] = lambda: self._get_css_tag(css)
        self._jinja_env.globals['get_js_tag'] = lambda: self._get_js_tag(js)

        template = self._jinja_env.get_template('index.html')
        html = template.render(**self.landing_data)

        if self.output_type == 'single':
            html = self._embed_img_tags(html)

        if config.minify:
            html = minify_html.minify(html, minify_js=True, minify_css=True)

        if self.output_type == 'single':
            self._write_single(html)
        else:
            self._write_complex(html, css, js)

    def _embed_img_tags(self, html: str) -> str:
        def embed_src(src: str) -> str:
            if src.startswith('data:') or src.startswith('http') or not src:
                return src
            img_path = (self._images_dir / src).resolve()
            if not img_path.exists():
                log.warning('Image not found: %s', img_path)
                return src
            suffix = img_path.suffix.lower().lstrip('.')
            mime = 'image/svg+xml' if suffix == 'svg' else f'image/{suffix}'
            data = base64.b64encode(img_path.read_bytes()).decode()
            return f'data:{mime};base64,{data}'

        def replace_img(match):
            tag = match.group(0)
            return re.sub(r'\bsrc="([^"]*)"', lambda m: f'src="{embed_src(m.group(1))}"', tag)

        return re.sub(r'<img\b[^>]*>', replace_img, html)

    def _resolve_imports(self, file_path: Path, embed_urls: bool = False) -> str:
        content = file_path.read_text(encoding='utf-8')
        base_dir = file_path.parent

        def replace_import(match):
            import_path = match.group(1).strip('"\'')
            if import_path in ('tailwindcss',):
                return ''
            resolved = (base_dir / import_path).resolve()
            if resolved.exists():
                return self._resolve_imports(resolved, embed_urls)
            log.warning('Import not found: %s', resolved)
            return ''

        content = re.sub(r'@import\s+["\']([^"\']+)["\'];?', replace_import, content)

        if embed_urls:
            content = self._embed_urls(content, base_dir)

        return content

    def _embed_urls(self, content: str, base_dir: Path) -> str:
        def replace_url(match):
            url = match.group(1).strip('"\'')
            if url.startswith('data:'):
                return match.group(0)
            asset_path = (base_dir / url).resolve()
            if not asset_path.exists():
                return match.group(0)
            suffix = asset_path.suffix.lower().lstrip('.')
            if suffix in ('woff2', 'woff', 'ttf', 'otf'):
                mime = f'font/{suffix}'
            elif suffix in ('png', 'jpg', 'jpeg', 'gif', 'webp', 'avif'):
                mime = f'image/{suffix}'
            elif suffix == 'svg':
                mime = 'image/svg+xml'
            else:
                return match.group(0)
            data = base64.b64encode(asset_path.read_bytes()).decode()
            return f'url("data:{mime};base64,{data}")'

        return re.sub(r'url\(([^)]+)\)', replace_url, content)

    def _build_css(self) -> str:
        log.debug('CSS build started | css=%s', self.css_path.name)
        binary = Path(config.tailwind_binary)
        log.debug('Tailwind binary check | exists=%s path=%s', binary.exists(), binary)
        if binary.exists():
            return self._compile_with_tailwind(binary)
        log.warning('Tailwind binary not found — falling back to manual resolution')
        return self._resolve_imports(self.css_path, embed_urls=self.output_type == 'single')

    def _compile_with_tailwind(self, binary: Path) -> str:
        fd, out_path = tempfile.mkstemp(suffix='.css')
        os.close(fd)
        log.debug('Tailwind starting | input=%s output=%s', self.css_path.name, out_path)
        import time
        t0 = time.time()
        try:
            result = subprocess.run(
                [str(binary), '-i', str(self.css_path), '-o', out_path],
                capture_output=True, text=True, timeout=180,
                cwd=str(self.css_path.parent)
            )
            elapsed = time.time() - t0
            log.debug('Tailwind subprocess done | returncode=%s elapsed=%.1fs', result.returncode, elapsed)
            if result.returncode != 0:
                log.error('Tailwind failed | stderr=%s', result.stderr[:500])
                return self._resolve_imports(self.css_path, embed_urls=self.output_type == 'single')
            log.debug('Tailwind compiled | size=%d bytes', Path(out_path).stat().st_size)
            css = Path(out_path).read_text(encoding='utf-8')
        except subprocess.TimeoutExpired:
            log.error('Tailwind timed out after 180s — falling back to manual resolution')
            return self._resolve_imports(self.css_path, embed_urls=self.output_type == 'single')
        finally:
            if os.path.exists(out_path):
                os.unlink(out_path)

        if self.output_type == 'single':
            log.debug('Embedding font/asset URLs')
            css = self._embed_urls_by_name(css)
        log.debug('CSS build complete | size=%d bytes', len(css))
        return css

    def _embed_urls_by_name(self, content: str) -> str:
        resources_dir = self.css_path.parent.parent  # /app/resources

        def replace_url(match):
            url = match.group(1).strip('"\'')
            if url.startswith('data:'):
                return match.group(0)
            filename = Path(url).name
            candidates = list(resources_dir.rglob(filename))
            if not candidates:
                return match.group(0)
            asset_path = candidates[0]
            suffix = asset_path.suffix.lower().lstrip('.')
            if suffix in ('woff2', 'woff', 'ttf', 'otf'):
                mime = f'font/{suffix}'
            elif suffix in ('png', 'jpg', 'jpeg', 'gif', 'webp', 'avif'):
                mime = f'image/{suffix}'
            elif suffix == 'svg':
                mime = 'image/svg+xml'
            else:
                return match.group(0)
            data = base64.b64encode(asset_path.read_bytes()).decode()
            return f'url("data:{mime};base64,{data}")'

        return re.sub(r'url\(([^)]+)\)', replace_url, content)

    def _build_js(self) -> str:
        if not self.js_path.exists():
            log.warning('JS file not found: %s', self.js_path)
            return ''
        return self._resolve_imports(self.js_path)

    def _get_css_tag(self, css: str) -> str:
        if self.output_type == 'single':
            return f'<style>{css}</style>'
        return '<link rel="stylesheet" href="assets/style.css">'

    def _get_js_tag(self, js: str) -> str:
        if not js:
            return ''
        if self.output_type == 'single':
            return f'<script>{js}</script>'
        return '<script src="assets/main.js" defer></script>'

    def _write_single(self, html: str) -> None:
        self.output_path.write_text(html, encoding='utf-8')
        log.debug('Single HTML written: %s', self.output_path)

    def _write_complex(self, html: str, css: str, js: str) -> None:
        assets_dir = self.output_path.parent / 'assets'
        assets_dir.mkdir(parents=True, exist_ok=True)

        self.output_path.write_text(html, encoding='utf-8')
        (assets_dir / 'style.css').write_text(css, encoding='utf-8')
        if js:
            (assets_dir / 'main.js').write_text(js, encoding='utf-8')

        log.debug('Complex output written to: %s', self.output_path.parent)
