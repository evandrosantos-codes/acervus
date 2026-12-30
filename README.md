<div align="justify">

<p align="center"><img src="assets/app_icon.png" width="128" alt="Acervus icon"></p>

# Acervus — Search and download articles from open databases

**English** | [Português](README.pt-BR.md)

[![Academic use](https://img.shields.io/badge/use-academic-6e7781)](#responsible-use)
[![Batch](https://img.shields.io/badge/Batch-4D4D4D)](https://learn.microsoft.com/windows-server/administration/windows-commands/windows-commands)
[![Beautiful Soup](https://img.shields.io/badge/Beautiful%20Soup-43853D?logo=python&logoColor=white)](https://www.crummy.com/software/BeautifulSoup/)
[![Build](https://img.shields.io/github/actions/workflow/status/evandrosantos-codes/acervus/release.yml?label=build)](https://github.com/evandrosantos-codes/acervus/actions/workflows/release.yml)
[![Downloads](https://img.shields.io/github/downloads/evandrosantos-codes/acervus/total?label=downloads&color=2ea44f)](https://github.com/evandrosantos-codes/acervus/releases)
[![Last commit](https://img.shields.io/github/last-commit/evandrosantos-codes/acervus?label=updated)](https://github.com/evandrosantos-codes/acervus/commits/main)
[![License: all rights reserved](https://img.shields.io/badge/license-all%20rights%20reserved-lightgrey)](LICENSE)
[![PySide6](https://img.shields.io/badge/PySide6-41CD52?logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![Python](https://img.shields.io/badge/Python%203.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Release](https://img.shields.io/github/v/release/evandrosantos-codes/acervus?label=release&color=d5333b)](https://github.com/evandrosantos-codes/acervus/releases/latest)
[![Requests](https://img.shields.io/badge/Requests-2CA5E0?logo=python&logoColor=white)](https://requests.readthedocs.io)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![Tests](https://img.shields.io/github/actions/workflow/status/evandrosantos-codes/acervus/tests.yml?label=tests)](https://github.com/evandrosantos-codes/acervus/actions/workflows/tests.yml)

A Python application that searches articles, theses and dissertations across several open databases, ranks them by relevance and downloads the public PDFs organized by language. It can be used through a **graphical interface (PySide6)** or the **command line**. The interface is in Portuguese.

![Acervus graphical interface](docs/tela.png)

---

## Download

Ready-to-run program, no Python needed — in [**Releases**](https://github.com/evandrosantos-codes/acervus/releases/latest):

| System | File | How to open |
|---|---|---|
| Windows 10/11 (64-bit) | [`Acervus-Windows.exe`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-Windows.exe) | Double click. If SmartScreen warns: **More info → Run anyway** |
| Linux (64-bit, glibc 2.35+) | [`Acervus-Linux`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-Linux) | `chmod +x Acervus-Linux && ./Acervus-Linux` |
| macOS 15+ (Apple Silicon) | [`Acervus-macOS-AppleSilicon.dmg`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-macOS-AppleSilicon.dmg) | Open the `.dmg` and drag the app to Applications |
| macOS 15+ (Intel) | [`Acervus-macOS-Intel.dmg`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-macOS-Intel.dmg) | Same |

The executables are not digitally signed, so the system may ask for confirmation the first time (on macOS: **System Settings → Privacy & Security → Open Anyway**). On Linux, if the window does not open, install `libxcb-cursor0`.

---

## Contents

- [Features](#features)
- [Databases searched](#databases-searched)
- [How to use](#how-to-use)
- [Installing from source](#installing-from-source)
- [Project structure](#project-structure)
- [Tests and executables](#tests-and-executables)
- [Responsible use](#responsible-use)
- [License](#license)

---

## Features

- Simultaneous search in several databases, with no registration or access key.
- Relevance score computed on your own computer.
- Filter by database and language (Portuguese, English, Spanish, French, Chinese, German).
- Sorting by source and year.
- Batch download of public PDFs, split into folders by language, with an `indice_artigos.csv` index.
- Import of articles by DOI or URL.
- Save and reopen searches (`.acervus` file).
- Terminal mode for automation.

## Databases searched

All queries are made without registration or access key. The list below is the one in the program's code.

### General databases

| Database | Site | Address queried |
|---|---|---|
| arXiv | <https://arxiv.org> | `https://export.arxiv.org/api/query` |
| Google Scholar | <https://scholar.google.com.br> | `https://scholar.google.com.br/scholar` |
| DOAJ | <https://doaj.org> | `https://doaj.org/api/search/articles` |
| CORE | <https://core.ac.uk> | `https://api.core.ac.uk/v3/search/works` |
| SciELO (metadata via Crossref) | <https://scielo.org> | `https://api.crossref.org/works` |
| BDTD | <https://bdtd.ibict.br> | `https://bdtd.ibict.br/vufind/Search/Results` |
| OasisBR | <https://oasisbr.ibict.br> | `https://oasisbr.ibict.br/vufind/Search/Results` |

### Institutional databases (30)

| Acronym | Name | Site |
|---|---|---|
| BDTD/IBICT | Biblioteca Digital Brasileira de Teses e Dissertações | <https://bdtd.ibict.br/> |
| RCAAP | Repositório Científico de Acesso Aberto de Portugal e Brasil | <https://www.rcaap.pt/> |
| Fiocruz Arca | Repositório Institucional da Fundação Oswaldo Cruz | <https://arca.fiocruz.br/> |
| IPEA | Repositório Institucional do IPEA | <https://repositorio.ipea.gov.br/> |
| Embrapa Alice | Alice - Acesso Livre à Informação Científica da Embrapa | <https://www.alice.cnptia.embrapa.br/> |
| Embrapa Infoteca-e | Repositório de Informação Tecnológica em Agricultura | <https://www.infoteca.cnptia.embrapa.br/> |
| ENAP | Repositório da Escola Nacional de Administração Pública | <https://repositorio.enap.gov.br/> |
| IBICT | Repositório Institucional Digital do IBICT | <https://repositorio.ibict.br/> |
| Inmetro | Acervo Digital do Inmetro | <https://acervodigital.inmetro.gov.br/> |
| INEP | Repositório do Instituto Nacional de Estudos e Pesquisas Educacionais Anísio Teixeira | <https://repositorio.inep.gov.br/> |
| CETEM Mineralis | Repositório Institucional do Centro de Tecnologia Mineral | <http://mineralis.cetem.gov.br/> |
| Museu Goeldi | Repositório do Museu Paraense Emílio Goeldi | <http://repositorio.museu-goeldi.br/> |
| INT | Repositório Institucional do Instituto Nacional de Tecnologia | <http://repositorio.int.gov.br/> |
| CBPF Index | Repositório do Centro Brasileiro de Pesquisas Físicas | <http://index.cbpf.br/> |
| IBGE Biblioteca | Biblioteca do Instituto Brasileiro de Geografia e Estatística | <https://biblioteca.ibge.gov.br/> |
| FJP | Repositório Institucional da Fundação João Pinheiro | <https://repositorio.fjp.mg.gov.br/> |
| FAPESP | Repositório da Fundação de Amparo à Pesquisa do Estado de São Paulo | <https://repositorio.fapesp.br/> |
| BVS | Biblioteca Virtual em Saúde | <https://bvsalud.org/> |
| STF Biblioteca Digital | Biblioteca Digital do Supremo Tribunal Federal | <https://bibliotecadigital.stf.jus.br/> |
| STJ BDJur | Biblioteca Digital Jurídica do Superior Tribunal de Justiça | <https://bdjur.stj.jus.br/> |
| TST JusLaboris | Biblioteca Digital da Justiça do Trabalho | <https://juslaboris.tst.jus.br/> |
| TCU Biblioteca Digital | Biblioteca Digital do Tribunal de Contas da União | <https://bibliotecadigital.tcu.gov.br/> |
| CNJ | Repositório Institucional do Conselho Nacional de Justiça | <https://repositorio.cnj.jus.br/> |
| Câmara | Biblioteca Digital da Câmara dos Deputados | <https://bd.camara.leg.br/> |
| Senado | Biblioteca Digital do Senado Federal | <https://www12.senado.leg.br/dspace/> |
| BNDigital | Fundação Biblioteca Nacional - Biblioteca Nacional Digital | <https://bndigital.bn.gov.br/> |
| OasisBR | Portal Brasileiro de Publicações Científicas em Acesso Aberto | <https://oasisbr.ibict.br/> |
| Dados.gov.br | Portal Brasileiro de Dados Abertos | <https://dados.gov.br/> |
| Domínio Público | Domínio Público - MEC | <http://www.dominiopublico.gov.br/> |
| Portal do Professor | Portal do Professor - MEC | <http://portaldoprofessor.mec.gov.br/> |

Listed in the **Sobre** (About) menu but not part of the automatic search: [Lattes/CNPq](https://lattes.cnpq.br/); [Periódicos CAPES](https://www.periodicos.capes.gov.br/).

### Brazilian universities (76 repositories)

| Acronym | University | Repository |
|---|---|---|
| USP | Universidade de São Paulo | <https://www.teses.usp.br/> |
| UFRJ | Universidade Federal do Rio de Janeiro | <http://teses.ufrj.br/> |
| UFMG | Universidade Federal de Minas Gerais | <https://repositorio.ufmg.br/> |
| UFRGS | Universidade Federal do Rio Grande do Sul | <https://www.ufrgs.br/repositorio/> |
| UnB | Universidade de Brasília | <https://repositorio.unb.br/> |
| UFC | Universidade Federal do Ceará | <https://www.repositorio.ufc.br/> |
| UFPE | Universidade Federal de Pernambuco | <https://repositorio.ufpe.br/> |
| UFPR | Universidade Federal do Paraná | <https://revistas.ufpr.br/> |
| UFSC | Universidade Federal de Santa Catarina | <https://repositorio.ufsc.br/> |
| UFBA | Universidade Federal da Bahia | <https://repositorio.ufba.br/> |
| UFSCar | Universidade Federal de São Carlos | <https://repositorio.ufscar.br/> |
| UFRN | Universidade Federal do Rio Grande do Norte | <https://repositorio.ufrn.br/> |
| UFPA | Universidade Federal do Pará | <https://repositorio.ufpa.br/> |
| UFF | Universidade Federal Fluminense | <https://repositorio.uff.br/> |
| UFJF | Universidade Federal de Juiz de Fora | <https://repositorio.ufjf.br/> |
| UFOP | Universidade Federal de Ouro Preto | <https://repositorio.ufop.br/> |
| UFMA | Universidade Federal do Maranhão | <http://www.repositorio.ufma.br/> |
| UFG | Universidade Federal de Goiás | <https://repositorio.ufg.br/> |
| UFV | Universidade Federal de Viçosa | <https://repositorio.ufv.br/> |
| UFSJ | Universidade Federal de São João del-Rei | <https://repositorio.ufsj.edu.br/> |
| UFAM | Universidade Federal do Amazonas | <http://tede.ufam.edu.br/> |
| UFPel | Universidade Federal de Pelotas | <https://repositorio.ufpel.edu.br/> |
| UFPI | Universidade Federal do Piauí | <http://www.ufpi.br/repositorio> |
| UFU | Universidade Federal de Uberlândia | <https://repositorio.ufu.br/> |
| UFMT | Universidade Federal de Mato Grosso | <https://www.ufmt.br/repositorio/> |
| UFTM | Universidade Federal do Triângulo Mineiro | <https://repositorio.uftm.edu.br/> |
| UFS | Universidade Federal de Sergipe | <https://ri.ufs.br/> |
| UFLA | Universidade Federal de Lavras | <https://repositorio.ufla.br/> |
| UFAL | Universidade Federal de Alagoas | <https://repositorio.ufal.br/> |
| UFT | Universidade Federal do Tocantins | <https://repositorio.uft.edu.br/> |
| UFPB | Universidade Federal da Paraíba | <https://repositorio.ufpb.br/> |
| UFSB | Universidade Federal do Sul da Bahia | <https://repositorio.ufsb.edu.br/> |
| UFCG | Universidade Federal de Campina Grande | <https://repositorio.ufcg.edu.br/> |
| UNIFEI | Universidade Federal de Itajubá | <https://repositorio.unifei.edu.br/> |
| UFRR | Universidade Federal de Roraima | <https://repositorio.ufrr.br/> |
| UFCA | Universidade Federal do Cariri | <https://repositorio.ufca.edu.br/> |
| UNIR | Universidade Federal de Rondônia | <https://repositorio.unir.br/> |
| UFOPA | Universidade Federal do Oeste do Pará | <https://repositorio.ufopa.edu.br/> |
| UNIFAP | Universidade Federal do Amapá | <http://tede.unifap.br/> |
| UFRB | Universidade Federal do Recôncavo da Bahia | <https://repositorio.ufrb.edu.br/> |
| UFCSPA | Universidade Federal de Ciências da Saúde de Porto Alegre | <https://repositorio.ufcspa.edu.br/> |
| UFMS | Universidade Federal de Mato Grosso do Sul | <https://repositorio.ufms.br/> |
| UFSM | Universidade Federal de Santa Maria | <https://repositorio.ufsm.br/> |
| UNIFAL | Universidade Federal de Alfenas | <https://repositorio.unifal-mg.edu.br/> |
| UFES | Universidade Federal do Espírito Santo | <https://repositorio.ufes.br/> |
| UFJ | Universidade Federal de Jataí | <https://repositorio.ufj.edu.br/> |
| UFCAT | Universidade Federal de Catalão | <https://repositorio.ufcat.edu.br/> |
| UNICAMP | Universidade Estadual de Campinas | <https://repositorio.unicamp.br/> |
| UNESP | Universidade Estadual Paulista Júlio de Mesquita Filho | <https://repositorio.unesp.br/> |
| UEM | Universidade Estadual de Maringá | <http://repositorio.uem.br/> |
| UEL | Universidade Estadual de Londrina | <https://repositorio.uel.br/> |
| UEPB | Universidade Estadual da Paraíba | <https://repositorio.uepb.edu.br/> |
| UERJ | Universidade do Estado do Rio de Janeiro | <http://www.bdtd.uerj.br/> |
| UECE | Universidade Estadual do Ceará | <http://www.uece.br/repositorio/> |
| UESB | Universidade Estadual do Sudoeste da Bahia | <https://repositorio.uesb.br/> |
| UEFS | Universidade Estadual de Feira de Santana | <http://tede2.uefs.br/> |
| UNIOESTE | Universidade Estadual do Oeste do Paraná | <http://tede.unioeste.br/> |
| UEPG | Universidade Estadual de Ponta Grossa | <http://tede2.uepg.br/> |
| UENF | Universidade Estadual do Norte Fluminense Darcy Ribeiro | <http://www.uenf.br/tede/> |
| UEG | Universidade Estadual de Goiás | <https://repositorio.ueg.br/> |
| UEMG | Universidade do Estado de Minas Gerais | <https://repositorio.uemg.br/> |
| UNICENTRO | Universidade Estadual do Centro-Oeste | <http://tede.unicentro.br/> |
| UENP | Universidade Estadual do Norte do Paraná | <https://repositorio.uenp.edu.br/> |
| UDESC | Universidade do Estado de Santa Catarina | <https://repositorio.udesc.br/> |
| UNEB | Universidade do Estado da Bahia | <https://repositorio.uneb.br/> |
| UNIMONTES | Universidade Estadual de Montes Claros | <https://repositorio.unimontes.br/> |
| PUC-SP | Pontifícia Universidade Católica de São Paulo | <https://repositorio.pucsp.br/> |
| PUCRS | Pontifícia Universidade Católica do Rio Grande do Sul | <https://repositorio.pucrs.br/> |
| Mackenzie | Universidade Presbiteriana Mackenzie | <https://repositorio.mackenzie.br/> |
| Estacio | Universidade Estácio de Sá | <https://repositorio.estacio.br/> |
| PUC Minas | Pontifícia Universidade Católica de Minas Gerais | <https://repositorio.pucminas.br/> |
| PUCPR | Pontifícia Universidade Católica do Paraná | <https://repositorio.pucpr.br/> |
| Feevale | Universidade Feevale | <https://repositorio.feevale.br/> |
| UNISINOS | Universidade do Vale do Rio dos Sinos | <https://repositorio.unisinos.br/> |
| PUC-Rio | Pontifícia Universidade Católica do Rio de Janeiro | <https://maxwell.vrac.puc-rio.br/> |
| UCS | Universidade de Caxias do Sul | <https://repositorio.ucs.br/> |

Some databases limit or block automated access (especially Google Scholar, BDTD and OasisBR) and others may change address or go offline. When that happens, the search continues in the others.

## How to use

1. Type the search terms and, if you like, keywords.
2. Set the quantity (empty = 1000; `ilimitado` = no limit), the years and the languages.
3. Click **Pesquisar** (search). Use **Parar** (stop) to interrupt.
4. Review the table and click **Baixar selecionados** (download selected) or **Baixar todos** (download all).

In the executables, PDFs and saved searches go by default to the <code>Acervus</code> folder in the user directory. The output folder can be changed.

## Installing from source

**Requirement:** Python 3.10 or newer.

```bash
git clone https://github.com/evandrosantos-codes/acervus.git
cd acervus
python -m pip install -r requirements.txt
python main.py
```

Shortcuts: `executar.bat` (Windows) and `sh executar.sh` (macOS/Linux).

### Command line

```bash
python main.py --search "health education" --max-results 10
python main.py --search "health education" --max-results 10 --download
python main.py --help
```

## Project structure

```text
.
├── main.py              # Entry point (window or terminal)
├── src/acervus/
│   ├── __init__.py      # Version
│   └── app.py           # Search, download and interface
├── tests/test_app.py    # Offline tests
├── assets/              # Icons
└── docs/tela.png        # Screenshot
```

## Tests and executables

```bash
python -m unittest discover -s tests -v
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean Acervus.spec
```

`.github/workflows/release.yml` uses PyInstaller on GitHub Actions to build the four packages. Each one is tested with `--selftest` before being published. It is run manually from the Actions tab; the version number comes from `__version__` in `src/acervus/__init__.py`.

## Responsible use

Only publicly available PDFs are downloaded. Respect the terms of use of each database and the copyright of the works.

---

## License

Copyright (c) 2026 Evandro Santos. All rights reserved. See the terms in [LICENSE](LICENSE).

The interface uses [Qt for Python (PySide6)](https://doc.qt.io/qtforpython-6/), distributed under the LGPLv3. Third-party libraries keep their own licenses.

</div>
