# Acervus - Desenvolvido por Evandro Santos
from __future__ import annotations

import argparse
import csv
import html
import json
import random
import re
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

import requests
from bs4 import BeautifulSoup
from PySide6.QtCore import QObject, QSettings, Qt, QThread, QUrl, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QDialog,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QSplitter,
    QStyle,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from acervus import __version__

CROSSREF_WORKS_URL = "https://api.crossref.org/works"
ARXIV_API_URL = "https://export.arxiv.org/api/query"
DOAJ_ARTICLES_URL = "https://doaj.org/api/search/articles"
CORE_WORKS_URL = "https://api.core.ac.uk/v3/search/works"
GOOGLE_SCHOLAR_URL = "https://scholar.google.com.br/scholar"
BDTD_SEARCH_URL = "https://bdtd.ibict.br/vufind/Search/Results"
OASISBR_SEARCH_URL = "https://oasisbr.ibict.br/vufind/Search/Results"
APP_VERSION = __version__
APP_USER_AGENT = f"Acervus/{APP_VERSION} (+local PySide6 research tool)"
APP_ICON_RELATIVE_PATH = Path("assets") / "app_icon.ico"
SESSION_SCHEMA_VERSION = 1
SESSION_FILE_EXTENSION = ".acervus"
SESSION_DEFAULT_DIR = Path("pesquisas_salvas")
DEFAULT_ARTICLE_LIMIT = 1000
CROSSREF_PAGE_SIZE = 100
ARXIV_PAGE_SIZE = 100
UNLIMITED_LIMIT_TEXTS = {"0", "ilimitado", "ilimitada", "sem limite", "sem limites", "todos", "todas", "all"}

SOURCE_LABELS = {
    "arxiv": "arXiv",
    "google_scholar": "Google Acadêmico",
    "doaj": "DOAJ",
    "core": "CORE",
    "scielo": "SciELO",
    "bdtd": "BDTD",
    "oasisbr": "OasisBR",
    "br_universities": "Universidades BR",
    "institutional_bases": "Bases institucionais",
}

GENERAL_REPOSITORY_LINKS = (
    ("arXiv", "https://arxiv.org"),
    ("Google Acadêmico", GOOGLE_SCHOLAR_URL),
    ("DOAJ", "https://doaj.org"),
    ("CORE", "https://core.ac.uk"),
    ("SciELO", "https://scielo.org"),
    ("Crossref/SciELO", "https://www.crossref.org"),
    ("BDTD", BDTD_SEARCH_URL),
    ("OasisBR", OASISBR_SEARCH_URL),
)

INSTITUTIONAL_REPOSITORIES = (
    {
        "label": "BDTD/IBICT",
        "name": "Biblioteca Digital Brasileira de Teses e Dissertações",
        "url": "https://bdtd.ibict.br/",
        "description": "Integra teses e dissertações de diversas instituições brasileiras.",
        "category": "Integração científica",
        "search_kind": "vufind",
        "search_url": BDTD_SEARCH_URL,
        "searchable": True,
    },
    {
        "label": "RCAAP",
        "name": "Repositório Científico de Acesso Aberto de Portugal e Brasil",
        "url": "https://www.rcaap.pt/",
        "description": "Plataforma luso-brasileira para acesso a produções científicas.",
        "category": "Integração científica",
        "searchable": True,
        "search_candidates": [
            ("https://www.rcaap.pt/search", {"formname": "simpleSearch", "query": "{query}"}),
        ],
    },
    {
        "label": "Lattes/CNPq",
        "name": "Plataforma Lattes - CNPq",
        "url": "https://lattes.cnpq.br/",
        "description": "Currículos de pesquisadores brasileiros e listas de publicações; não é repositório centralizado de PDFs.",
        "category": "Educação e referência",
        "searchable": False,
    },
    {
        "label": "Periódicos CAPES",
        "name": "Portal de Periódicos CAPES",
        "url": "https://www.periodicos.capes.gov.br/",
        "description": "Portal de acesso a revistas científicas e bases de dados, geralmente dependente de vínculo institucional.",
        "category": "Educação e referência",
        "searchable": False,
    },
    {
        "label": "Fiocruz Arca",
        "name": "Repositório Institucional da Fundação Oswaldo Cruz",
        "url": "https://arca.fiocruz.br/",
        "description": "Produção científica em saúde pública, biologia e áreas correlatas.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "IPEA",
        "name": "Repositório Institucional do IPEA",
        "url": "https://repositorio.ipea.gov.br/",
        "description": "Pesquisas sobre economia, políticas públicas e desenvolvimento social.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "Embrapa Alice",
        "name": "Alice - Acesso Livre à Informação Científica da Embrapa",
        "url": "https://www.alice.cnptia.embrapa.br/",
        "description": "Produção científica da Embrapa, com foco em agricultura e agropecuária.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "Embrapa Infoteca-e",
        "name": "Repositório de Informação Tecnológica em Agricultura",
        "url": "https://www.infoteca.cnptia.embrapa.br/",
        "description": "Recomendações técnicas e publicações tecnológicas para produtores rurais.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "ENAP",
        "name": "Repositório da Escola Nacional de Administração Pública",
        "url": "https://repositorio.enap.gov.br/",
        "description": "Gestão pública, governança, políticas públicas e administração pública.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "IBICT",
        "name": "Repositório Institucional Digital do IBICT",
        "url": "https://repositorio.ibict.br/",
        "description": "Produção científica do Instituto Brasileiro de Informação em Ciência e Tecnologia.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "Inmetro",
        "name": "Acervo Digital do Inmetro",
        "url": "https://acervodigital.inmetro.gov.br/",
        "description": "Publicações sobre metrologia, qualidade, tecnologia e regulamentação.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "INEP",
        "name": "Repositório do Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira",
        "url": "https://repositorio.inep.gov.br/",
        "description": "Estudos sobre educação básica, educação superior e avaliação educacional.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "CETEM Mineralis",
        "name": "Repositório Institucional do Centro de Tecnologia Mineral",
        "url": "http://mineralis.cetem.gov.br/",
        "description": "Geociências, mineração, metalurgia e tecnologia mineral.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "Museu Goeldi",
        "name": "Repositório do Museu Paraense Emílio Goeldi",
        "url": "http://repositorio.museu-goeldi.br/",
        "description": "Pesquisas sobre Amazônia, antropologia, biodiversidade e ciências da terra.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "INT",
        "name": "Repositório Institucional do Instituto Nacional de Tecnologia",
        "url": "http://repositorio.int.gov.br/",
        "description": "Energia, materiais, desenho industrial e tecnologia aplicada.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "CBPF Index",
        "name": "Repositório do Centro Brasileiro de Pesquisas Físicas",
        "url": "http://index.cbpf.br/",
        "description": "Física teórica, física experimental e publicações institucionais.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "IBGE Biblioteca",
        "name": "Biblioteca do Instituto Brasileiro de Geografia e Estatística",
        "url": "https://biblioteca.ibge.gov.br/",
        "description": "Acervo digital, publicações estatísticas, geográficas e geocientíficas.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
        "search_candidates": [
            ("https://biblioteca.ibge.gov.br/busca.html", {"searchword": "{query}"}),
            ("https://biblioteca.ibge.gov.br/index.php/biblioteca-catalogo", {"searchword": "{query}"}),
        ],
    },
    {
        "label": "FJP",
        "name": "Repositório Institucional da Fundação João Pinheiro",
        "url": "https://repositorio.fjp.mg.gov.br/",
        "description": "Estudos estatísticos, governamentais e de políticas públicas de Minas Gerais.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "FAPESP",
        "name": "Repositório da Fundação de Amparo à Pesquisa do Estado de São Paulo",
        "url": "https://repositorio.fapesp.br/",
        "description": "Histórico e produção relacionada a pesquisas financiadas pela FAPESP.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
    },
    {
        "label": "BVS",
        "name": "Biblioteca Virtual em Saúde",
        "url": "https://bvsalud.org/",
        "description": "Integra bases de dados de saúde do Brasil e de instituições parceiras.",
        "category": "Poder Executivo e institutos de pesquisa",
        "searchable": True,
        "search_candidates": [
            ("https://pesquisa.bvsalud.org/portal/", {"lang": "pt", "q": "{query}"}),
        ],
    },
    {
        "label": "STF Biblioteca Digital",
        "name": "Biblioteca Digital do Supremo Tribunal Federal",
        "url": "https://bibliotecadigital.stf.jus.br/",
        "description": "Acervo de artigos, livros e produções acadêmicas do STF.",
        "category": "Poder Judiciário e órgãos de controle",
        "searchable": True,
    },
    {
        "label": "STJ BDJur",
        "name": "Biblioteca Digital Jurídica do Superior Tribunal de Justiça",
        "url": "https://bdjur.stj.jus.br/",
        "description": "Produção jurídica, doutrinária e institucional do STJ.",
        "category": "Poder Judiciário e órgãos de controle",
        "searchable": True,
    },
    {
        "label": "TST JusLaboris",
        "name": "Biblioteca Digital da Justiça do Trabalho",
        "url": "https://juslaboris.tst.jus.br/",
        "description": "Artigos doutrinários, atos normativos e publicações da Justiça do Trabalho.",
        "category": "Poder Judiciário e órgãos de controle",
        "searchable": True,
    },
    {
        "label": "TCU Biblioteca Digital",
        "name": "Biblioteca Digital do Tribunal de Contas da União",
        "url": "https://bibliotecadigital.tcu.gov.br/",
        "description": "Relatórios técnicos, auditorias e artigos sobre controle externo.",
        "category": "Poder Judiciário e órgãos de controle",
        "searchable": True,
    },
    {
        "label": "CNJ",
        "name": "Repositório Institucional do Conselho Nacional de Justiça",
        "url": "https://repositorio.cnj.jus.br/",
        "description": "Publicações institucionais e estudos sobre justiça e gestão judiciária.",
        "category": "Poder Judiciário e órgãos de controle",
        "searchable": True,
    },
    {
        "label": "Câmara",
        "name": "Biblioteca Digital da Câmara dos Deputados",
        "url": "https://bd.camara.leg.br/",
        "description": "Estudos legislativos, história política e propostas de leis.",
        "category": "Poder Legislativo e memória nacional",
        "searchable": True,
    },
    {
        "label": "Senado",
        "name": "Biblioteca Digital do Senado Federal",
        "url": "https://www12.senado.leg.br/dspace/",
        "description": "Obras raras, artigos de direito público e ciência política.",
        "category": "Poder Legislativo e memória nacional",
        "searchable": True,
    },
    {
        "label": "BNDigital",
        "name": "Fundação Biblioteca Nacional - Biblioteca Nacional Digital",
        "url": "https://bndigital.bn.gov.br/",
        "description": "Documentos históricos, mapas, manuscritos e acervo essencial para pesquisa em humanas.",
        "category": "Poder Legislativo e memória nacional",
        "searchable": True,
        "search_candidates": [
            ("https://bndigital.bn.gov.br/acervodigital/", {"s": "{query}"}),
        ],
    },
    {
        "label": "OasisBR",
        "name": "Portal Brasileiro de Publicações Científicas em Acesso Aberto",
        "url": "https://oasisbr.ibict.br/",
        "description": "Busca integrada em publicações científicas de acesso aberto no Brasil.",
        "category": "Plataformas de integração governamental",
        "search_kind": "vufind",
        "search_url": OASISBR_SEARCH_URL,
        "searchable": True,
    },
    {
        "label": "Dados.gov.br",
        "name": "Portal Brasileiro de Dados Abertos",
        "url": "https://dados.gov.br/",
        "description": "Dados brutos do Governo Federal para pesquisas empíricas.",
        "category": "Plataformas de integração governamental",
        "searchable": True,
        "search_candidates": [
            ("https://dados.gov.br/dados/busca", {"q": "{query}"}),
            ("https://dados.gov.br/dados/busca", {"termo": "{query}"}),
        ],
    },
    {
        "label": "Domínio Público",
        "name": "Domínio Público - MEC",
        "url": "http://www.dominiopublico.gov.br/",
        "description": "Biblioteca digital com obras literárias, científicas e educacionais.",
        "category": "Educação e referência",
        "searchable": True,
        "search_candidates": [
            ("http://www.dominiopublico.gov.br/pesquisa/PesquisaObraForm.jsp", {"Busca": "{query}"}),
        ],
    },
    {
        "label": "Portal do Professor",
        "name": "Portal do Professor - MEC",
        "url": "http://portaldoprofessor.mec.gov.br/",
        "description": "Materiais pedagógicos e recursos educacionais do MEC.",
        "category": "Educação e referência",
        "searchable": True,
        "search_candidates": [
            ("http://portaldoprofessor.mec.gov.br/buscarAulas.html", {"busca": "{query}"}),
        ],
    },
)

