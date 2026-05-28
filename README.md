# O que o Teorema de Stokes tem a dizer sobre sua carteira de clientes?

Este repositório contém uma pipeline de dados em Python para processamento, análise exploratória e modelagem (incluindo projeções PCA, UMAP e mapas de Stokes) com base em dados de varejo online. A pipeline é modular e dividida em 13 etapas sequenciais automatizadas.

A base teórica e de negócios para a construção desta pipeline foi desenvolvida no artigo:
**[O que o Teorema de Stokes tem a dizer sobre sua carteira de clientes?](https://medium.com/@jorluc/o-que-o-teorema-de-stokes-tem-a-dizer-sobre-sua-carteira-de-clientes-a9e4ad45c)**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20411333.svg)](https://doi.org/10.5281/zenodo.20411333)

## Estrutura do Projeto

* `input/`: Diretório que deve conter os dados brutos de entrada.
* `output/`: Diretório onde todos os arquivos processados (CSVs intermediários), gráficos (`.png`) e relatórios visuais interativos (`.html`) são gerados.
* `step_00.py` a `step_13.py`: Scripts python modulares que formam a pipeline de dados.
* `step_00.py`: O orquestrador principal. Ele verifica os arquivos base necessários e executa sequencialmente os passos de 01 ao 13.
* `POC_01.ipynb`: É o mesmo projeto da pipeline, formatado como um Jupyter Notebook consolidado, especialmente preparado para ser executado de forma iterativa ou diretamente no Google Colab.

## Pré-requisitos

Este projeto utiliza o gerenciador de pacotes e ambientes ultrarrápido **[uv](https://docs.astral.sh/uv/)**. Certifique-se de que o Python 3.13 ou superior está instalado.

Para instalar o `uv`, caso ainda não possua em seu sistema, execute:
```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

*(Para mais opções de instalação do uv, macOS ou Linux, consulte a [documentação oficial](https://docs.astral.sh/uv/getting-started/installation/)).*

## Como Configurar e Rodar o Projeto do Zero

### 1. Sincronizar o Ambiente Virtual

Estando na raiz do projeto (onde os arquivos `pyproject.toml` e `uv.lock` estão localizados), instale todas as dependências e gere o ambiente virtual isolado usando o comando `sync` do `uv`:

```powershell
uv sync
```
Isso criará automaticamente a pasta `.venv` e instalará dependências essenciais do ecossistema de dados, como `pandas`, `scikit-learn`, `umap-learn`, `plotly` e `matplotlib`.

### 2. Configurar a Pasta de Inputs

Para que as análises possam iniciar, certifique-se de que as duas bases de dados brutas necessárias estão posicionadas dentro da pasta `input/`. O projeto buscará exatamente por estes caminhos:
* `input/Year_2009-2010_online_retail_II.csv`
* `input/Year_2010-2011_online_retail_II.csv`

*(Nota: a pasta `output/` começará a ser automaticamente populada com bases incrementais e gráficos assim que o projeto rodar).*

### 3. Executar a Pipeline Completa

Para rodar a pipeline inteira (do Passo 01 ao Passo 13) e gerar todas as modelagens e imagens no `output`, utilize o `uv run` seguido do nome do orquestrador. Isso garante que a execução ocorra estritamente dentro do ambiente virtual `.venv`:

```powershell
uv run step_00.py
```

O script exibirá no terminal a progressão, cuidando de checar pré-requisitos antes de cada chamada. Vale notar que a execução pode demorar um pouco, visto o volume de dados consumido inicialmente (aproximadamente 90MB de histórico) e as modelagens de dimensionalidade nos últimos passos.

### Execução de Passos Isolados (Opcional)

Se houver necessidade de iterar sobre apenas um passo, você pode também executá-lo de forma isolada, contanto que os passos lógicos anteriores já tenham populado o diretório `output/`. Exemplo:

```powershell
uv run step_01.py
uv run step_12.py
```

### Explorando as Análises via Jupyter Notebook

O projeto já incluiu pacotes como `jupyter` e `ipykernel` como dependências base. Para abrir os cadernos interativos em seu navegador local sem precisar configurar kernels manualmente, rode:

```powershell
uv run jupyter notebook
```
E então navegue e abra o arquivo `POC_01.ipynb`. Ou migre para o Google Colaboratory (https://colab.research.google.com/) e execute lá.

Aproveite sem parcimônia!
