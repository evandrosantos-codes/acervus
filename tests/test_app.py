"""Testes offline: python -m unittest discover -s tests -v"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from acervus import app  # noqa: E402


class FakeResponse:
    url = "https://exemplo.org/a.pdf"
    headers = {"Content-Type": "application/pdf"}

    def __init__(self, body):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, chunk_size):
        yield self.body


class Testes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])
        cls.config = tempfile.TemporaryDirectory()
        # nao toca nas preferencias reais do usuario
        ini = str(Path(cls.config.name) / "teste.ini")
        app.QSettings = lambda *args: QSettings(ini, QSettings.Format.IniFormat)

    def test_utilitarios(self):
        self.assertEqual(app.clean_doi("https://doi.org/10.1590/abc."), "10.1590/abc")
        self.assertIsNone(app.parse_article_limit("ilimitado"))
        self.assertEqual(app.parse_article_limit(""), app.DEFAULT_ARTICLE_LIMIT)
        self.assertEqual(app.slugify("Ação: saúde/escola"), "Acao_saudeescola")

    def test_download_nao_destroi_pdf_existente(self):
        article = app.Article(title="Teste", language="pt", pdf_url=FakeResponse.url)
        client = app.SciELOClient()
        with tempfile.TemporaryDirectory() as folder:
            client.session.get = lambda *a, **k: FakeResponse(b"%PDF-1.7 ok")
            path = client.download_pdf(article, Path(folder))
            client.session.get = lambda *a, **k: FakeResponse(b"<html>erro</html>")
            with self.assertRaises(RuntimeError):
                client.download_pdf(article, Path(folder), overwrite=True)
            self.assertEqual(path.read_bytes(), b"%PDF-1.7 ok")
            self.assertEqual(list(path.parent.glob("*.part")), [])

    def test_tabela_filtro_ordenacao_e_sessao(self):
        window = app.MainWindow()
        for title, year, lang in (("A", "2001", "pt"), ("B", "2020", "en")):
            window.add_article(app.Article(title=title, year=year, language=lang, source="SciELO"))
        window.add_article(app.Article(title="A", year="2001", source="SciELO"))  # repetido
        self.assertEqual(window.table.rowCount(), 2)
        window.language_checkboxes["en"].setChecked(False)
        self.assertEqual(window.table.rowCount(), 1)
        window.language_checkboxes["en"].setChecked(True)
        window.handle_header_click(app.YEAR_COLUMN)
        self.assertEqual(window.table.item(0, app.TITLE_COLUMN).text(), "B")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "s.baixarartigos"
            window.save_session_to_path(path, notify=False)
            window.clear_results()
            window.import_session_from_path(path, notify=False)
        self.assertEqual(window.table.rowCount(), 2)
        self.assertEqual(len(window.checked_article_identities()), 2)
        self.assertIn("Acervus", window.about_html())
        window.close()

    def test_busca_completa_sem_rede(self):
        original = app.SciELOClient.iter_source
        app.SciELOClient.iter_source = lambda self, source, *a, **k: iter(
            [app.Article(title="educacao em saude", language="pt", pdf_url="x", source=source)]
        )
        try:
            found = []
            worker = app.SearchWorker("saude", "", 2, 0, 0, ["scielo", "doaj", "arxiv"])
            worker.found.connect(found.append)
            worker.run()
        finally:
            app.SciELOClient.iter_source = original
        self.assertEqual(len(found), 2)


if __name__ == "__main__":
    unittest.main()