BRAZILIAN_UNIVERSITY_REPOSITORIES = (
    {"label": "USP", "url": "https://www.teses.usp.br/"},
    {"label": "UFRJ", "url": "http://teses.ufrj.br/"},
    {"label": "UFMG", "url": "https://repositorio.ufmg.br/"},
    {"label": "UFRGS", "url": "https://www.ufrgs.br/repositorio/"},
    {"label": "UnB", "url": "https://repositorio.unb.br/"},
    {"label": "UFC", "url": "https://www.repositorio.ufc.br/"},
    {"label": "UFPE", "url": "https://repositorio.ufpe.br/"},
    {"label": "UFPR", "url": "https://revistas.ufpr.br/"},
    {"label": "UFSC", "url": "https://repositorio.ufsc.br/"},
    {"label": "UFBA", "url": "https://repositorio.ufba.br/"},
    {"label": "UFSCar", "url": "https://repositorio.ufscar.br/"},
    {"label": "UFRN", "url": "https://repositorio.ufrn.br/"},
    {"label": "UFPA", "url": "https://repositorio.ufpa.br/"},
    {"label": "UFF", "url": "https://repositorio.uff.br/"},
    {"label": "UFJF", "url": "https://repositorio.ufjf.br/"},
    {"label": "UFOP", "url": "https://repositorio.ufop.br/"},
    {"label": "UFMA", "url": "http://www.repositorio.ufma.br/"},
    {"label": "UFG", "url": "https://repositorio.ufg.br/"},
    {"label": "UFV", "url": "https://repositorio.ufv.br/"},
    {"label": "UFSJ", "url": "https://repositorio.ufsj.edu.br/"},
    {"label": "UFAM", "url": "http://tede.ufam.edu.br/"},
    {"label": "UFPel", "url": "https://repositorio.ufpel.edu.br/"},
    {"label": "UFPI", "url": "http://www.ufpi.br/repositorio"},
    {"label": "UFU", "url": "https://repositorio.ufu.br/"},
    {"label": "UFMT", "url": "https://www.ufmt.br/repositorio/"},
    {"label": "UFTM", "url": "https://repositorio.uftm.edu.br/"},
    {"label": "UFS", "url": "https://ri.ufs.br/"},
    {"label": "UFLA", "url": "https://repositorio.ufla.br/"},
    {"label": "UFAL", "url": "https://repositorio.ufal.br/"},
    {"label": "UFT", "url": "https://repositorio.uft.edu.br/"},
    {"label": "UFPB", "url": "https://repositorio.ufpb.br/"},
    {"label": "UFSB", "url": "https://repositorio.ufsb.edu.br/"},
    {"label": "UFCG", "url": "https://repositorio.ufcg.edu.br/"},
    {"label": "UNIFEI", "url": "https://repositorio.unifei.edu.br/"},
    {"label": "UFRR", "url": "https://repositorio.ufrr.br/"},
    {"label": "UFCA", "url": "https://repositorio.ufca.edu.br/"},
    {"label": "UNIR", "url": "https://repositorio.unir.br/"},
    {"label": "UFOPA", "url": "https://repositorio.ufopa.edu.br/"},
    {"label": "UNIFAP", "url": "http://tede.unifap.br/"},
    {"label": "UFRB", "url": "https://repositorio.ufrb.edu.br/"},
    {"label": "UFCSPA", "url": "https://repositorio.ufcspa.edu.br/"},
    {"label": "UFMS", "url": "https://repositorio.ufms.br/"},
    {"label": "UFSM", "url": "https://repositorio.ufsm.br/"},
    {"label": "UNIFAL", "url": "https://repositorio.unifal-mg.edu.br/"},
    {"label": "UFES", "url": "https://repositorio.ufes.br/"},
    {"label": "UFJ", "url": "https://repositorio.ufj.edu.br/"},
    {"label": "UFCAT", "url": "https://repositorio.ufcat.edu.br/"},
    {"label": "UNICAMP", "url": "https://repositorio.unicamp.br/"},
    {"label": "UNESP", "url": "https://repositorio.unesp.br/"},
    {"label": "UEM", "url": "http://repositorio.uem.br/"},
    {"label": "UEL", "url": "https://repositorio.uel.br/"},
    {"label": "UEPB", "url": "https://repositorio.uepb.edu.br/"},
    {"label": "UERJ", "url": "http://www.bdtd.uerj.br/"},
    {"label": "UECE", "url": "http://www.uece.br/repositorio/"},
    {"label": "UESB", "url": "https://repositorio.uesb.br/"},
    {"label": "UEFS", "url": "http://tede2.uefs.br/"},
    {"label": "UNIOESTE", "url": "http://tede.unioeste.br/"},
    {"label": "UEPG", "url": "http://tede2.uepg.br/"},
    {"label": "UENF", "url": "http://www.uenf.br/tede/"},
    {"label": "UEG", "url": "https://repositorio.ueg.br/"},
    {"label": "UEMG", "url": "https://repositorio.uemg.br/"},
    {"label": "UNICENTRO", "url": "http://tede.unicentro.br/"},
    {"label": "UENP", "url": "https://repositorio.uenp.edu.br/"},
    {"label": "UDESC", "url": "https://repositorio.udesc.br/"},
    {"label": "UNEB", "url": "https://repositorio.uneb.br/"},
    {"label": "UNIMONTES", "url": "https://repositorio.unimontes.br/"},
    {"label": "PUC-SP", "url": "https://repositorio.pucsp.br/"},
    {"label": "PUCRS", "url": "https://repositorio.pucrs.br/"},
    {"label": "Mackenzie", "url": "https://repositorio.mackenzie.br/"},
    {"label": "Estacio", "url": "https://repositorio.estacio.br/"},
    {"label": "PUC Minas", "url": "https://repositorio.pucminas.br/"},
    {"label": "PUCPR", "url": "https://repositorio.pucpr.br/"},
    {"label": "Feevale", "url": "https://repositorio.feevale.br/"},
    {"label": "UNISINOS", "url": "https://repositorio.unisinos.br/"},
    {"label": "PUC-Rio", "url": "https://maxwell.vrac.puc-rio.br/"},
    {"label": "UCS", "url": "https://repositorio.ucs.br/"},
)

BRAZILIAN_UNIVERSITY_NAMES = {
    "USP": "Universidade de São Paulo",
    "UFRJ": "Universidade Federal do Rio de Janeiro",
    "UFMG": "Universidade Federal de Minas Gerais",
    "UFRGS": "Universidade Federal do Rio Grande do Sul",
    "UnB": "Universidade de Brasília",
    "UFC": "Universidade Federal do Ceará",
    "UFPE": "Universidade Federal de Pernambuco",
    "UFPR": "Universidade Federal do Paraná",
    "UFSC": "Universidade Federal de Santa Catarina",
    "UFBA": "Universidade Federal da Bahia",
    "UFSCar": "Universidade Federal de São Carlos",
    "UFRN": "Universidade Federal do Rio Grande do Norte",
    "UFPA": "Universidade Federal do Pará",
    "UFF": "Universidade Federal Fluminense",
    "UFJF": "Universidade Federal de Juiz de Fora",
    "UFOP": "Universidade Federal de Ouro Preto",
    "UFMA": "Universidade Federal do Maranhão",
    "UFG": "Universidade Federal de Goiás",
    "UFV": "Universidade Federal de Viçosa",
    "UFSJ": "Universidade Federal de São João del-Rei",
    "UFAM": "Universidade Federal do Amazonas",
    "UFPel": "Universidade Federal de Pelotas",
    "UFPI": "Universidade Federal do Piauí",
    "UFU": "Universidade Federal de Uberlândia",
    "UFMT": "Universidade Federal de Mato Grosso",
    "UFTM": "Universidade Federal do Triângulo Mineiro",
    "UFS": "Universidade Federal de Sergipe",
    "UFLA": "Universidade Federal de Lavras",
    "UFAL": "Universidade Federal de Alagoas",
    "UFT": "Universidade Federal do Tocantins",
    "UFPB": "Universidade Federal da Paraíba",
    "UFSB": "Universidade Federal do Sul da Bahia",
    "UFCG": "Universidade Federal de Campina Grande",
    "UNIFEI": "Universidade Federal de Itajubá",
    "UFRR": "Universidade Federal de Roraima",
    "UFCA": "Universidade Federal do Cariri",
    "UNIR": "Universidade Federal de Rondônia",
    "UFOPA": "Universidade Federal do Oeste do Pará",
    "UNIFAP": "Universidade Federal do Amapá",
    "UFRB": "Universidade Federal do Recôncavo da Bahia",
    "UFCSPA": "Universidade Federal de Ciências da Saúde de Porto Alegre",
    "UFMS": "Universidade Federal de Mato Grosso do Sul",
    "UFSM": "Universidade Federal de Santa Maria",
    "UNIFAL": "Universidade Federal de Alfenas",
    "UFES": "Universidade Federal do Espírito Santo",
    "UFJ": "Universidade Federal de Jataí",
    "UFCAT": "Universidade Federal de Catalão",
    "UNICAMP": "Universidade Estadual de Campinas",
    "UNESP": "Universidade Estadual Paulista Júlio de Mesquita Filho",
    "UEM": "Universidade Estadual de Maringá",
    "UEL": "Universidade Estadual de Londrina",
    "UEPB": "Universidade Estadual da Paraíba",
    "UERJ": "Universidade do Estado do Rio de Janeiro",
    "UECE": "Universidade Estadual do Ceará",
    "UESB": "Universidade Estadual do Sudoeste da Bahia",
    "UEFS": "Universidade Estadual de Feira de Santana",
    "UNIOESTE": "Universidade Estadual do Oeste do Paraná",
    "UEPG": "Universidade Estadual de Ponta Grossa",
    "UENF": "Universidade Estadual do Norte Fluminense Darcy Ribeiro",
    "UEG": "Universidade Estadual de Goiás",
    "UEMG": "Universidade do Estado de Minas Gerais",
    "UNICENTRO": "Universidade Estadual do Centro-Oeste",
    "UENP": "Universidade Estadual do Norte do Paraná",
    "UDESC": "Universidade do Estado de Santa Catarina",
    "UNEB": "Universidade do Estado da Bahia",
    "UNIMONTES": "Universidade Estadual de Montes Claros",
    "PUC-SP": "Pontifícia Universidade Católica de São Paulo",
    "PUCRS": "Pontifícia Universidade Católica do Rio Grande do Sul",
    "Mackenzie": "Universidade Presbiteriana Mackenzie",
    "Estacio": "Universidade Estácio de Sá",
    "PUC Minas": "Pontifícia Universidade Católica de Minas Gerais",
    "PUCPR": "Pontifícia Universidade Católica do Paraná",
    "Feevale": "Universidade Feevale",
    "UNISINOS": "Universidade do Vale do Rio dos Sinos",
    "PUC-Rio": "Pontifícia Universidade Católica do Rio de Janeiro",
    "UCS": "Universidade de Caxias do Sul",
}

TABLE_HEADERS = ["Sel.", "Fonte", "Idioma", "Ano", "Título", "Publicação", "DOI", "PDF"]
SOURCE_COLUMN = 1
YEAR_COLUMN = 3
TITLE_COLUMN = 4
PUBLICATION_COLUMN = 5
DOI_COLUMN = 6
PDF_COLUMN = 7
RESULT_COLUMN_WIDTHS = {
    0: 44,
    SOURCE_COLUMN: 120,
    2: 95,
    YEAR_COLUMN: 70,
    TITLE_COLUMN: 660,
    PUBLICATION_COLUMN: 180,
    DOI_COLUMN: 170,
    PDF_COLUMN: 90,
}
SOURCE_KEY_BY_LABEL = {label.casefold(): source_key for source_key, label in SOURCE_LABELS.items()}

LANGUAGE_LABELS = {
    "pt": "Português",
    "en": "Inglês",
    "es": "Espanhol",
    "fr": "Francês",
    "zh": "Chinês",
    "de": "Alemão",
    "unknown": "Indefinido",
}

LANGUAGE_FOLDERS = {
    "pt": "Portugues",
    "en": "Ingles",
    "es": "Espanhol",
    "fr": "Frances",
    "zh": "Chines",
    "de": "Alemao",
    "unknown": "Indefinido",
}

LANGUAGE_ALIASES = {
    "por": "pt",
    "pt": "pt",
    "pt-br": "pt",
    "portuguese": "pt",
    "portugues": "pt",
    "português": "pt",
    "eng": "en",
    "en": "en",
    "en-us": "en",
    "english": "en",
    "inglês": "en",
    "ingles": "en",
    "spa": "es",
    "es": "es",
    "es-es": "es",
    "spanish": "es",
    "español": "es",
    "espanhol": "es",
    "fre": "fr",
    "fra": "fr",
    "fr": "fr",
    "fr-fr": "fr",
    "french": "fr",
    "francais": "fr",
    "français": "fr",
    "frances": "fr",
    "francês": "fr",
    "ger": "de",
    "deu": "de",
    "de": "de",
    "de-de": "de",
    "german": "de",
    "deutsch": "de",
    "alemao": "de",
    "alemão": "de",
    "chi": "zh",
    "zho": "zh",
    "zh": "zh",
    "zh-cn": "zh",
    "zh-tw": "zh",
    "cn": "zh",
    "chinese": "zh",
    "chines": "zh",
    "chinês": "zh",
}

RELEVANCE_STOPWORDS = {
    "a",
    "as",
    "ao",
    "aos",
    "and",
    "are",
    "artigo",
    "artigos",
    "com",
    "como",
    "da",
    "das",
    "de",
    "del",
    "der",
    "des",
    "do",
    "dos",
    "e",
    "el",
    "em",
    "en",
    "et",
    "for",
    "from",
    "fur",
    "in",
    "la",
    "las",
    "le",
    "les",
    "los",
    "na",
    "nas",
    "no",
    "nos",
    "o",
    "of",
    "on",
    "os",
    "ou",
    "para",
    "par",
    "por",
    "sur",
    "the",
    "to",
    "um",
    "uma",
    "un",
    "und",
    "von",
    "with",
    "zu",
}

RELEVANCE_SYNONYM_GROUPS = {
    "aerial_vehicle": {
        "aerial",
        "drone",
        "drones",
        "quadrotor",
        "rpas",
        "uas",
        "uav",
        "uavs",
        "unmanned",
        "vant",
        "vants",
    },
    "agriculture": {
        "agricola",
        "agricolas",
        "agriculture",
        "agricultural",
        "agricultura",
        "agronomia",
        "crop",
        "crops",
        "farm",
        "farming",
        "lavoura",
    },
    "spraying": {
        "defensivo",
        "defensivos",
        "fumigacao",
        "fumigation",
        "herbicide",
        "herbicida",
        "pesticide",
        "pesticida",
        "pulverizacao",
        "pulverizacoes",
        "spray",
        "sprayer",
        "spraying",
    },
    "flight_mission": {
        "cobertura",
        "coverage",
        "flight",
        "missao",
        "missoes",
        "mission",
        "missions",
        "navigation",
        "navegacao",
        "path",
        "planejamento",
        "planning",
        "route",
        "rota",
        "trajectory",
        "trajetoria",
        "voo",
    },
}

RELEVANCE_GROUP_LABELS = {
    "aerial_vehicle": "drone/VANT",
    "agriculture": "agricultura",
    "spraying": "pulverizacao",
    "flight_mission": "missao/voo",
}


@dataclass
class Article:
    title: str = ""
    doi: str = ""
    year: str = ""
    language: str = "unknown"
    journal: str = ""
    authors: str = ""
    abstract: str = ""
    article_url: str = ""
    pdf_url: str = ""
    source: str = ""
    source_key: str = ""
    status: str = "Aguardando"
    relevance_score: int = 0
    relevance_reason: str = ""
    auto_selected: bool = True


