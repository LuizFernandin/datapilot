# DataPilot

Painel de vendas de e-commerce em [Streamlit](https://streamlit.io/). O DataPilot limpa um CSV de pedidos, calcula indicadores de receita e pedidos concluídos, e permite perguntar sobre esses indicadores em linguagem natural via [OpenRouter](https://openrouter.ai/).

Há duas páginas:

- **Painel** — receita total, pedidos, ticket médio, filtro por categoria e gráfico de receita mensal.
- **Converse com os dados** — chat que envia os indicadores calculados ao modelo e devolve a resposta em Markdown.

## Pré-requisitos

- Python 3.11 ou superior
- Conta no OpenRouter e uma chave de API (somente para o chat)

## Instalação

Na raiz do projeto:

```bash
python -m venv .venv
```

No Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
pip install streamlit pandas plotly openrouter python-dotenv
```

No macOS ou Linux:

```bash
source .venv/bin/activate
pip install streamlit pandas plotly openrouter python-dotenv
```

## Configuração

Crie um arquivo `.env` na raiz do projeto (o mesmo diretório deste README):

```env
OPENROUTER_API_KEY=sua_chave
OPENROUTER_MODEL=openrouter/free
```

| Variável | Uso |
| --- | --- |
| `OPENROUTER_API_KEY` | Chave usada pelo chat para autenticar no OpenRouter. |
| `OPENROUTER_MODEL` | Identificador do modelo no OpenRouter. `openrouter/free` usa um modelo gratuito disponível na conta. |

O painel de métricas funciona sem essas variáveis. O chat só responde depois que as duas estão definidas. Não versione o `.env`.

## Como executar

Os caminhos dos CSVs são relativos ao diretório de trabalho. Rode os comandos na raiz do projeto.

1. Gerar a base limpa a partir de `data/sales.csv`:

```bash
python src/preprocess.py
```

Isso cria `data_processed/sales_clean.csv`.

2. Subir o aplicativo:

```bash
streamlit run src/main.py
```

O Streamlit abre o painel no navegador (em geral em `http://localhost:8501`).

## Fluxo dos dados

```text
data/sales.csv
      │
      ▼
src/preprocess.py     extração, limpeza e cálculo de receita
      │
      ▼
data_processed/sales_clean.csv
      │
      ├── src/app.py       painel e gráfico
      └── src/llm.py       contexto enviado ao modelo
```

O pré-processamento faz o seguinte:

- lê `data/sales.csv` (separador `,`, decimal `.`);
- converte `data` para datetime e cria a coluna `mes` no formato `AAAA-MM`;
- normaliza `status` (remove espaços e deixa em minúsculas);
- remove linhas duplicadas;
- calcula `receita` como `quantidade * preco_unitario`;
- grava `data_processed/sales_clean.csv` com separador `;` e decimal `,`.

## Estrutura

```text
data_pilot/
├── data/
│   └── sales.csv                  pedidos brutos
├── data_processed/
│   └── sales_clean.csv            base usada pelo app
├── src/
│   ├── main.py                    entrada Streamlit e navegação
│   ├── preprocess.py              extração, transformação e carga
│   ├── app.py                     página Painel
│   ├── metrics.py                 indicadores de vendas
│   └── llm.py                     página Converse com os dados
├── .env                           chaves locais (não versionar)
└── README.md
```

## Colunas

Base bruta (`data/sales.csv`):

| Coluna | Descrição |
| --- | --- |
| `pedido_id` | Identificador do pedido |
| `data` | Data do pedido (`AAAA-MM-DD`) |
| `produto` | Nome do produto |
| `categoria` | Categoria usada no filtro do painel |
| `cliente_id` | Identificador do cliente |
| `cidade` | Cidade do pedido |
| `canal` | Canal de venda (marketplace, aplicativo, loja física) |
| `quantidade` | Unidades vendidas |
| `preco_unitario` | Preço unitário |
| `status` | Situação do pedido (`concluido`, `cancelado` e variações de caixa) |

A base processada acrescenta `mes` e `receita`.

## Métricas

Os indicadores em `src/metrics.py` consideram apenas pedidos com `status` igual a `concluido`, exceto a taxa de cancelamento.

| Função | O que calcula |
| --- | --- |
| `receita_total` | Soma de `receita` dos pedidos concluídos |
| `total_pedidos` | Pedidos concluídos distintos |
| `ticket_medio` | Receita total dividida pelo número de pedidos concluídos |
| `produtos_vendidos` | Soma de `quantidade` dos pedidos concluídos |
| `clientes_unicos` | Clientes distintos com pedido concluído |
| `taxa_cancelamento` | Percentual de pedidos distintos com status `cancelado` |
| `receita_por_mes` | Receita concluída agrupada por `mes` |
| `receita_media_por_cliente` | Receita total dividida pelos clientes únicos |
| `produto_mais_vendido` | Produto com maior soma de quantidade |
| `produto_menos_vendido` | Produto com menor soma de quantidade |

No painel, o filtro de categorias da barra lateral restringe o DataFrame antes do cálculo. Sem categoria selecionada, o painel usa a base inteira.

O card de receita e o gráfico de linha usam `receita_por_mes`. Pedidos e ticket médio aparecem nos cards ao lado.

## Chat com os dados

A página **Converse com os dados** não envia o CSV linha a linha. Ela monta um JSON com os indicadores de `metrics.py` (incluindo a série mensal e os produtos mais e menos vendidos) e inclui esse contexto no prompt, junto com a pergunta.

O histórico fica em `st.session_state` e se perde ao recarregar a sessão. Cada pergunta consulta de novo os indicadores da base limpa, sem aplicar o filtro de categorias do painel.

Se a chave ou o modelo não estiverem no `.env`, ou se a chamada ao OpenRouter falhar, o chat mostra uma mensagem na própria conversa em vez de interromper o app.

## Observações

- Rode `python src/preprocess.py` de novo sempre que `data/sales.csv` mudar. O painel lê só `data_processed/sales_clean.csv`.
- `load_data` usa o cache do Streamlit. Depois de regenerar o CSV, use **Clear cache** no menu do Streamlit ou reinicie o processo para ver os dados novos.
- O app precisa ser iniciado a partir da raiz (`streamlit run src/main.py`). Os imports ficam em `src/`, e os CSVs são resolvidos a partir do diretório atual.
