# Acervus - Desenvolvido por Evandro Santos
"""Ponto de entrada do Acervus: sem argumentos abre a janela; com --search roda no terminal."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from acervus import app  # noqa: E402


def selftest() -> int:
    """Confere se um executável recém-gerado abre a janela e acha o ícone."""
    qt_app = app.QApplication([])
    app.apply_theme(qt_app)
    window = app.MainWindow()
    window.show()
    qt_app.processEvents()
    window.close()
    return 0 if app.resource_path(app.APP_ICON_RELATIVE_PATH).exists() else 1


if __name__ == "__main__":
    raise SystemExit(selftest() if sys.argv[1:] == ["--selftest"] else app.main())