def normalize_space(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def strip_markup(value: str | None) -> str:
    if not value:
        return ""
    return normalize_space(BeautifulSoup(value, "html.parser").get_text(" "))


def first_text(values: object) -> str:
    if isinstance(values, list) and values:
        return normalize_space(str(values[0]))
    if isinstance(values, str):
        return normalize_space(values)
    return ""


def normalize_language(value: str | None) -> str:
    if not value:
        return "unknown"
    key = normalize_space(value).lower()
    return LANGUAGE_ALIASES.get(key, "unknown")


def language_from_url(url: str | None) -> str:
    if not url:
        return "unknown"
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    for name in ("lang", "lng", "tlng"):
        for value in params.get(name, []):
            code = normalize_language(value)
            if code != "unknown":
                return code
    path = parsed.path.lower()
    match = re.search(r"(?:/|_)(pt|en|es|fr|de|zh)(?:/|_|\.|\?)", path)
    if match:
        return match.group(1)
    return "unknown"


def detect_language_from_text(text: str) -> str:
    text = normalize_space(text).lower()
    if not text:
        return "unknown"
    if re.search(r"[\u4e00-\u9fff]", text):
        return "zh"
    clean = unicodedata.normalize("NFKD", text)
    clean = "".join(ch for ch in clean if not unicodedata.combining(ch))
    tokens = re.findall(r"[a-z]{2,}", clean)
    if not tokens:
        return "unknown"
    counts = {
        "pt": 0,
        "en": 0,
        "es": 0,
        "fr": 0,
        "de": 0,
    }
    stopwords = {
        "pt": {
            "de",
            "da",
            "do",
            "das",
            "dos",
            "que",
            "para",
            "com",
            "uma",
            "um",
            "em",
            "na",
            "no",
            "saude",
            "educacao",
            "estudo",
            "objetivo",
            "resultados",
            "conclusao",
            "brasil",
        },
        "en": {
            "the",
            "and",
            "of",
            "in",
            "for",
            "with",
            "study",
            "objective",
            "results",
            "conclusion",
            "health",
            "education",
            "brazil",
        },
        "es": {
            "el",
            "los",
            "las",
            "del",
            "que",
            "para",
            "con",
            "una",
            "un",
            "en",
            "salud",
            "educacion",
            "estudio",
            "objetivo",
            "resultados",
            "conclusion",
            "brasil",
        },
        "fr": {
            "le",
            "la",
            "les",
            "des",
            "du",
            "de",
            "et",
            "pour",
            "avec",
            "une",
            "un",
            "dans",
            "sante",
            "education",
            "etude",
            "objectif",
            "resultats",
            "conclusion",
            "recherche",
        },
        "de": {
            "der",
            "die",
            "das",
            "und",
            "von",
            "mit",
            "fur",
            "fuer",
            "eine",
            "ein",
            "im",
            "in",
            "bildung",
            "gesundheit",
            "studie",
            "ziel",
            "ergebnisse",
            "schlussfolgerung",
            "forschung",
        },
    }
    token_set = set(tokens)
    for lang, words in stopwords.items():
        counts[lang] = len(token_set & words)
    best_lang, best_score = max(counts.items(), key=lambda item: item[1])
    if best_score < 2:
        return "unknown"
    return best_lang


def choose_language(*values: str) -> str:
    for value in values:
        code = normalize_language(value)
        if code != "unknown":
            return code
    for value in values:
        code = language_from_url(value)
        if code != "unknown":
            return code
    text_code = detect_language_from_text(" ".join(value for value in values if value))
    return text_code


def slugify(value: str, fallback: str = "artigo", max_length: int = 120) -> str:
    value = normalize_space(value) or fallback
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = re.sub(r"[^\w\s.-]", "", value, flags=re.UNICODE)
    value = re.sub(r"\s+", "_", value).strip("._ ")
    value = re.sub(r"_+", "_", value)
    value = value[:max_length].strip("._ ")
    return value or fallback


def doi_to_filename_piece(doi: str) -> str:
    return slugify(doi.replace("/", "_").replace(".", "_"), "sem_doi", 80)


def parse_article_limit(value: str | int | None) -> int | None:
    if value is None:
        return DEFAULT_ARTICLE_LIMIT
    text = normalize_space(str(value)).lower()
    if not text:
        return DEFAULT_ARTICLE_LIMIT
    if text in UNLIMITED_LIMIT_TEXTS:
        return None
    numeric_text = re.sub(r"[._\s]", "", text)
    if not numeric_text.isdigit():
        raise ValueError("Digite um numero, deixe em branco para 1000, ou escreva 'ilimitado'.")
    number = int(numeric_text)
    if number <= 0:
        return None
    return number


def limit_to_text(limit: int | None) -> str:
    return "ilimitado" if limit is None else str(limit)


def clean_doi(value: str) -> str:
    value = normalize_space(value)
    value = re.sub(r"^doi:\s*", "", value, flags=re.IGNORECASE)
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value, flags=re.IGNORECASE)
    match = re.search(r"10\.\d{4,9}/\S+", value, flags=re.IGNORECASE)
    if not match:
        return value
    return match.group(0).rstrip(" .;,)")


def find_doi(value: str) -> str:
    match = re.search(r"10\.\d{4,9}/\S+", normalize_space(value), flags=re.IGNORECASE)
    return match.group(0).rstrip(" .;,)") if match else ""


def extract_year(value: str | int | None) -> str:
    if value is None:
        return ""
    match = re.search(r"(19|20)\d{2}", str(value))
    return match.group(0) if match else ""


def year_allowed(year: str, year_from: int | None, year_to: int | None) -> bool:
    parsed = extract_year(year)
    if not parsed:
        return True
    value = int(parsed)
    if year_from and value < year_from:
        return False
    if year_to and value > year_to:
        return False
    return True


def first_dict_value(data: dict, names: Iterable[str]) -> str:
    for name in names:
        value = data.get(name)
        if isinstance(value, list):
            value = value[0] if value else ""
        if value:
            return normalize_space(str(value))
    return ""


def first_url(values: Iterable[str]) -> str:
    for value in values:
        value = normalize_space(value)
        if value:
            return value
    return ""


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    for index in range(2, 1000):
        candidate = parent / f"{stem}_{index}{suffix}"
        if not candidate.exists():
            return candidate
    raise FileExistsError(f"Nao foi possivel criar nome unico para {path}")


def article_identity(article: Article) -> str:
    source = (article.source or "base").lower()
    if article.doi:
        return f"{source}:doi:{article.doi.lower()}"
    if article.article_url:
        return f"{source}:url:{article.article_url.split('?')[0].lower()}"
    return f"{source}:title:{article.title.lower()}"


def article_to_session_dict(article: Article) -> dict:
    return {name: getattr(article, name) for name in Article.__dataclass_fields__}


def article_from_session_dict(data: dict) -> Article:
    if not isinstance(data, dict):
        return Article()
    allowed = Article.__dataclass_fields__
    values = {name: data.get(name, field.default) for name, field in allowed.items()}
    return Article(**values)


def data_dir() -> Path:
    # empacotado, a pasta atual pode ser somente leitura (ex.: "/" no macOS)
    if getattr(sys, "frozen", False):
        return Path.home() / "Acervus"
    return Path.cwd()


STYLE_SHEET = """
QGroupBox { font-weight: 600; border: 1px solid #d5dbe3; border-radius: 8px; margin-top: 12px; padding: 10px 8px 8px 8px; background: #ffffff; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; color: #1f4e79; }
QMainWindow, QDialog { background: #f4f6f9; }
QLineEdit, QPlainTextEdit { border: 1px solid #c3ccd8; border-radius: 5px; padding: 4px 6px; background: #ffffff; }
QLineEdit:focus, QPlainTextEdit:focus { border-color: #2b6cb0; }
QPushButton { border: 1px solid #c3ccd8; border-radius: 5px; padding: 6px 16px; background: #ffffff; }
QPushButton:hover { background: #eaf1fa; border-color: #2b6cb0; }
QPushButton:disabled { color: #98a2b0; background: #eef0f3; }
QPushButton#primary { background: #2b6cb0; border-color: #2b6cb0; color: #ffffff; font-weight: 600; }
QPushButton#primary:hover { background: #1f5a96; }
QPushButton#primary:disabled { background: #a8c0dc; border-color: #a8c0dc; }
QHeaderView::section { background: #eef2f7; border: none; border-right: 1px solid #d5dbe3; padding: 6px; font-weight: 600; }
QTableWidget { border: 1px solid #d5dbe3; alternate-background-color: #f7f9fc; }
QProgressBar { border: 1px solid #c3ccd8; border-radius: 5px; text-align: center; background: #ffffff; }
QProgressBar::chunk { background: #7fb0e0; border-radius: 4px; }
"""


def apply_theme(qt_app: QApplication) -> None:
    # mesma aparencia em Windows, Linux e macOS, inclusive com tema escuro do sistema
    qt_app.setStyle("Fusion")
    qt_app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    qt_app.setStyleSheet(STYLE_SHEET)


def resource_path(relative_path: Path | str) -> Path:
    base_path = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
    return base_path / relative_path


def fold_for_matching(value: str | None) -> str:
    text = normalize_space(value).casefold()
    text = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def relevance_tokens(value: str | None) -> list[str]:
    folded = fold_for_matching(value)
    return re.findall(r"[a-z0-9]{2,}|[\u4e00-\u9fff]", folded)


def relevance_term_variants(term: str) -> set[str]:
    variants = {term}
    if len(term) > 4 and term.endswith("s"):
        variants.add(term[:-1])
    if len(term) > 5 and term.endswith("es"):
        variants.add(term[:-2])
    if len(term) > 6 and term.endswith("coes"):
        variants.add(f"{term[:-4]}cao")
    if len(term) > 5 and term.endswith("cao"):
        variants.add(f"{term[:-3]}coes")
    return {variant for variant in variants if len(variant) >= 2}


def term_matches_text(term: str, folded_text: str, token_set: set[str]) -> bool:
    for variant in relevance_term_variants(term):
        if variant in token_set:
            return True
        if len(variant) >= 5 and variant in folded_text:
            return True
    return False


def extract_relevance_terms(value: str | None) -> list[str]:
    terms: list[str] = []
    for token in relevance_tokens(value):
        if token in RELEVANCE_STOPWORDS or token.isdigit():
            continue
        if token not in terms:
            terms.append(token)
    return terms


def group_matches_text(group_terms: set[str], folded_text: str, token_set: set[str]) -> bool:
    return any(term_matches_text(term, folded_text, token_set) for term in group_terms)


def score_article_relevance(article: Article, query: str, keywords: str) -> tuple[int, str, bool]:
    query_text = normalize_space(f"{query} {keywords}")
    terms = extract_relevance_terms(query_text)
    if not terms:
        return 100, "sem termos suficientes para filtrar", True

    title_text = fold_for_matching(article.title)
    abstract_text = fold_for_matching(article.abstract)
    combined_raw = " ".join(
        [
            article.title,
            article.abstract,
            article.journal,
            article.authors,
            article.doi,
            article.article_url,
        ]
    )
    combined_text = fold_for_matching(combined_raw)
    if not combined_text:
        return 0, "metadados vazios", False

    query_folded = fold_for_matching(query_text)
    phrase = fold_for_matching(query)
    title_tokens = set(relevance_tokens(article.title))
    combined_tokens = set(relevance_tokens(combined_raw))
    query_tokens = set(relevance_tokens(query_text))

    title_matches = [term for term in terms if term_matches_text(term, title_text, title_tokens)]
    combined_matches = [term for term in terms if term_matches_text(term, combined_text, combined_tokens)]
    triggered_groups = [
        group
        for group, group_terms in RELEVANCE_SYNONYM_GROUPS.items()
        if group_matches_text(group_terms, query_folded, query_tokens)
    ]
    matched_groups = [
        group
        for group in triggered_groups
        if group_matches_text(RELEVANCE_SYNONYM_GROUPS[group], combined_text, combined_tokens)
    ]
    title_groups = [
        group
        for group in triggered_groups
        if group_matches_text(RELEVANCE_SYNONYM_GROUPS[group], title_text, title_tokens)
    ]

    score = 0
    if len(phrase) >= 8:
        if phrase in title_text:
            score += 24
        elif phrase in abstract_text:
            score += 15
        elif phrase in combined_text:
            score += 8

    direct_coverage = len(set(combined_matches)) / max(len(terms), 1)
    score += int(direct_coverage * 35)
    score += min(28, len(set(title_matches)) * 7)
    score += min(16, max(0, len(set(combined_matches)) - len(set(title_matches))) * 3)

    missing_groups: list[str] = []
    if triggered_groups:
        group_coverage = len(set(matched_groups)) / len(triggered_groups)
        score += int(group_coverage * 45)
        score += min(18, len(set(title_groups)) * 6)
        missing_groups = [group for group in triggered_groups if group not in matched_groups]
        score -= min(30, len(missing_groups) * 10)

    if article.pdf_url:
        score += 3
    if article.doi:
        score += 2
    if not combined_matches and not matched_groups:
        score -= 20

    score = max(0, min(100, score))
    if len(terms) <= 1:
        threshold = 22
    elif len(terms) == 2:
        threshold = 32
    elif triggered_groups and len(triggered_groups) >= 3:
        threshold = 48
    elif triggered_groups:
        threshold = 45
    else:
        threshold = 40
    selected = score >= threshold

    parts: list[str] = []
    if matched_groups:
        labels = [RELEVANCE_GROUP_LABELS.get(group, group) for group in matched_groups]
        parts.append("conceitos: " + ", ".join(labels[:4]))
    if combined_matches:
        parts.append("termos: " + ", ".join(combined_matches[:5]))
    if missing_groups:
        labels = [RELEVANCE_GROUP_LABELS.get(group, group) for group in missing_groups]
        parts.append("faltam: " + ", ".join(labels[:4]))
    if not parts:
        parts.append("poucos sinais dos termos pesquisados")
    return score, "; ".join(parts)[:220], selected


def apply_relevance_to_article(article: Article, query: str, keywords: str) -> Article:
    score, reason, selected = score_article_relevance(article, query, keywords)
    article.relevance_score = score
    article.relevance_reason = reason
    article.auto_selected = selected
    prefix = "Relevancia" if selected else "Baixa relevancia"
    article.status = f"{prefix} {score}: {reason}"
    return article


