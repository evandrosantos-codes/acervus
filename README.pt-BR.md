<div align="justify">

<p align="center"><img src="assets/app_icon.png" width="128" alt="Ícone do Acervus"></p>

# Acervus — Busca e download de artigos em bases abertas

[English](README.md) | **Português**

[![Batch](https://img.shields.io/badge/Batch-4D4D4D)](https://learn.microsoft.com/windows-server/administration/windows-commands/windows-commands)
[![Beautiful Soup](https://img.shields.io/badge/Beautiful%20Soup-43853D?logo=python&logoColor=white)](https://www.crummy.com/software/BeautifulSoup/)
[![Compilação](https://img.shields.io/github/actions/workflow/status/evandrosantos-codes/acervus/release.yml?label=compila%C3%A7%C3%A3o)](https://github.com/evandrosantos-codes/acervus/actions/workflows/release.yml)
[![Downloads](https://img.shields.io/github/downloads/evandrosantos-codes/acervus/total?label=downloads&color=2ea44f)](https://github.com/evandrosantos-codes/acervus/releases)
[![Finalidade acadêmica](https://img.shields.io/badge/finalidade-acad%C3%AAmica-6e7781)](#uso-responsável)
[![Licença: direitos reservados](https://img.shields.io/badge/licen%C3%A7a-direitos%20reservados-lightgrey)](LICENSE)
[![PySide6](https://img.shields.io/badge/PySide6-41CD52?logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![Python](https://img.shields.io/badge/Python%203.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Requests](https://img.shields.io/badge/Requests-2CA5E0?logo=python&logoColor=white)](https://requests.readthedocs.io)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![Testes](https://img.shields.io/github/actions/workflow/status/evandrosantos-codes/acervus/tests.yml?label=testes)](https://github.com/evandrosantos-codes/acervus/actions/workflows/tests.yml)
[![Última atualização](https://img.shields.io/github/last-commit/evandrosantos-codes/acervus?label=atualizado)](https://github.com/evandrosantos-codes/acervus/commits/main)
[![Versão](https://img.shields.io/github/v/release/evandrosantos-codes/acervus?label=vers%C3%A3o&color=d5333b)](https://github.com/evandrosantos-codes/acervus/releases/latest)

Aplicação em Python que pesquisa artigos, teses e dissertações em várias bases abertas, ordena por relevância e baixa os PDFs públicos organizados por idioma. Pode ser usada por **interface gráfica (PySide6)** ou por **linha de comando**.

![Interface gráfica do Acervus](docs/tela.png)

---

## Download

Programa pronto, sem instalar Python — em [**Releases**](https://github.com/evandrosantos-codes/acervus/releases/latest):

| Sistema | Arquivo | Como abrir |
|---|---|---|
| Windows 10/11 (64 bits) | [`Acervus-Windows.exe`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-Windows.exe) | Duplo clique. Se o SmartScreen avisar: **Mais informações → Executar assim mesmo** |
| Linux (64 bits, glibc 2.35+) | [`Acervus-Linux`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-Linux) | `chmod +x Acervus-Linux && ./Acervus-Linux` |
| macOS 15+ (Apple Silicon) | [`Acervus-macOS-AppleSilicon.dmg`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-macOS-AppleSilicon.dmg) | Abra o `.dmg` e arraste o app para Aplicativos |
| macOS 15+ (Intel) | [`Acervus-macOS-Intel.dmg`](https://github.com/evandrosantos-codes/acervus/releases/latest/download/Acervus-macOS-Intel.dmg) | Idem |

Os executáveis não têm assinatura digital, por isso o sistema pode pedir confirmação na primeira vez (no macOS: **Ajustes do Sistema → Privacidade e Segurança → Abrir Mesmo Assim**). No Linux, se a janela não abrir, instale `libxcb-cursor0`.

---

## Sumário

- [Recursos](#recursos)
- [Bases consultadas](#bases-consultadas)
- [Como usar](#como-usar)
- [Instalação pelo código-fonte](#instalação-pelo-código-fonte)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Testes e executáveis](#testes-e-executáveis)
- [Uso responsável](#uso-responsável)
- [Licença](#licença)

---

## Recursos

- Busca simultânea em várias bases, sem cadastro e sem chave de acesso.
- Pontuação de relevância calculada no próprio computador.
- Filtro por base e por idioma (português, inglês, espanhol, francês, chinês, alemão).
- Ordenação por fonte e por ano.
- Download em lote dos PDFs públicos, separados em pastas por idioma, com índice `indice_artigos.csv`.
- Importação de artigos por DOI ou URL.
- Salvar e reabrir pesquisas (arquivo `.acervus`).
- Modo terminal para automação.

## Bases consultadas

Todas as consultas são feitas sem cadastro e sem chave de acesso. A lista abaixo é a que está no código do programa.

### Bases gerais

| Base | Site | Endereço consultado |
|---|---|---|
| arXiv | <https://arxiv.org> | `https://export.arxiv.org/api/query` |
| Google Acadêmico | <https://scholar.google.com.br> | `https://scholar.google.com.br/scholar` |
| DOAJ | <https://doaj.org> | `https://doaj.org/api/search/articles` |
| CORE | <https://core.ac.uk> | `https://api.core.ac.uk/v3/search/works` |
| SciELO (metadados via Crossref) | <https://scielo.org> | `https://api.crossref.org/works` |
| BDTD | <https://bdtd.ibict.br> | `https://bdtd.ibict.br/vufind/Search/Results` |
| OasisBR | <https://oasisbr.ibict.br> | `https://oasisbr.ibict.br/vufind/Search/Results` |

### Bases institucionais (30)

| Sigla | Nome | Site |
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

Aparecem no menu **Sobre**, mas não entram na busca automática: [Lattes/CNPq](https://lattes.cnpq.br/); [Periódicos CAPES](https://www.periodicos.capes.gov.br/).

### Universidades brasileiras (76 repositórios)

| Sigla | Universidade | Repositório |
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

Algumas bases limitam ou bloqueiam acessos automatizados (em especial Google Acadêmico, BDTD e OasisBR) e outras podem mudar de endereço ou sair do ar. Quando isso acontece, a busca segue nas demais.

## Como usar

1. Digite os termos e, se quiser, palavras-chave.
2. Ajuste a quantidade (vazio = 1000; `ilimitado` = sem limite), os anos e os idiomas.
3. Clique em **Pesquisar**. Use **Parar** para interromper.
4. Revise a tabela e clique em **Baixar selecionados** ou **Baixar todos**.

Nos executáveis, os PDFs e as pesquisas salvas vão por padrão para a pasta <code>Acervus</code> no diretório do usuário. A pasta de saída pode ser alterada.

## Instalação pelo código-fonte

**Requisito:** Python 3.10 ou mais novo.

```bash
git clone https://github.com/evandrosantos-codes/acervus.git
cd acervus
python -m pip install -r requirements.txt
python main.py
```

Atalhos: `executar.bat` (Windows) e `sh executar.sh` (macOS/Linux).

### Linha de comando

```bash
python main.py --search "educação em saúde" --max-results 10
python main.py --search "educação em saúde" --max-results 10 --download
python main.py --help
```

## Estrutura do projeto

```text
.
├── main.py              # Ponto de entrada (janela ou terminal)
├── src/acervus/
│   ├── __init__.py      # Versão
│   └── app.py           # Busca, download e interface
├── tests/test_app.py    # Testes sem internet
├── assets/              # Ícones
└── docs/tela.png        # Captura de tela
```

## Testes e executáveis

```bash
python -m unittest discover -s tests -v
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean Acervus.spec
```

O arquivo `.github/workflows/release.yml` usa o PyInstaller no GitHub Actions para gerar os quatro pacotes. Cada um é testado com `--selftest` antes de ser publicado. A publicação é iniciada manualmente na aba Actions; o número da versão vem de `__version__`, em `src/acervus/__init__.py`.

## Uso responsável

Somente PDFs disponíveis publicamente são baixados. Respeite os termos de uso de cada base e os direitos autorais das obras.

---

## Licença

Copyright (c) 2026 Evandro Santos. Todos os direitos reservados. Veja as condições em [LICENSE](LICENSE).

A interface usa o [Qt for Python (PySide6)](https://doc.qt.io/qtforpython-6/), distribuído sob a LGPLv3. As bibliotecas de terceiros mantêm suas próprias licenças.

</div>
