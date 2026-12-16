"""Testes do site estático (só biblioteca padrão do Python + Node).

Rodar: python -m unittest discover -s tests -v
"""

import re
import shutil
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = sorted(p for p in RAIZ.rglob("*.html") if ".git" not in p.parts)
JS = sorted(p for p in RAIZ.rglob("*.js") if ".git" not in p.parts and "tests" not in p.parts)
CSS = sorted(p for p in RAIZ.rglob("*.css") if ".git" not in p.parts)

VAZIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ATRIBUTOS_URL = ("src", "href", "poster", "action", "data")


class Analisador(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pilha = []
        self.erros = []
        self.ids = []
        self.classes = set()
        self.urls = []
        self.scripts_inline = []
        self.handlers = []
        self.estilos_inline = []
        self.scripts_externos = []
        self.elementos = []
        self._script_atual = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        linha = self.getpos()[0]
        self.elementos.append((tag, a))
        if a.get("id"):
            self.ids.append(a["id"])
        self.classes.update((a.get("class") or "").split())
        for nome in ATRIBUTOS_URL:
            if a.get(nome):
                self.urls.append((a[nome], linha))
        if a.get("srcset"):
            for parte in a["srcset"].split(","):
                if parte.strip():
                    self.urls.append((parte.split()[0], linha))
        for nome, valor in attrs:
            if nome.startswith("on"):
                self.handlers.append(f"linha {linha}: <{tag} {nome}=...>")
            if nome == "style":
                self.estilos_inline.append(f"linha {linha}: <{tag} style=...>")
            if valor and nome in ATRIBUTOS_URL and valor.strip().lower().startswith("javascript:"):
                self.handlers.append(f"linha {linha}: <{tag} {nome}=\"javascript:...\">")
        if tag == "script":
            if a.get("src"):
                self.scripts_externos.append(a["src"])
            else:
                self._script_atual = linha
        if tag not in VAZIOS:
            self.pilha.append((tag, linha))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VAZIOS:
            self.pilha.pop()

    def handle_endtag(self, tag):
        if tag in VAZIOS:
            return
        if tag == "script" and self._script_atual is not None:
            self.scripts_inline.append(f"<script> sem src na linha {self._script_atual}")
            self._script_atual = None
        if not self.pilha:
            self.erros.append(f"</{tag}> sem abertura na linha {self.getpos()[0]}")
            return
        aberta, linha = self.pilha.pop()
        if aberta != tag:
            self.erros.append(f"</{tag}> na linha {self.getpos()[0]} fecha <{aberta}> aberta na linha {linha}")


def analisar(pagina):
    p = Analisador()
    p.feed(pagina.read_text(encoding="utf-8"))
    p.close()
    return p


def eh_local(url):
    u = urlparse(url)
    return not u.scheme and not u.netloc and not url.startswith("#")


def resolve(base, url):
    """Caminho no disco de uma URL local relativa ao arquivo base (pasta vira index.html)."""
    caminho = unquote(urlparse(url).path)
    alvo = (RAIZ / caminho.lstrip("/")) if caminho.startswith("/") else (base.parent / caminho)
    alvo = alvo.resolve()
    if caminho == "" or caminho.endswith("/") or alvo.is_dir():
        alvo = alvo / "index.html"
    return alvo


def rel(p):
    return p.relative_to(RAIZ).as_posix()


class TesteHTML(unittest.TestCase):
    def test_existem_paginas(self):
        self.assertIn(RAIZ / "index.html", PAGINAS)

    def test_html_bem_formado(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                p = analisar(pagina)
                self.assertEqual(p.erros, [])
                self.assertEqual([f"<{t}> da linha {l}" for t, l in p.pilha], [], "tags sem fechar")

    def test_basico(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                html = pagina.read_text(encoding="utf-8")
                self.assertTrue(html.lstrip().lower().startswith("<!doctype html>"))
                self.assertRegex(html, r'<html lang="[\w-]+">')
                self.assertRegex(html, r'(?i)<meta charset="utf-8">')
                self.assertRegex(html, r"<title>[^<]+</title>")

    def test_ids_unicos(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                ids = analisar(pagina).ids
                self.assertEqual(sorted({i for i in ids if ids.count(i) > 1}), [])

    def test_ancoras_internas_existem(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                p = analisar(pagina)
                alvos = {u[1:] for u, _ in p.urls if u.startswith("#") and len(u) > 1}
                self.assertEqual(alvos - set(p.ids), set())

    def test_referencias_locais_existem(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                faltando = [
                    f"linha {linha}: {url}"
                    for url, linha in analisar(pagina).urls
                    if eh_local(url) and not resolve(pagina, url).exists()
                ]
                self.assertEqual(faltando, [])

    def test_url_no_css_existe(self):
        for css in CSS:
            with self.subTest(css=rel(css)):
                urls = re.findall(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", css.read_text(encoding="utf-8"))
                faltando = [u for u in urls if eh_local(u) and not u.startswith("data:") and not resolve(css, u).exists()]
                self.assertEqual(faltando, [])

    def test_links_externos_com_https(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                inseguros = [f"linha {linha}: {url}" for url, linha in analisar(pagina).urls
                             if urlparse(url).scheme == "http" or url.startswith("//")]
                self.assertEqual(inseguros, [])


class TesteCSP(unittest.TestCase):
    """A CSP do Traefik só aceita script de arquivo (script-src 'self'), sem 'unsafe-inline'."""

    def test_sem_script_inline(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                self.assertEqual(analisar(pagina).scripts_inline, [])

    def test_sem_handler_on_nem_javascript_url(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                self.assertEqual(analisar(pagina).handlers, [])

    def test_sem_style_inline(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                self.assertEqual(analisar(pagina).estilos_inline, [])

    def test_scripts_externos_sao_locais(self):
        for pagina in PAGINAS:
            with self.subTest(pagina=rel(pagina)):
                externos = [s for s in analisar(pagina).scripts_externos if not eh_local(s)]
                self.assertEqual(externos, [])


@unittest.skipUnless(shutil.which("node"), "Node não encontrado")
class TesteJS(unittest.TestCase):
    def test_sintaxe_js(self):
        self.assertTrue(JS, "nenhum .js encontrado")
        for js in JS:
            with self.subTest(js=rel(js)):
                r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)


class TesteSeletores(unittest.TestCase):
    """Todo id e classe que um .js procura existe nas páginas que carregam esse .js."""

    def paginas_que_carregam(self, js):
        return [pg for pg in PAGINAS
                if any(eh_local(s) and resolve(pg, s) == js.resolve() for s in analisar(pg).scripts_externos)]

    def test_todo_js_e_usado(self):
        for js in JS:
            with self.subTest(js=rel(js)):
                self.assertTrue(self.paginas_que_carregam(js), "nenhuma página carrega este arquivo")

    def test_ids_e_classes_usados_no_js_existem(self):
        for js in JS:
            codigo = js.read_text(encoding="utf-8")
            ids = set(re.findall(r"getElementById\(\s*['\"]([\w-]+)['\"]", codigo))
            seletores = re.findall(r"querySelector(?:All)?\(\s*['\"]([^'\"]+)['\"]", codigo)
            for s in seletores:
                ids.update(re.findall(r"#([\w-]+)", s))
            classes = {c for s in seletores for c in re.findall(r"\.([\w-]+)", s)}
            for pagina in self.paginas_que_carregam(js):
                with self.subTest(js=rel(js), pagina=rel(pagina)):
                    p = analisar(pagina)
                    self.assertEqual(ids - set(p.ids), set(), "ids ausentes")
                    self.assertEqual(classes - p.classes, set(), "classes ausentes")

    def test_filtros_de_projeto_batem_com_categorias(self):
        p = analisar(RAIZ / "index.html")
        filtros = {a["data-filter"] for t, a in p.elementos if "data-filter" in a} - {"all"}
        categorias = {a["data-cat"] for t, a in p.elementos if "data-cat" in a}
        self.assertTrue(filtros)
        self.assertEqual(filtros, categorias, "filtro sem projeto ou projeto sem filtro")


if __name__ == "__main__":
    unittest.main()