class SciELOClient:
    def __init__(self, stopped: Callable[[], bool] = lambda: False):
        self.stopped = stopped
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": APP_USER_AGENT,
                "Accept": "application/json, text/html, application/pdf;q=0.9, */*;q=0.8",
            }
        )

    def iter_source(
        self,
        source_key: str,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        if source_key == "scielo":
            yield from self.iter_crossref(query, max_results, year_from, year_to)
        elif source_key == "arxiv":
            yield from self.iter_arxiv(query, max_results, year_from, year_to)
        elif source_key == "doaj":
            yield from self.iter_doaj(query, max_results, year_from, year_to)
        elif source_key == "core":
            yield from self.iter_core(query, max_results, year_from, year_to)
        elif source_key == "google_scholar":
            yield from self.iter_google_scholar(query, max_results, year_from, year_to)
        elif source_key == "bdtd":
            yield from self.iter_vufind(BDTD_SEARCH_URL, "BDTD", query, max_results, year_from, year_to, page_size=20)
        elif source_key == "oasisbr":
            yield from self.iter_vufind(
                OASISBR_SEARCH_URL, "OasisBR", query, max_results, year_from, year_to, page_size=10
            )
        elif source_key == "br_universities":
            yield from self.iter_brazilian_universities(query, max_results, year_from, year_to)
        elif source_key == "institutional_bases":
            yield from self.iter_institutional_bases(query, max_results, year_from, year_to)
        else:
            raise ValueError(f"Base desconhecida: {source_key}")

    def iter_crossref(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        query = normalize_space(query)
        if not query:
            return
        filters = ["prefix:10.1590", "type:journal-article"]
        if year_from:
            filters.append(f"from-pub-date:{year_from}-01-01")
        if year_to:
            filters.append(f"until-pub-date:{year_to}-12-31")
        emitted = 0
        cursor = "*"
        while max_results is None or emitted < max_results:
            remaining = None if max_results is None else max_results - emitted
            rows = CROSSREF_PAGE_SIZE if remaining is None else min(CROSSREF_PAGE_SIZE, max(remaining, 1))
            params = {
                "query": query,
                "filter": ",".join(filters),
                "rows": rows,
                "cursor": cursor,
                "sort": "relevance",
                "order": "desc",
            }
            response = self.session.get(CROSSREF_WORKS_URL, params=params, timeout=45)
            response.raise_for_status()
            data = response.json()
            message = data.get("message", {})
            items = message.get("items", []) or []
            if not items:
                break
            for item in items:
                if max_results is not None and emitted >= max_results:
                    break
                emitted += 1
                yield self.article_from_crossref_item(item)
            # o Crossref pode repetir o mesmo cursor entre paginas; o fim e a pagina incompleta
            cursor = message.get("next-cursor")
            if not cursor or len(items) < rows:
                break

    def get_crossref_by_doi(self, doi: str) -> Article:
        doi = clean_doi(doi)
        response = self.session.get(f"{CROSSREF_WORKS_URL}/{quote(doi, safe='')}", timeout=45)
        response.raise_for_status()
        data = response.json()
        return self.article_from_crossref_item(data.get("message", {}))

    def article_from_crossref_item(self, item: dict) -> Article:
        doi = normalize_space(item.get("DOI", ""))
        title = first_text(item.get("title"))
        journal = first_text(item.get("container-title"))
        year = self._year_from_item(item)
        abstract = strip_markup(item.get("abstract", ""))
        authors = self._authors_from_item(item)
        article_url = normalize_space(item.get("resource", {}).get("primary", {}).get("URL", ""))
        if not article_url:
            article_url = normalize_space(item.get("URL", ""))
        pdf_url = self._pdf_from_crossref_links(item)
        language = choose_language(
            article_url,
            pdf_url,
            normalize_space(item.get("language", "")),
            title,
            abstract,
        )
        return Article(
            title=title or doi or "Artigo SciELO",
            doi=doi,
            year=year,
            language=language,
            journal=journal,
            authors=authors,
            abstract=abstract,
            article_url=article_url,
            pdf_url=pdf_url,
            source="SciELO",
            status="Encontrado",
        )

    def iter_arxiv(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        start = 0
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "arxiv": "http://arxiv.org/schemas/atom",
        }
        while max_results is None or emitted < max_results:
            rows = ARXIV_PAGE_SIZE if max_results is None else min(ARXIV_PAGE_SIZE, max(max_results - emitted, 1))
            params = {
                "search_query": f'all:"{query}"',
                "start": start,
                "max_results": rows,
                "sortBy": "relevance",
                "sortOrder": "descending",
            }
            response = self.session.get(ARXIV_API_URL, params=params, timeout=45)
            response.raise_for_status()
            root = ET.fromstring(response.content)
            entries = root.findall("atom:entry", ns)
            if not entries:
                break
            for entry in entries:
                if max_results is not None and emitted >= max_results:
                    break
                article = self.article_from_arxiv_entry(entry, ns)
                if not year_allowed(article.year, year_from, year_to):
                    continue
                emitted += 1
                yield article
            start += len(entries)
            if len(entries) < rows:
                break
            time.sleep(3.0)  # intervalo pedido pelo arXiv

    def article_from_arxiv_entry(self, entry: ET.Element, ns: dict[str, str]) -> Article:
        title = normalize_space(entry.findtext("atom:title", "", ns))
        abstract = normalize_space(entry.findtext("atom:summary", "", ns))
        article_url = normalize_space(entry.findtext("atom:id", "", ns))
        published = normalize_space(entry.findtext("atom:published", "", ns))
        doi = normalize_space(entry.findtext("arxiv:doi", "", ns))
        journal = normalize_space(entry.findtext("arxiv:journal_ref", "", ns))
        authors = []
        for author in entry.findall("atom:author", ns):
            name = normalize_space(author.findtext("atom:name", "", ns))
            if name:
                authors.append(name)
        pdf_url = ""
        for link in entry.findall("atom:link", ns):
            href = normalize_space(link.attrib.get("href", ""))
            link_type = normalize_space(link.attrib.get("type", "")).lower()
            title_attr = normalize_space(link.attrib.get("title", "")).lower()
            rel = normalize_space(link.attrib.get("rel", "")).lower()
            if "pdf" in link_type or title_attr == "pdf" or href.endswith(".pdf"):
                pdf_url = href
            elif rel == "alternate" and not article_url:
                article_url = href
        return Article(
            title=title or article_url or "Artigo arXiv",
            doi=doi,
            year=extract_year(published),
            language=choose_language(title, abstract, journal),
            journal=journal or "arXiv",
            authors="; ".join(authors),
            abstract=abstract,
            article_url=article_url,
            pdf_url=pdf_url,
            source="arXiv",
            status="Encontrado",
        )

    def iter_doaj(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        page = 1
        while max_results is None or emitted < max_results:
            rows = 100 if max_results is None else min(100, max(max_results - emitted, 1))
            url = f"{DOAJ_ARTICLES_URL}/{quote(query, safe='')}"
            response = self.session.get(url, params={"page": page, "pageSize": rows}, timeout=45)
            response.raise_for_status()
            data = response.json()
            items = data.get("results", []) or []
            if not items:
                break
            for item in items:
                if max_results is not None and emitted >= max_results:
                    break
                article = self.article_from_doaj_item(item)
                if not year_allowed(article.year, year_from, year_to):
                    continue
                emitted += 1
                yield article
            if len(items) < rows:
                break
            page += 1
            time.sleep(0.15)

    def article_from_doaj_item(self, item: dict) -> Article:
        bib = item.get("bibjson", {}) or {}
        journal_data = bib.get("journal", {}) or {}
        links = bib.get("link", []) or []
        identifiers = bib.get("identifier", []) or []
        doi = ""
        for identifier in identifiers:
            if normalize_space(identifier.get("type", "")).lower() == "doi":
                doi = clean_doi(identifier.get("id", ""))
                break
        article_url = ""
        pdf_url = ""
        for link in links:
            url = normalize_space(link.get("url", ""))
            content_type = normalize_space(link.get("content_type", "")).lower()
            if not url:
                continue
            if not article_url:
                article_url = url
            if "pdf" in content_type or ".pdf" in url.lower() or "format=pdf" in url.lower():
                pdf_url = url
        authors = "; ".join(
            normalize_space(author.get("name", "")) for author in bib.get("author", []) or [] if author.get("name")
        )
        title = normalize_space(bib.get("title", ""))
        abstract = strip_markup(bib.get("abstract", ""))
        journal_language = first_text(journal_data.get("language"))
        return Article(
            title=title or article_url or "Artigo DOAJ",
            doi=doi,
            year=extract_year(bib.get("year", "")),
            language=choose_language(journal_language, title, abstract, article_url),
            journal=normalize_space(journal_data.get("title", "")),
            authors=authors,
            abstract=abstract,
            article_url=article_url,
            pdf_url=pdf_url,
            source="DOAJ",
            status="Encontrado",
        )

    def iter_core(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        offset = 0
        while max_results is None or emitted < max_results:
            rows = 100 if max_results is None else min(100, max(max_results - emitted, 1))
            params = {"q": query, "limit": rows, "offset": offset}
            response = self.session.get(CORE_WORKS_URL, params=params, timeout=45)
            response.raise_for_status()
            data = response.json()
            items = data.get("results", []) or []
            if not items:
                break
            for item in items:
                if max_results is not None and emitted >= max_results:
                    break
                article = self.article_from_core_item(item)
                if not year_allowed(article.year, year_from, year_to):
                    continue
                emitted += 1
                yield article
            if len(items) < rows:
                break
            offset += len(items)
            time.sleep(0.15)

    def article_from_core_item(self, item: dict) -> Article:
        authors = "; ".join(
            normalize_space(author.get("name", "")) for author in item.get("authors", []) or [] if author.get("name")
        )
        journals = item.get("journals", []) or []
        journal = ""
        if journals and isinstance(journals[0], dict):
            journal = first_dict_value(journals[0], ("title", "name"))
        doi = clean_doi(normalize_space(item.get("doi", "") or ""))
        display_links = [link.get("url", "") for link in item.get("links", []) or [] if isinstance(link, dict)]
        article_url = first_url(display_links + [item.get("downloadUrl", "")])
        pdf_url = normalize_space(item.get("downloadUrl", ""))
        title = normalize_space(item.get("title", ""))
        abstract = strip_markup(item.get("abstract", ""))
        return Article(
            title=title or article_url or "Documento CORE",
            doi=doi,
            year=extract_year(item.get("yearPublished", "") or item.get("publishedDate", "")),
            language=choose_language(title, abstract, article_url),
            journal=journal
            or first_text(
                [provider.get("name") for provider in item.get("dataProviders", []) or [] if isinstance(provider, dict)]
            ),
            authors=authors,
            abstract=abstract,
            article_url=article_url,
            pdf_url=pdf_url,
            source="CORE",
            status="Encontrado",
        )

    def iter_google_scholar(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        start = 0
        page_size = 10
        while max_results is None or emitted < max_results:
            rows = page_size if max_results is None else min(page_size, max(max_results - emitted, 1))
            params = {
                "q": query,
                "hl": "pt-BR",
                "num": rows,
                "as_sdt": "0,5",
                "start": start,
            }
            if year_from:
                params["as_ylo"] = year_from
            if year_to:
                params["as_yhi"] = year_to
            response = self.session.get(GOOGLE_SCHOLAR_URL, params=params, timeout=45)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            if self._google_blocked(soup):
                raise RuntimeError("Google Acadêmico bloqueou a consulta automatizada nesta sessão.")
            items = soup.select(".gs_r.gs_or.gs_scl")
            if not items:
                break
            for item in items:
                if max_results is not None and emitted >= max_results:
                    break
                article = self.article_from_google_scholar_item(item)
                if not article.title:
                    continue
                if not year_allowed(article.year, year_from, year_to):
                    continue
                emitted += 1
                yield article
            if len(items) < rows:
                break
            start += len(items)
            time.sleep(1.0)

    def article_from_google_scholar_item(self, item: BeautifulSoup) -> Article:
        title_node = item.select_one(".gs_ri h3.gs_rt a")
        title_container = item.select_one(".gs_ri h3.gs_rt")
        title = normalize_space(
            title_node.get_text(" ") if title_node else title_container.get_text(" ") if title_container else ""
        )
        article_url = normalize_space(title_node.get("href", "") if title_node else "")
        pdf_node = item.select_one(".gs_ggs a")
        pdf_url = normalize_space(pdf_node.get("href", "") if pdf_node else "")
        if ".pdf" not in pdf_url.lower():
            pdf_url = article_url if ".pdf" in article_url.lower() else ""
        meta_text = normalize_space(item.select_one(".gs_a").get_text(" ") if item.select_one(".gs_a") else "")
        abstract = normalize_space(item.select_one(".gs_rs").get_text(" ") if item.select_one(".gs_rs") else "")
        return Article(
            title=title,
            doi="",
            year=extract_year(meta_text),
            language=choose_language(title, abstract, meta_text, article_url),
            journal=meta_text,
            authors=meta_text.split(" - ", 1)[0] if " - " in meta_text else "",
            abstract=abstract,
            article_url=article_url,
            pdf_url=pdf_url,
            source="Google Acadêmico",
            status="Encontrado",
        )

    @staticmethod
    def _google_blocked(soup: BeautifulSoup) -> bool:
        text = soup.get_text(" ").lower()
        return "captcha" in text or "unusual traffic" in text or "tráfego incomum" in text

    def iter_vufind(
        self,
        search_url: str,
        source_label: str,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
        page_size: int = 20,
    ) -> Iterable[Article]:
        emitted = 0
        page = 1
        while max_results is None or emitted < max_results:
            rows = page_size if max_results is None else min(page_size, max(max_results - emitted, 1))
            response = self.session.get(
                search_url,
                params={"lookfor": query, "type": "AllFields", "limit": rows, "page": page},
                timeout=45,
            )
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            if "verificando seu navegador" in soup.get_text(" ").lower():
                raise RuntimeError(f"{source_label} solicitou verificacao de navegador e bloqueou a automacao.")
            items = soup.select("div.result")
            if not items:
                break
            for item in items:
                if max_results is not None and emitted >= max_results:
                    break
                article = self.article_from_vufind_item(item, response.url, source_label)
                if not article.title:
                    continue
                if not year_allowed(article.year, year_from, year_to):
                    continue
                emitted += 1
                yield article
            if len(items) < rows:
                break
            page += 1
            time.sleep(0.3)

    def article_from_vufind_item(self, item: BeautifulSoup, base_url: str, source_label: str) -> Article:
        title_node = item.select_one("a.title, .title a")
        title = normalize_space(title_node.get_text(" ") if title_node else "")
        record_url = (
            requests.compat.urljoin(base_url, title_node.get("href", ""))
            if title_node and title_node.get("href")
            else ""
        )
        fulltext_node = item.select_one("a.fulltext")
        fulltext_url = (
            requests.compat.urljoin(base_url, fulltext_node.get("href", ""))
            if fulltext_node and fulltext_node.get("href")
            else ""
        )
        pdf_url = fulltext_url if ".pdf" in fulltext_url.lower() else ""
        body_text = normalize_space(item.get_text(" "))
        authors = ""
        author_node = item.select_one(".author, .result-author")
        if author_node:
            authors = normalize_space(author_node.get_text(" "))
            authors = re.sub(r"\bpor\b", "", authors, flags=re.IGNORECASE).strip(" :-")
        format_node = item.select_one(".format")
        source_type = normalize_space(format_node.get_text(" ") if format_node else "")
        z3988 = item.select_one(".Z3988")
        z3988_text = normalize_space(z3988.get("title", "") if z3988 else "")
        language = choose_language(z3988_text, title, body_text, fulltext_url)
        return Article(
            title=title,
            doi=find_doi(z3988_text),
            year=extract_year(body_text),
            language=language,
            journal=source_type,
            authors=authors,
            abstract="",
            article_url=fulltext_url or record_url,
            pdf_url=pdf_url,
            source=source_label,
            status="Encontrado",
        )

    def iter_brazilian_universities(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        repositories = list(BRAZILIAN_UNIVERSITY_REPOSITORIES)
        random.shuffle(repositories)
        per_repository_limit = 8 if max_results is None else min(8, max(max_results, 1))
        seen: set[str] = set()
        for repository in repositories:
            if self.stopped() or (max_results is not None and emitted >= max_results):
                break
            try:
                articles = self.iter_university_repository(
                    repository,
                    query,
                    per_repository_limit,
                    year_from,
                    year_to,
                )
                for article in articles:
                    if max_results is not None and emitted >= max_results:
                        break
                    identity = article_identity(article)
                    if identity in seen:
                        continue
                    seen.add(identity)
                    emitted += 1
                    yield article
            except requests.RequestException:
                continue
            except Exception:
                continue

    def iter_institutional_bases(
        self,
        query: str,
        max_results: int | None = 30,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        repositories = [repository for repository in INSTITUTIONAL_REPOSITORIES if repository.get("searchable", True)]
        random.shuffle(repositories)
        per_repository_limit = 10 if max_results is None else min(10, max(max_results, 1))
        seen: set[str] = set()
        for repository in repositories:
            if self.stopped() or (max_results is not None and emitted >= max_results):
                break
            try:
                if repository.get("search_kind") == "vufind":
                    articles = self.iter_vufind(
                        repository.get("search_url", repository["url"]),
                        repository["label"],
                        query,
                        per_repository_limit,
                        year_from,
                        year_to,
                        page_size=10,
                    )
                else:
                    articles = self.iter_university_repository(
                        repository,
                        query,
                        per_repository_limit,
                        year_from,
                        year_to,
                    )
                for article in articles:
                    if max_results is not None and emitted >= max_results:
                        break
                    article.source_key = "institutional_bases"
                    article.source = article.source or repository["label"]
                    identity = article_identity(article)
                    if identity in seen:
                        continue
                    seen.add(identity)
                    emitted += 1
                    yield article
            except requests.RequestException:
                continue
            except Exception:
                continue

    def iter_university_repository(
        self,
        repository: dict[str, str],
        query: str,
        max_results: int,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        found = False
        try:
            for article in self.iter_dspace_rest_repository(repository, query, max_results, year_from, year_to):
                found = True
                yield article
        except requests.RequestException:
            found = False
        except ValueError:
            found = False
        if found:
            return
        yield from self.iter_repository_html_search(repository, query, max_results, year_from, year_to)

    def iter_dspace_rest_repository(
        self,
        repository: dict[str, str],
        query: str,
        max_results: int,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        base_url = repository["url"].rstrip("/")
        search_url = requests.compat.urljoin(f"{base_url}/", "server/api/discover/search/objects")
        rows = min(max_results, 10)
        response = self.session.get(search_url, params={"query": query, "size": rows, "page": 0}, timeout=35)
        if response.status_code == 404:
            return
        response.raise_for_status()
        data = response.json()
        objects = self._dspace_rest_objects(data)
        emitted = 0
        for raw_item in objects:
            if emitted >= max_results:
                break
            article = self.article_from_dspace_rest_item(repository, raw_item)
            if not article.title:
                continue
            if not year_allowed(article.year, year_from, year_to):
                continue
            emitted += 1
            yield article

    @staticmethod
    def _dspace_rest_objects(data: dict) -> list[dict]:
        embedded = data.get("_embedded", {}) or {}
        search_result = embedded.get("searchResult", {}) or {}
        result_embedded = search_result.get("_embedded", {}) or {}
        objects = result_embedded.get("objects") or embedded.get("objects") or []
        items: list[dict] = []
        for obj in objects:
            if not isinstance(obj, dict):
                continue
            obj_embedded = obj.get("_embedded", {}) or {}
            item = obj_embedded.get("indexableObject") or obj_embedded.get("item") or obj
            if isinstance(item, dict):
                items.append(item)
        return items

    def article_from_dspace_rest_item(self, repository: dict[str, str], item: dict) -> Article:
        metadata = item.get("metadata", {}) or {}
        title = self._metadata_first(metadata, "dc.title", "dcterms.title", "title")
        abstract = self._metadata_first(metadata, "dc.description.abstract", "dcterms.abstract", "description")
        authors = "; ".join(
            self._metadata_values(metadata, "dc.contributor.author", "dc.creator", "dcterms.creator")[:8]
        )
        doi = clean_doi(self._metadata_first(metadata, "dc.identifier.doi", "dc.identifier"))
        article_url = self._metadata_first(metadata, "dc.identifier.uri", "dcterms.identifier")
        if not article_url:
            links = item.get("_links", {}) or {}
            article_url = normalize_space((links.get("self", {}) or {}).get("href", ""))
        language = choose_language(
            self._metadata_first(metadata, "dc.language.iso", "dc.language", "dcterms.language"),
            title,
            abstract,
            article_url,
        )
        return Article(
            title=title or article_url,
            doi=doi,
            year=extract_year(self._metadata_first(metadata, "dc.date.issued", "dc.date.available", "dcterms.issued")),
            language=language,
            journal="Repositorio institucional",
            authors=authors,
            abstract=abstract,
            article_url=article_url,
            pdf_url="",
            source=repository["label"],
            source_key="br_universities",
            status="Encontrado",
        )

    @staticmethod
    def _metadata_values(metadata: dict, *keys: str) -> list[str]:
        values: list[str] = []
        for key in keys:
            for item in metadata.get(key, []) or []:
                if isinstance(item, dict):
                    value = normalize_space(item.get("value", ""))
                else:
                    value = normalize_space(str(item))
                if value and value not in values:
                    values.append(value)
        return values

    @classmethod
    def _metadata_first(cls, metadata: dict, *keys: str) -> str:
        values = cls._metadata_values(metadata, *keys)
        return values[0] if values else ""

    def iter_repository_html_search(
        self,
        repository: dict[str, str],
        query: str,
        max_results: int,
        year_from: int | None = None,
        year_to: int | None = None,
    ) -> Iterable[Article]:
        emitted = 0
        for search_url, params in self.repository_search_candidates(repository, query, max_results):
            if emitted >= max_results:
                break
            response = self.session.get(search_url, params=params, timeout=35, allow_redirects=True)
            if response.status_code in (403, 404, 410):
                continue
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            items = self.repository_result_items(soup, max_results)
            if not items:
                continue
            for item in items:
                if emitted >= max_results:
                    break
                article = self.article_from_repository_html_item(repository, item, response.url)
                if not article.title or self._repository_title_noise(article.title):
                    continue
                if not year_allowed(article.year, year_from, year_to):
                    continue
                emitted += 1
                yield article
            if emitted:
                break
            time.sleep(0.2)

    @staticmethod
    def repository_search_candidates(repository: dict[str, str], query: str, rows: int) -> list[tuple[str, dict]]:
        custom_candidates = repository.get("search_candidates")
        if custom_candidates:
            candidates = []
            for url, params in custom_candidates:
                resolved_params = {
                    key: str(value).replace("{query}", query).replace("{rows}", str(rows))
                    for key, value in params.items()
                }
                candidates.append((url, resolved_params))
            return candidates
        base_url = repository["url"]
        base = base_url.rstrip("/") + "/"
        return [
            (
                requests.compat.urljoin(base, "simple-search"),
                {"query": query, "rpp": rows, "sort_by": "score", "order": "desc"},
            ),
            (requests.compat.urljoin(base, "discover"), {"query": query, "rpp": rows}),
            (requests.compat.urljoin(base, "search"), {"query": query}),
            (requests.compat.urljoin(base, "search"), {"q": query}),
            (requests.compat.urljoin(base, "buscar"), {"q": query}),
            (requests.compat.urljoin(base, "pesquisa"), {"q": query}),
            (base, {"query": query}),
            (base, {"q": query}),
        ]

    @staticmethod
    def repository_result_items(soup: BeautifulSoup, limit: int) -> list[BeautifulSoup]:
        selectors = [
            "li.ds-artifact-item",
            "div.ds-artifact-item",
            "div.artifact-description",
            "div.discovery-result",
            "div.search-result",
            "li.search-result",
            "li.list-group-item",
            "div.media",
            "article",
            ".result",
            ".resultado",
            ".record",
            ".item",
        ]
        for selector in selectors:
            items = soup.select(selector)
            if items:
                return items[:limit]
        links = []
        seen: set[str] = set()
        for link in soup.select("a[href]"):
            href = normalize_space(link.get("href", ""))
            text = normalize_space(link.get_text(" "))
            if not href or not text:
                continue
            href_lower = href.lower()
            if not any(
                piece in href_lower
                for piece in (
                    "/handle/",
                    "/items/",
                    "/bitstream/",
                    ".pdf",
                    "teses",
                    "record",
                    "resource",
                    "aulas",
                    "obra",
                    "portal",
                )
            ):
                continue
            key = href.split("?", 1)[0]
            if key in seen:
                continue
            seen.add(key)
            links.append(link)
            if len(links) >= limit:
                break
        return links

    def article_from_repository_html_item(
        self,
        repository: dict[str, str],
        item: BeautifulSoup,
        base_url: str,
    ) -> Article:
        title_node = (
            item
            if getattr(item, "name", "") == "a"
            else item.select_one(
                "a[href*='/handle/'], a[href*='/items/'], a[href*='teses'], a[href*='record'], "
                "a[href*='resource'], a[href*='aulas'], a[href*='obra'], h4 a, h3 a, h2 a, "
                ".artifact-title a, .item-title a, a.title"
            )
        )
        title = normalize_space(title_node.get_text(" ") if title_node else "")
        article_url = (
            requests.compat.urljoin(base_url, title_node.get("href", ""))
            if title_node and title_node.get("href")
            else ""
        )
        body_text = normalize_space(item.get_text(" "))
        pdf_url = ""
        for link in item.select("a[href]"):
            href = normalize_space(link.get("href", ""))
            href_lower = href.lower()
            if ".pdf" in href_lower or "/bitstream/" in href_lower or "/bitstreams/" in href_lower:
                pdf_url = requests.compat.urljoin(base_url, href)
                break
        if not pdf_url and article_url.lower().endswith(".pdf"):
            pdf_url = article_url
        authors = ""
        author_node = item.select_one(".author, .authors, .dc_contributor_author, .metadataFieldValue")
        if author_node:
            authors = normalize_space(author_node.get_text(" "))
        return Article(
            title=title,
            doi=find_doi(body_text),
            year=extract_year(body_text),
            language=choose_language(title, body_text, article_url, pdf_url),
            journal="Repositorio institucional",
            authors=authors,
            abstract=body_text[:1200],
            article_url=article_url or pdf_url,
            pdf_url=pdf_url,
            source=repository["label"],
            source_key="br_universities",
            status="Encontrado",
        )

    @staticmethod
    def _repository_title_noise(title: str) -> bool:
        folded = fold_for_matching(title)
        if len(folded) < 5:
            return True
        noise = {
            "home",
            "login",
            "entrar",
            "buscar",
            "pesquisar",
            "repositorio",
            "repositorio institucional",
            "comunidades",
            "colecoes",
            "estatisticas",
            "submissao",
        }
        return folded in noise

    def article_from_url_or_doi(self, value: str) -> Article:
        value = normalize_space(value)
        if not value:
            raise ValueError("URL/DOI vazio")
        if self._looks_like_doi(value):
            article = self.get_crossref_by_doi(value)
            return self.enrich_from_article_page(article)
        article = Article(article_url=value, title=value, source="URL manual", status="Encontrado")
        return self.enrich_from_article_page(article)

    def enrich_from_article_page(self, article: Article) -> Article:
        if not article.article_url:
            return article
        try:
            response = self.session.get(article.article_url, timeout=45, allow_redirects=True)
            response.raise_for_status()
        except requests.RequestException:
            return article
        content_type = response.headers.get("Content-Type", "")
        if "application/pdf" in content_type.lower():
            article.pdf_url = response.url
            article.article_url = article.article_url or response.url
            return article
        soup = BeautifulSoup(response.text, "html.parser")
        article.article_url = response.url or article.article_url
        meta = self._meta_map(soup)
        article.title = (
            article.title if article.title and article.title != article.article_url else meta.get("citation_title", "")
        )
        article.journal = article.journal or meta.get("citation_journal_title", "") or meta.get("citation_source", "")
        article.doi = article.doi or meta.get("citation_doi", "")
        article.year = article.year or self._year_from_meta(meta)
        meta_pdf = meta.get("citation_pdf_url", "")
        if meta_pdf:
            meta_pdf = requests.compat.urljoin(article.article_url, meta_pdf)
        article.pdf_url = article.pdf_url or meta_pdf or self._pdf_from_soup(soup, article.article_url)
        article.language = choose_language(
            meta.get("citation_language", ""),
            article.article_url,
            article.pdf_url,
            article.title,
            article.abstract,
        )
        authors = [
            normalize_space(tag.get("content"))
            for tag in soup.find_all("meta", attrs={"name": "citation_author"})
            if tag.get("content")
        ]
        if authors and not article.authors:
            article.authors = "; ".join(authors)
        if not article.abstract:
            abstract_node = soup.select_one(".abstract, section.abstract, [id*='abstract']")
            if abstract_node:
                article.abstract = normalize_space(abstract_node.get_text(" "))
        return article

    def download_pdf(self, article: Article, output_dir: Path, overwrite: bool = False) -> Path:
        if not article.pdf_url:
            article = self.enrich_from_article_page(article)
        if not article.pdf_url:
            raise RuntimeError("PDF nao encontrado para este artigo.")
        with self.session.get(article.pdf_url, stream=True, timeout=90, allow_redirects=True) as response:
            response.raise_for_status()
            lang_code = article.language if article.language in LANGUAGE_FOLDERS else "unknown"
            folder = output_dir / LANGUAGE_FOLDERS[lang_code]
            folder.mkdir(parents=True, exist_ok=True)
            year_piece = f"_{article.year}" if article.year else ""
            doi_piece = f"_{doi_to_filename_piece(article.doi)}" if article.doi else ""
            filename = f"{slugify(article.title, 'artigo', 100)}{year_piece}{doi_piece}.pdf"
            target = folder / filename
            if target.exists() and not overwrite:
                target = unique_path(target)
            # grava em arquivo temporario: falha ou HTML nao destroi um PDF existente
            partial = target.with_name(target.name + ".part")
            try:
                head = b""
                with partial.open("wb") as handle:
                    for chunk in response.iter_content(chunk_size=1024 * 128):
                        if self.stopped():
                            raise RuntimeError("Download interrompido.")
                        if len(head) < 1024:
                            head += chunk[: 1024 - len(head)]
                        handle.write(chunk)
                if b"%PDF" not in head:
                    raise RuntimeError("O link retornou conteudo que nao parece PDF.")
                partial.replace(target)
            finally:
                partial.unlink(missing_ok=True)
        self._write_metadata(article, target)
        return target

    @staticmethod
    def _looks_like_doi(value: str) -> bool:
        cleaned = clean_doi(value).lower()
        return bool(re.match(r"^10\.\d{4,9}/\S+$", cleaned))

    @staticmethod
    def _year_from_item(item: dict) -> str:
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = item.get(key, {}).get("date-parts", [])
            if parts and parts[0] and parts[0][0]:
                return str(parts[0][0])
        return ""

    @staticmethod
    def _year_from_meta(meta: dict[str, str]) -> str:
        for key in ("citation_publication_date", "citation_online_date", "citation_date"):
            value = meta.get(key, "")
            match = re.search(r"(19|20)\d{2}", value)
            if match:
                return match.group(0)
        return ""

    @staticmethod
    def _authors_from_item(item: dict) -> str:
        names = []
        for author in item.get("author", []) or []:
            given = normalize_space(author.get("given", ""))
            family = normalize_space(author.get("family", ""))
            name = normalize_space(f"{given} {family}")
            if name:
                names.append(name)
        return "; ".join(names)

    @staticmethod
    def _pdf_from_crossref_links(item: dict) -> str:
        for link in item.get("link", []) or []:
            url = normalize_space(link.get("URL", ""))
            content_type = normalize_space(link.get("content-type", "")).lower()
            if not url:
                continue
            if "pdf" in content_type or ".pdf" in url.lower() or "format=pdf" in url.lower():
                return url
        return ""

    @staticmethod
    def _meta_map(soup: BeautifulSoup) -> dict[str, str]:
        meta: dict[str, str] = {}
        for tag in soup.find_all("meta"):
            name = tag.get("name") or tag.get("property")
            content = tag.get("content")
            if name and content:
                meta[normalize_space(name).lower()] = normalize_space(content)
        return meta

    @staticmethod
    def _pdf_from_soup(soup: BeautifulSoup, base_url: str) -> str:
        candidates = []
        for link in soup.find_all("a", href=True):
            href = normalize_space(link.get("href"))
            text = normalize_space(link.get_text(" ")).lower()
            if not href:
                continue
            if ".pdf" in href.lower() or "format=pdf" in href.lower() or "pdf" in text:
                candidates.append(requests.compat.urljoin(base_url, href))
        return candidates[0] if candidates else ""

    @staticmethod
    def _write_metadata(article: Article, pdf_path: Path) -> None:
        downloaded_at = datetime.now().isoformat(timespec="seconds")
        index_path = pdf_path.parent.parent / "indice_artigos.csv"
        exists = index_path.exists()
        with index_path.open("a", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "downloaded_at",
                    "source",
                    "language",
                    "title",
                    "year",
                    "journal",
                    "doi",
                    "article_url",
                    "pdf_url",
                    "pdf_file",
                    "relevance_score",
                    "relevance_reason",
                ],
            )
            if not exists:
                writer.writeheader()
            writer.writerow(
                {
                    "downloaded_at": downloaded_at,
                    "source": article.source,
                    "language": article.language,
                    "title": article.title,
                    "year": article.year,
                    "journal": article.journal,
                    "doi": article.doi,
                    "article_url": article.article_url,
                    "pdf_url": article.pdf_url,
                    "pdf_file": str(pdf_path),
                    "relevance_score": article.relevance_score,
                    "relevance_reason": article.relevance_reason,
                }
            )


class SearchWorker(QObject):
    found = Signal(object)
    status = Signal(str)
    error = Signal(str)
    progress = Signal(int, int)
    finished = Signal(list)

    def __init__(
        self,
        query: str,
        keywords: str,
        max_results: int | None,
        year_from: int,
        year_to: int,
        selected_sources: list[str],
    ):
        super().__init__()
        self.query = query
        self.keywords = keywords
        self.max_results = max_results
        self.year_from = year_from if year_from > 0 else None
        self.year_to = year_to if year_to > 0 else None
        self.selected_sources = selected_sources
        self._stop = False

    def stop(self) -> None:
        self._stop = True

    def limit_reached(self, count: int) -> bool:
        return self.max_results is not None and count >= self.max_results

    def run(self) -> None:
        client = SciELOClient(stopped=lambda: self._stop)
        query = normalize_space(f"{self.query} {self.keywords}")
        seen: set[str] = set()
        results: list[Article] = []
        sources = [source for source in self.selected_sources if source in SOURCE_LABELS]
        if not sources:
            self.error.emit("Nenhuma base de busca foi selecionada.")
            self.finished.emit(results)
            return
        random.shuffle(sources)
        self.status.emit("Ordem aleatoria das bases: " + ", ".join(SOURCE_LABELS[source] for source in sources))
        try:
            self.status.emit(f"Buscando: {query}")
            active = [
                (source, iter(client.iter_source(source, query, None, self.year_from, self.year_to)))
                for source in sources
            ]
            while active and not self._stop and not self.limit_reached(len(results)):
                random.shuffle(active)
                next_active = []
                for source, iterator in active:
                    if self._stop or self.limit_reached(len(results)):
                        break
                    label = SOURCE_LABELS.get(source, source)
                    try:
                        article = next(iterator)
                    except StopIteration:
                        continue
                    except Exception as exc:
                        self.error.emit(f"{label}: {exc}")
                        continue
                    next_active.append((source, iterator))
                    identity = article_identity(article)
                    if identity in seen:
                        continue
                    if not article.pdf_url or article.language == "unknown":
                        try:
                            article = client.enrich_from_article_page(article)
                        except Exception as exc:
                            self.error.emit(f"{label}: nao foi possivel ler a pagina ({exc})")
                    article = apply_relevance_to_article(article, self.query, self.keywords)
                    seen.add(identity)
                    results.append(article)
                    self.found.emit(article)
                    self.progress.emit(len(results), self.max_results or 0)
                    time.sleep(0.05)
                active = next_active
        except requests.RequestException as exc:
            self.error.emit(f"Erro de rede durante a busca: {exc}")
        except Exception as exc:
            self.error.emit(f"Erro durante a busca: {exc}")
        finally:
            self.finished.emit(results)


class ImportWorker(QObject):
    found = Signal(object)
    status = Signal(str)
    error = Signal(str)
    finished = Signal(list)

    def __init__(self, identifiers: list[str]):
        super().__init__()
        self.identifiers = identifiers
        self._stop = False

    def stop(self) -> None:
        self._stop = True

    def run(self) -> None:
        client = SciELOClient()
        articles: list[Article] = []
        try:
            for index, value in enumerate(self.identifiers, start=1):
                if self._stop:
                    break
                self.status.emit(f"Importando ({index}/{len(self.identifiers)}): {value}")
                try:
                    article = client.article_from_url_or_doi(value)
                except Exception as exc:
                    self.error.emit(f"Falha ao importar {value}: {exc}")
                    continue
                articles.append(article)
                self.found.emit(article)
                time.sleep(0.15)
        finally:
            self.finished.emit(articles)


class DownloadWorker(QObject):
    status = Signal(str)
    error = Signal(str)
    progress = Signal(int, int)
    article_done = Signal(int, str)
    finished = Signal(int)

    def __init__(
        self, articles_with_rows: list[tuple[int, Article]], output_dir: Path, delay_seconds: int, overwrite: bool
    ):
        super().__init__()
        self.articles_with_rows = articles_with_rows
        self.output_dir = output_dir
        self.delay_seconds = delay_seconds
        self.overwrite = overwrite
        self._stop = False

    def stop(self) -> None:
        self._stop = True

    def run(self) -> None:
        client = SciELOClient(stopped=lambda: self._stop)
        done = 0
        total = len(self.articles_with_rows)
        for position, (row, article) in enumerate(self.articles_with_rows, start=1):
            if self._stop:
                break
            try:
                self.status.emit(f"Baixando ({position}/{total}): {article.title}")
                path = client.download_pdf(article, self.output_dir, self.overwrite)
                done += 1
                self.article_done.emit(row, f"Baixado: {path.name}")
            except Exception as exc:
                self.article_done.emit(row, f"Erro: {exc}")
                self.error.emit(f"{article.title}: {exc}")
            self.progress.emit(position, total)
            if not self._stop and self.delay_seconds > 0 and position < total:
                time.sleep(self.delay_seconds)
        self.finished.emit(done)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Acervus {APP_VERSION}")
        icon_path = resource_path(APP_ICON_RELATIVE_PATH)
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1280, 820)
        self.settings = QSettings("BaixarArtigos", "SciELODownloader")  # nome antigo, preserva preferencias
        self.articles: list[Article] = []
        self.visible_articles: list[Article] = []
        self.downloading: list[Article] = []
        self.article_original_order: dict[str, int] = {}
        self.next_original_order = 0
        self.year_sort_state = "original"
        self.source_sort_state = "original"
        self.search_thread: QThread | None = None
        self.search_worker: SearchWorker | None = None
        self.import_thread: QThread | None = None
        self.import_worker: ImportWorker | None = None
        self.download_thread: QThread | None = None
        self.download_worker: DownloadWorker | None = None
        self.current_session_path: Path | None = None
        self._build_ui()
        self._load_settings()

    def closeEvent(self, event) -> None:
        self._save_settings()
        running = [
            (worker, thread)
            for worker, thread in (
                (self.search_worker, self.search_thread),
                (self.import_worker, self.import_thread),
                (self.download_worker, self.download_thread),
            )
            if worker and thread
        ]
        if running:
            self.hide()
        for worker, thread in running:
            worker.stop()
            thread.quit()
            thread.wait()
        super().closeEvent(event)

    def _build_ui(self) -> None:
        central = QWidget()
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        top_grid = QGridLayout()
        top_grid.addWidget(self._build_search_group(), 0, 0, 1, 2)
        top_grid.addWidget(self._build_sources_group(), 1, 0)
        top_grid.addWidget(self._build_output_group(), 1, 1)
        main_layout.addLayout(top_grid)

        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(self._build_tabs())
        splitter.addWidget(self._build_log_group())
        splitter.setSizes([580, 180])
        main_layout.addWidget(splitter, 1)

        main_layout.addLayout(self._build_bottom_bar())
        self.setCentralWidget(central)
        self._build_menu()

    def _build_search_group(self) -> QGroupBox:
        group = QGroupBox("Pesquisa")
        layout = QGridLayout(group)
        self.query_input = QLineEdit()
        self.query_input.setPlaceholderText("Ex.: educação inclusiva, saúde mental, agricultura de precisão")
        self.keywords_input = QLineEdit()
        self.keywords_input.setPlaceholderText("Sinônimos ou termos adicionais, separados por vírgula")
        self.max_results_input = QLineEdit()
        self.max_results_input.setPlaceholderText("Padrão: 1000")
        self.max_results_input.setToolTip("Digite um número, deixe em branco para 1000, ou escreva 'ilimitado'.")
        self.max_results_input.setFixedWidth(150)
        self.year_from_spin = QSpinBox()
        self.year_from_spin.setRange(0, 2100)
        self.year_from_spin.setSpecialValueText("Sem início")
        self.year_from_spin.setFixedWidth(110)
        self.year_to_spin = QSpinBox()
        self.year_to_spin.setRange(0, 2100)
        self.year_to_spin.setSpecialValueText("Sem fim")
        self.year_to_spin.setFixedWidth(110)
        self.language_checkboxes: dict[str, QCheckBox] = {}
        for language_code, label in LANGUAGE_LABELS.items():
            checkbox = QCheckBox(label)
            checkbox.setChecked(language_code != "unknown")
            checkbox.stateChanged.connect(self.apply_language_filter)
            self.language_checkboxes[language_code] = checkbox
        language_layout = QHBoxLayout()
        language_layout.setSpacing(12)
        for language_code in ("pt", "en", "es", "fr", "zh", "de", "unknown"):
            language_layout.addWidget(self.language_checkboxes[language_code])
        language_layout.addStretch(1)

        limits_layout = QHBoxLayout()
        limits_layout.setContentsMargins(0, 0, 0, 0)
        limits_layout.setSpacing(8)
        limits_layout.addWidget(QLabel("Quantidade"))
        limits_layout.addWidget(self.max_results_input)
        limits_layout.addSpacing(14)
        limits_layout.addWidget(QLabel("Ano inicial"))
        limits_layout.addWidget(self.year_from_spin)
        limits_layout.addSpacing(14)
        limits_layout.addWidget(QLabel("Ano final"))
        limits_layout.addWidget(self.year_to_spin)
        limits_layout.addStretch(1)

        self.search_button = QPushButton("Pesquisar")
        self.search_button.setObjectName("primary")
        self.search_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_FileDialogContentsView))
        self.search_button.clicked.connect(self.start_search)
        self.stop_button = QPushButton("Parar")
        self.stop_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserStop))
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self.stop_current_work)

        layout.addWidget(QLabel("Termos"), 0, 0)
        layout.addWidget(self.query_input, 0, 1, 1, 5)
        layout.addWidget(QLabel("Palavras-chave"), 1, 0)
        layout.addWidget(self.keywords_input, 1, 1, 1, 5)
        layout.addLayout(limits_layout, 2, 0, 1, 6)
        layout.addLayout(language_layout, 3, 0, 1, 4)
        layout.addWidget(self.search_button, 3, 4)
        layout.addWidget(self.stop_button, 3, 5)
        return group

    def _build_sources_group(self) -> QGroupBox:
        group = QGroupBox("Bases pesquisadas / filtro")
        layout = QGridLayout(group)
        self.source_checkboxes: dict[str, QCheckBox] = {}
        for index, (source_key, label) in enumerate(SOURCE_LABELS.items()):
            checkbox = QCheckBox(label)
            checkbox.setChecked(True)
            checkbox.stateChanged.connect(self.apply_source_filter)
            self.source_checkboxes[source_key] = checkbox
            layout.addWidget(checkbox, index // 4, index % 4)
        select_all_button = QPushButton("Marcar todas")
        select_all_button.clicked.connect(lambda: self.set_all_sources_checked(True))
        clear_all_button = QPushButton("Desmarcar todas")
        clear_all_button.clicked.connect(lambda: self.set_all_sources_checked(False))
        button_row = (len(SOURCE_LABELS) + 3) // 4
        layout.addWidget(select_all_button, button_row, 0, 1, 2)
        layout.addWidget(clear_all_button, button_row, 2, 1, 2)
        return group

    def _build_output_group(self) -> QGroupBox:
        group = QGroupBox("Saída e download")
        layout = QGridLayout(group)
        self.output_input = QLineEdit(str(data_dir() / "artigos_baixados"))
        browse_button = QPushButton("Escolher pasta")
        browse_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon))
        browse_button.clicked.connect(self.choose_output_dir)
        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(0, 60)
        self.delay_spin.setValue(2)
        self.overwrite_checkbox = QCheckBox("Sobrescrever PDFs existentes")
        layout.addWidget(QLabel("Pasta de destino"), 0, 0)
        layout.addWidget(self.output_input, 0, 1)
        layout.addWidget(browse_button, 0, 2)
        layout.addWidget(QLabel("Pausa entre downloads (s)"), 1, 0)
        layout.addWidget(self.delay_spin, 1, 1)
        layout.addWidget(self.overwrite_checkbox, 1, 2)
        return group

    def _build_tabs(self) -> QTabWidget:
        tabs = QTabWidget()
        tabs.addTab(self._build_results_tab(), "Resultados")
        tabs.addTab(self._build_manual_tab(), "URLs / DOIs")
        return tabs

    def _build_results_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        self.table = QTableWidget(0, len(TABLE_HEADERS))
        self.table.setHorizontalHeaderLabels(TABLE_HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(False)
        self.table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        for column, width in RESULT_COLUMN_WIDTHS.items():
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(column, width)
        header.setSectionResizeMode(TITLE_COLUMN, QHeaderView.ResizeMode.Stretch)
        header.sectionClicked.connect(self.handle_header_click)
        layout.addWidget(self.table)
        return widget

    @staticmethod
    def repository_links_html() -> str:
        def link_item(label: str, url: str) -> str:
            safe_label = html.escape(label)
            safe_url = html.escape(url)
            return f'<li><b>{safe_label}</b>: <a href="{safe_url}">{safe_url}</a></li>'

        general_links = "\n".join(link_item(label, url) for label, url in GENERAL_REPOSITORY_LINKS)
        categories = []
        for repository in INSTITUTIONAL_REPOSITORIES:
            category = repository.get("category", "Bases institucionais")
            if category not in categories:
                categories.append(category)
        institutional_sections = []
        for category in categories:
            items = "\n".join(
                link_item(
                    f"{repository['label']} - {repository['name']} ({repository['description']})",
                    repository["url"],
                )
                for repository in INSTITUTIONAL_REPOSITORIES
                if repository.get("category", "Bases institucionais") == category
            )
            institutional_sections.append(f"<h4>{html.escape(category)}</h4><ul>{items}</ul>")
        institutional_links = "\n".join(institutional_sections)
        university_links = "\n".join(
            link_item(
                f"{repository['label']} - {BRAZILIAN_UNIVERSITY_NAMES.get(repository['label'], repository['label'])}",
                repository["url"],
            )
            for repository in BRAZILIAN_UNIVERSITY_REPOSITORIES
        )
        return f"""
        <html>
        <body style="font-family: Segoe UI, Arial, sans-serif; font-size: 10pt;">
            <h2>Bases e repositórios utilizados</h2>
            <h3>Bases acadêmicas</h3>
            <ul>{general_links}</ul>
            <h3>Bases institucionais ({len(INSTITUTIONAL_REPOSITORIES)} fontes)</h3>
            {institutional_links}
            <h3>Universidades BR ({len(BRAZILIAN_UNIVERSITY_REPOSITORIES)} repositórios)</h3>
            <ul>{university_links}</ul>
        </body>
        </html>
        """

    def _build_manual_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        label = QLabel("Cole um DOI ou URL por linha. O sistema tenta completar título, idioma e PDF.")
        self.manual_input = QPlainTextEdit()
        self.manual_input.setPlaceholderText(
            "10.1590/...\nhttps://www.scielo.br/j/.../?lang=pt\nhttps://arxiv.org/abs/..."
        )
        self.import_button = import_button = QPushButton("Adicionar à tabela")
        import_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowDown))
        import_button.clicked.connect(self.start_import)
        layout.addWidget(label)
        layout.addWidget(self.manual_input, 1)
        layout.addWidget(import_button)
        return widget

    def _build_log_group(self) -> QGroupBox:
        group = QGroupBox("Log")
        layout = QVBoxLayout(group)
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)
        return group

    def _build_bottom_bar(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        self.download_selected_button = QPushButton("Baixar selecionados")
        self.download_selected_button.setObjectName("primary")
        self.download_selected_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogSaveButton))
        self.download_selected_button.clicked.connect(lambda: self.start_download(checked_only=True))
        self.download_all_button = QPushButton("Baixar todos")
        self.download_all_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_DriveHDIcon))
        self.download_all_button.clicked.connect(lambda: self.start_download(checked_only=False))
        self.clear_button = QPushButton("Limpar")
        self.clear_button.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TrashIcon))
        self.clear_button.clicked.connect(self.clear_results)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.download_selected_button)
        layout.addWidget(self.download_all_button)
        layout.addWidget(self.clear_button)
        layout.addWidget(self.progress_bar, 1)
        return layout

    def _build_menu(self) -> None:
        self.save_session_action = QAction("Salvar", self)
        self.save_session_action.triggered.connect(self.save_session)
        self.save_session_as_action = QAction("Salvar como...", self)
        self.save_session_as_action.triggered.connect(self.save_session_as)
        self.import_session_action = QAction("Importar", self)
        self.import_session_action.triggered.connect(self.import_session)
        open_output_action = QAction("Abrir pasta de saída", self)
        open_output_action.triggered.connect(self.open_output_dir)
        exit_action = QAction("Sair", self)
        exit_action.triggered.connect(self.close)
        menu = self.menuBar().addMenu("Arquivo")
        menu.addAction(self.save_session_action)
        menu.addAction(self.save_session_as_action)
        menu.addAction(self.import_session_action)
        menu.addSeparator()
        menu.addAction(open_output_action)
        menu.addSeparator()
        menu.addAction(exit_action)

        about_action = QAction("Sobre", self)
        about_action.triggered.connect(self.show_about)
        self.menuBar().addAction(about_action)

    def _load_settings(self) -> None:
        self.output_input.setText(self.settings.value("output_dir", self.output_input.text()))
        self.delay_spin.setValue(int(self.settings.value("delay", 2)))
        self.max_results_input.setText(str(self.settings.value("results_limit_text", "")))

    def _save_settings(self) -> None:
        self.settings.setValue("output_dir", self.output_input.text())
        self.settings.setValue("delay", self.delay_spin.value())
        self.settings.setValue("results_limit_text", self.max_results_input.text())

    def set_all_sources_checked(self, checked: bool) -> None:
        for checkbox in self.source_checkboxes.values():
            checkbox.blockSignals(True)
            checkbox.setChecked(checked)
            checkbox.blockSignals(False)
        self.apply_source_filter()

    def selected_source_keys(self) -> list[str]:
        return [source_key for source_key, checkbox in self.source_checkboxes.items() if checkbox.isChecked()]

    def append_log(self, message: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self.log_output.append(f"[{stamp}] {message}")

    def choose_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Escolher pasta de saída", self.output_input.text())
        if folder:
            self.output_input.setText(folder)

    @staticmethod
    def session_filename() -> str:
        stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        return f"pesquisa_{stamp}{SESSION_FILE_EXTENSION}"

    def default_session_dir(self) -> Path:
        return data_dir() / SESSION_DEFAULT_DIR

    def build_session_payload(self) -> dict:
        return {
            "schema_version": SESSION_SCHEMA_VERSION,
            "saved_at": datetime.now().isoformat(timespec="seconds"),
            "search": {
                "query": self.query_input.text(),
                "keywords": self.keywords_input.text(),
                "max_results_text": self.max_results_input.text(),
                "year_from": self.year_from_spin.value(),
                "year_to": self.year_to_spin.value(),
            },
            "filters": {
                "sources": {
                    source_key: checkbox.isChecked() for source_key, checkbox in self.source_checkboxes.items()
                },
                "languages": {
                    language_code: checkbox.isChecked() for language_code, checkbox in self.language_checkboxes.items()
                },
            },
            "settings": {
                "output_dir": self.output_input.text(),
                "delay": self.delay_spin.value(),
                "overwrite": self.overwrite_checkbox.isChecked(),
            },
            "sort": {
                "year_sort_state": self.year_sort_state,
                "source_sort_state": self.source_sort_state,
            },
            "manual_input": self.manual_input.toPlainText(),
            "checked_article_identities": sorted(self.checked_article_identities()),
            "articles": [article_to_session_dict(article) for article in self.articles],
        }

    def save_session(self) -> None:
        path = self.default_session_dir() / self.session_filename()
        self.save_session_to_path(path)

    def save_session_as(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            "Escolher pasta para salvar a pesquisa",
            str(self.default_session_dir()),
        )
        if not folder:
            return
        path = Path(folder) / self.session_filename()
        self.save_session_to_path(path)

    def save_session_to_path(self, path: Path, notify: bool = True) -> None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as handle:
                json.dump(self.build_session_payload(), handle, ensure_ascii=False, indent=2)
        except OSError as exc:
            QMessageBox.critical(self, "Falha ao salvar", f"Nao foi possivel salvar a pesquisa:\n{exc}")
            return
        self.current_session_path = path
        self.append_log(f"Pesquisa salva em: {path}")
        if notify:
            QMessageBox.information(self, "Pesquisa salva", f"Pesquisa salva em:\n{path}")

    def import_session(self) -> None:
        if self.search_worker or self.import_worker or self.download_worker:
            QMessageBox.warning(self, "Tarefa em andamento", "Pare ou aguarde a tarefa atual antes de importar.")
            return
        path_text, _ = QFileDialog.getOpenFileName(
            self,
            "Importar pesquisa salva",
            str(self.default_session_dir()),
            "Pesquisa salva (*.acervus *.baixarartigos);;Todos os arquivos (*)",
        )
        if not path_text:
            return
        self.import_session_from_path(Path(path_text))

    def import_session_from_path(self, path: Path, notify: bool = True) -> None:
        try:
            with path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            QMessageBox.critical(self, "Falha ao importar", f"Nao foi possivel importar a pesquisa:\n{exc}")
            return
        if not isinstance(payload, dict):
            QMessageBox.critical(self, "Arquivo invalido", "O arquivo escolhido nao contem uma pesquisa salva valida.")
            return
        try:
            self.restore_session_payload(payload)
        except (TypeError, ValueError, AttributeError) as exc:
            self.clear_results()
            QMessageBox.critical(self, "Arquivo invalido", f"A pesquisa salva esta corrompida:\n{exc}")
            return
        self.current_session_path = path
        self.append_log(f"Pesquisa importada de: {path}")
        if notify:
            QMessageBox.information(self, "Pesquisa importada", f"Pesquisa importada de:\n{path}")

    def restore_session_payload(self, payload: dict) -> None:
        search = payload.get("search", {}) if isinstance(payload.get("search"), dict) else {}
        settings = payload.get("settings", {}) if isinstance(payload.get("settings"), dict) else {}
        filters = payload.get("filters", {}) if isinstance(payload.get("filters"), dict) else {}
        sort = payload.get("sort", {}) if isinstance(payload.get("sort"), dict) else {}

        self.query_input.setText(str(search.get("query", "")))
        self.keywords_input.setText(str(search.get("keywords", "")))
        self.max_results_input.setText(str(search.get("max_results_text", "")))
        self.year_from_spin.setValue(int(search.get("year_from", 0) or 0))
        self.year_to_spin.setValue(int(search.get("year_to", 0) or 0))

        self.output_input.setText(str(settings.get("output_dir", self.output_input.text())))
        self.delay_spin.setValue(int(settings.get("delay", self.delay_spin.value()) or 0))
        self.overwrite_checkbox.setChecked(bool(settings.get("overwrite", self.overwrite_checkbox.isChecked())))
        self.manual_input.setPlainText(str(payload.get("manual_input", "")))

        source_states = filters.get("sources", {}) if isinstance(filters.get("sources"), dict) else {}
        language_states = filters.get("languages", {}) if isinstance(filters.get("languages"), dict) else {}
        for source_key, checkbox in self.source_checkboxes.items():
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(source_states.get(source_key, checkbox.isChecked())))
            checkbox.blockSignals(False)
        for language_code, checkbox in self.language_checkboxes.items():
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(language_states.get(language_code, checkbox.isChecked())))
            checkbox.blockSignals(False)

        self.articles = [
            article_from_session_dict(data) for data in payload.get("articles", []) or [] if isinstance(data, dict)
        ]
        self.visible_articles.clear()
        self.article_original_order.clear()
        for index, article in enumerate(self.articles):
            self.article_original_order[article_identity(article)] = index
        self.next_original_order = len(self.articles)
        self.year_sort_state = str(sort.get("year_sort_state", "original"))
        self.source_sort_state = str(sort.get("source_sort_state", "original"))
        if self.year_sort_state not in {"original", "asc", "desc"}:
            self.year_sort_state = "original"
        if self.source_sort_state not in {"original", "asc", "desc"}:
            self.source_sort_state = "original"
        self.apply_current_sort()
        self.update_header_labels()

        checked_values = payload.get("checked_article_identities")
        if isinstance(checked_values, list):
            checked = {str(value) for value in checked_values}
        else:
            checked = {article_identity(article) for article in self.articles if article.auto_selected}
        for article in self.articles:
            article.auto_selected = article_identity(article) in checked
        self.render_table(checked)
        self.progress_bar.setRange(0, max(len(self.articles), 1))
        self.progress_bar.setValue(len(self.articles))

    def start_search(self) -> None:
        query = normalize_space(self.query_input.text())
        keywords = normalize_space(self.keywords_input.text())
        if not query and not keywords:
            QMessageBox.warning(self, "Pesquisa vazia", "Digite termos ou palavras-chave para pesquisar.")
            return
        try:
            max_results = parse_article_limit(self.max_results_input.text())
        except ValueError as exc:
            QMessageBox.warning(self, "Quantidade invalida", str(exc))
            return
        self.set_all_sources_checked(True)
        selected_sources = list(SOURCE_LABELS.keys())
        self.clear_results()
        self.append_log(f"Quantidade desejada: {limit_to_text(max_results)}.")
        self.append_log("Pesquisa em todas as bases disponiveis, com ordem aleatoria.")
        self._set_busy(True)
        self.search_thread = QThread(self)
        self.search_worker = SearchWorker(
            query=query,
            keywords=keywords,
            max_results=max_results,
            year_from=self.year_from_spin.value(),
            year_to=self.year_to_spin.value(),
            selected_sources=selected_sources,
        )
        self.search_worker.moveToThread(self.search_thread)
        self.search_thread.started.connect(self.search_worker.run)
        self.search_worker.found.connect(self.add_article)
        self.search_worker.status.connect(self.append_log)
        self.search_worker.error.connect(self.append_log)
        self.search_worker.progress.connect(self.update_progress)
        self.search_worker.finished.connect(self.search_finished)
        self.search_worker.finished.connect(self.search_thread.quit)
        self.search_worker.finished.connect(self.search_worker.deleteLater)
        self.search_thread.finished.connect(self.search_thread.deleteLater)
        self.search_thread.start()

    def start_import(self) -> None:
        values = [normalize_space(line) for line in self.manual_input.toPlainText().splitlines()]
        values = [value for value in values if value]
        if not values:
            QMessageBox.warning(self, "Entrada vazia", "Cole pelo menos um DOI ou URL.")
            return
        self._set_busy(True)
        self.import_thread = QThread(self)
        self.import_worker = ImportWorker(values)
        self.import_worker.moveToThread(self.import_thread)
        self.import_thread.started.connect(self.import_worker.run)
        self.import_worker.found.connect(self.add_article)
        self.import_worker.status.connect(self.append_log)
        self.import_worker.error.connect(self.append_log)
        self.import_worker.finished.connect(self.import_finished)
        self.import_worker.finished.connect(self.import_thread.quit)
        self.import_worker.finished.connect(self.import_worker.deleteLater)
        self.import_thread.finished.connect(self.import_thread.deleteLater)
        self.import_thread.start()

    def start_download(self, checked_only: bool) -> None:
        self.downloading = [
            article for row, article in enumerate(self.visible_articles) if not checked_only or self._row_checked(row)
        ]
        items = list(enumerate(self.downloading))
        if not items:
            QMessageBox.information(self, "Nada para baixar", "Nenhum artigo selecionado.")
            return
        output_dir = Path(self.output_input.text()).expanduser()
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, "Pasta invalida", f"Nao foi possivel criar a pasta de saida:\n{exc}")
            return
        self._set_busy(True)
        self.progress_bar.setRange(0, len(items))
        self.progress_bar.setValue(0)
        self.download_thread = QThread(self)
        self.download_worker = DownloadWorker(
            articles_with_rows=items,
            output_dir=output_dir,
            delay_seconds=self.delay_spin.value(),
            overwrite=self.overwrite_checkbox.isChecked(),
        )
        self.download_worker.moveToThread(self.download_thread)
        self.download_thread.started.connect(self.download_worker.run)
        self.download_worker.status.connect(self.append_log)
        self.download_worker.error.connect(self.append_log)
        self.download_worker.progress.connect(self.update_progress)
        self.download_worker.article_done.connect(self.mark_article_status)
        self.download_worker.finished.connect(self.download_finished)
        self.download_worker.finished.connect(self.download_thread.quit)
        self.download_worker.finished.connect(self.download_worker.deleteLater)
        self.download_thread.finished.connect(self.download_thread.deleteLater)
        self.download_thread.start()

    def stop_current_work(self) -> None:
        for worker in (self.search_worker, self.import_worker, self.download_worker):
            if worker:
                worker.stop()
        self.append_log("Parada solicitada. A tarefa atual sera interrompida assim que o passo em execucao terminar.")

    def add_article(self, article: Article) -> None:
        identity = article_identity(article)
        if identity in self.article_original_order:
            return
        unsorted = self.year_sort_state == "original" and self.source_sort_state == "original"
        checked = set() if unsorted else self.checked_article_identities()
        if article.auto_selected:
            checked.add(identity)
        self.articles.append(article)
        self.article_original_order[identity] = self.next_original_order
        self.next_original_order += 1
        if not unsorted:
            self.apply_current_sort()
            self.render_table(checked)
        elif self.source_filter_allows(article) and self.language_filter_allows(article):
            self.visible_articles.append(article)
            self._append_row(article, article.auto_selected)
        self.append_log(f"Encontrado: {article.title}")

    def handle_header_click(self, section: int) -> None:
        if section not in (SOURCE_COLUMN, YEAR_COLUMN):
            return
        if self.search_worker or self.import_worker or self.download_worker:
            return
        checked = self.checked_article_identities()
        if section == YEAR_COLUMN:
            self.source_sort_state = "original"
            if self.year_sort_state == "original":
                self.year_sort_state = "desc"
                self.append_log("Ordenacao por ano: mais novo para mais antigo.")
            elif self.year_sort_state == "desc":
                self.year_sort_state = "asc"
                self.append_log("Ordenacao por ano: mais antigo para mais novo.")
            else:
                self.year_sort_state = "original"
                self.append_log("Ordenacao por ano: ordem original.")
        else:
            self.year_sort_state = "original"
            if self.source_sort_state == "original":
                self.source_sort_state = "asc"
                self.append_log("Ordenacao por fonte: agrupado de A a Z.")
            elif self.source_sort_state == "asc":
                self.source_sort_state = "desc"
                self.append_log("Ordenacao por fonte: agrupado de Z a A.")
            else:
                self.source_sort_state = "original"
                self.append_log("Ordenacao por fonte: ordem original.")
        self.apply_current_sort()
        self.update_header_labels()
        self.render_table(checked)

    def apply_current_sort(self) -> None:
        if self.source_sort_state == "asc":
            self.articles.sort(key=self.source_asc_sort_key)
        elif self.source_sort_state == "desc":
            self.articles.sort(key=self.source_desc_sort_key)
        elif self.year_sort_state == "desc":
            self.articles.sort(key=self.year_desc_sort_key)
        elif self.year_sort_state == "asc":
            self.articles.sort(key=self.year_asc_sort_key)
        else:
            self.articles.sort(key=lambda article: self.article_original_order.get(article_identity(article), 0))

    def apply_source_filter(self) -> None:
        if not hasattr(self, "table"):
            return
        checked = self.checked_article_identities()
        self.render_table(checked)

    def apply_language_filter(self) -> None:
        if not hasattr(self, "table"):
            return
        checked = self.checked_article_identities()
        self.render_table(checked)

    @staticmethod
    def article_year(article: Article) -> int | None:
        match = re.search(r"(19|20)\d{2}", article.year or "")
        if not match:
            return None
        return int(match.group(0))

    @classmethod
    def year_desc_sort_key(cls, article: Article) -> tuple[int, int]:
        year = cls.article_year(article)
        return (1, 0) if year is None else (0, -year)

    @classmethod
    def year_asc_sort_key(cls, article: Article) -> tuple[int, int]:
        year = cls.article_year(article)
        return (1, 0) if year is None else (0, year)

    @staticmethod
    def article_source_key(article: Article) -> str:
        if article.source_key:
            return article.source_key
        return SOURCE_KEY_BY_LABEL.get((article.source or "").casefold(), "")

    @staticmethod
    def source_label_for_sort(article: Article) -> str:
        return (article.source or "").casefold()

    def source_asc_sort_key(self, article: Article) -> tuple[str, int]:
        return (
            self.source_label_for_sort(article),
            self.article_original_order.get(article_identity(article), 0),
        )

    def source_desc_sort_key(self, article: Article) -> tuple[str, int]:
        inverted = "".join(chr(0x10FFFF - ord(char)) for char in self.source_label_for_sort(article))
        return (
            inverted,
            self.article_original_order.get(article_identity(article), 0),
        )

    def source_filter_allows(self, article: Article) -> bool:
        source_key = self.article_source_key(article)
        if not source_key:
            return True
        checkbox = self.source_checkboxes.get(source_key)
        return bool(checkbox and checkbox.isChecked())

    def language_filter_allows(self, article: Article) -> bool:
        language_code = article.language if article.language in LANGUAGE_LABELS else "unknown"
        checkbox = self.language_checkboxes.get(language_code)
        return bool(checkbox and checkbox.isChecked())

    def update_header_labels(self) -> None:
        labels = TABLE_HEADERS.copy()
        if self.source_sort_state == "asc":
            labels[SOURCE_COLUMN] = "Fonte ^"
        elif self.source_sort_state == "desc":
            labels[SOURCE_COLUMN] = "Fonte v"
        if self.year_sort_state == "desc":
            labels[YEAR_COLUMN] = "Ano v"
        elif self.year_sort_state == "asc":
            labels[YEAR_COLUMN] = "Ano ^"
        self.table.setHorizontalHeaderLabels(labels)

    def render_table(self, checked_identities: set[str] | None = None) -> None:
        if checked_identities is None:
            checked_identities = self.checked_article_identities()
        self.table.setRowCount(0)
        self.visible_articles = [
            article
            for article in self.articles
            if self.source_filter_allows(article) and self.language_filter_allows(article)
        ]
        for article in self.visible_articles:
            self._append_row(article, article_identity(article) in checked_identities)

    def _append_row(self, article: Article, checked: bool) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        check_item = QTableWidgetItem()
        check_item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
        check_item.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
        self.table.setItem(row, 0, check_item)
        values = [
            article.source,
            LANGUAGE_LABELS.get(article.language, LANGUAGE_LABELS["unknown"]),
            article.year,
            article.title,
            article.journal,
            article.doi,
            "Sim" if article.pdf_url else "A localizar",
        ]
        for col, value in enumerate(values, start=1):
            item = QTableWidgetItem(value)
            item.setToolTip(value)
            self.table.setItem(row, col, item)

    def checked_article_identities(self) -> set[str]:
        # a marcacao fica no artigo, para sobreviver quando um filtro esconde a linha
        for row, article in enumerate(self.visible_articles):
            article.auto_selected = self._row_checked(row)
        return {article_identity(article) for article in self.articles if article.auto_selected}

    def mark_article_status(self, row: int, status: str) -> None:
        # `row` indexa a lista enviada ao download, que nao muda se o usuario filtrar
        if 0 <= row < len(self.downloading):
            self.downloading[row].status = status

    def _row_checked(self, row: int) -> bool:
        item = self.table.item(row, 0)
        return bool(item and item.checkState() == Qt.CheckState.Checked)

    def update_progress(self, value: int, maximum: int) -> None:
        if maximum <= 0:
            self.progress_bar.setRange(0, 0)
            return
        self.progress_bar.setRange(0, max(maximum, 1))
        self.progress_bar.setValue(value)

    def search_finished(self, articles: list[Article]) -> None:
        self._set_busy(False)
        self.progress_bar.setRange(0, max(len(articles), 1))
        self.progress_bar.setValue(len(articles))
        self.append_log(f"Pesquisa finalizada: {len(articles)} artigo(s) na tabela.")
        self.search_worker = None
        self.search_thread = None

    def import_finished(self, articles: list[Article]) -> None:
        self._set_busy(False)
        self.append_log(f"Importacao finalizada: {len(articles)} artigo(s) adicionados.")
        self.import_worker = None
        self.import_thread = None

    def download_finished(self, count: int) -> None:
        self._set_busy(False)
        self.append_log(f"Download finalizado: {count} PDF(s) baixado(s).")
        self.download_worker = None
        self.download_thread = None

    def clear_results(self) -> None:
        self.articles.clear()
        self.visible_articles.clear()
        self.article_original_order.clear()
        self.next_original_order = 0
        self.year_sort_state = "original"
        self.source_sort_state = "original"
        self.table.setRowCount(0)
        self.update_header_labels()
        self.progress_bar.setValue(0)

    def open_output_dir(self) -> None:
        path = Path(self.output_input.text()).expanduser()
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            QMessageBox.critical(self, "Pasta invalida", f"Nao foi possivel abrir a pasta:\n{exc}")
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve())))

    def show_about(self) -> None:
        dialog = QDialog(self)
        dialog.setWindowTitle("Sobre")
        dialog.resize(920, 720)
        if not self.windowIcon().isNull():
            dialog.setWindowIcon(self.windowIcon())
        layout = QVBoxLayout(dialog)
        browser = QTextBrowser()
        browser.setReadOnly(True)
        browser.setOpenExternalLinks(True)
        browser.setHtml(self.about_html())
        close_button = QPushButton("Fechar")
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(browser, 1)
        layout.addWidget(close_button)
        dialog.exec()

    def about_html(self) -> str:
        return f"""
        <html>
        <body style="font-family: Segoe UI, Arial, sans-serif; font-size: 10pt;">
            <h2>Acervus</h2>
            {self.repository_links_html()}
        </body>
        </html>
        """

    def _set_busy(self, busy: bool) -> None:
        self.search_button.setEnabled(not busy)
        self.import_button.setEnabled(not busy)
        self.download_selected_button.setEnabled(not busy)
        self.download_all_button.setEnabled(not busy)
        self.clear_button.setEnabled(not busy)
        self.stop_button.setEnabled(busy)
        for checkbox in self.source_checkboxes.values():
            checkbox.setEnabled(not busy)
        for action_name in ("save_session_action", "save_session_as_action", "import_session_action"):
            action = getattr(self, action_name, None)
            if action:
                action.setEnabled(not busy)


def cli_search(args: argparse.Namespace) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # console Windows sem suporte a chines
    client = SciELOClient()
    try:
        max_results = parse_article_limit(args.max_results)
    except ValueError as exc:
        print(f"Quantidade invalida: {exc}", file=sys.stderr)
        return 2
    selected_sources = [source.strip() for source in args.sources.split(",") if source.strip()]
    if not selected_sources:
        selected_sources = list(SOURCE_LABELS.keys())
    selected_sources = [source for source in selected_sources if source in SOURCE_LABELS]
    random.shuffle(selected_sources)
    articles: list[Article] = []
    seen: set[str] = set()
    active = [
        (source, iter(client.iter_source(source, args.search, None, args.year_from, args.year_to)))
        for source in selected_sources
    ]
    while active and (max_results is None or len(articles) < max_results):
        random.shuffle(active)
        next_active = []
        for source, iterator in active:
            if max_results is not None and len(articles) >= max_results:
                break
            try:
                article = next(iterator)
            except StopIteration:
                continue
            except Exception as exc:
                print(f"{SOURCE_LABELS[source]}: {exc}", file=sys.stderr)
                continue
            identity = article_identity(article)
            if identity not in seen:
                seen.add(identity)
                articles.append(article)
            next_active.append((source, iterator))
        active = next_active
    print(f"Encontrados: {len(articles)}")
    for index, article in enumerate(articles, start=1):
        if not article.pdf_url or article.language == "unknown":
            article = client.enrich_from_article_page(article)
        article = apply_relevance_to_article(article, args.search, "")
        print(
            f"{index:02d}. [{article.source}] [{article.language}] {article.year} - {article.title} | "
            f"PDF: {'sim' if article.pdf_url else 'nao'} | DOI: {article.doi} | {article.status}"
        )
        if args.download:
            if not article.auto_selected:
                print("    ignorado: baixa relevancia para a pesquisa")
                continue
            try:
                path = client.download_pdf(article, Path(args.output), overwrite=args.overwrite)
                print(f"    baixado: {path}")
            except Exception as exc:
                print(f"    erro: {exc}", file=sys.stderr)
            time.sleep(max(args.delay, 0))
    return 0


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Baixador multibase de artigos com interface PySide6.")
    parser.add_argument("--version", action="version", version=f"Acervus {APP_VERSION}")
    parser.add_argument("--search", help="Executa uma busca no modo terminal, sem abrir a interface.")
    parser.add_argument(
        "--max-results",
        default=str(DEFAULT_ARTICLE_LIMIT),
        help="Numero de artigos desejado. Use 'ilimitado' ou 0 para sem limite. Padrao: 1000.",
    )
    parser.add_argument("--year-from", type=int)
    parser.add_argument("--year-to", type=int)
    parser.add_argument("--download", action="store_true", help="Baixa os resultados no modo terminal.")
    parser.add_argument("--output", default=str(data_dir() / "artigos_baixados"))
    parser.add_argument("--delay", type=int, default=2)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument(
        "--sources",
        default=",".join(SOURCE_LABELS.keys()),
        help="Bases separadas por virgula. Opcoes: " + ", ".join(SOURCE_LABELS.keys()),
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()
    if args.search:
        return cli_search(args)
    app = QApplication(sys.argv)
    app.setApplicationName("Acervus")
    apply_theme(app)
    icon_path = resource_path(APP_ICON_RELATIVE_PATH)
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    window = MainWindow()
    window.showMaximized()
    return app.exec()
