# 🎒 ARA 950 — Modelos Pequenos

![Demo do ARA 950: modelos entrando nos bolsos da mochila](assets/demo.gif)

<p align="center">
  <img src="assets/logo.svg" width="150" alt="Logo do ARA 950: mochila de bolso com bolsos costurados e etiquetas de peso">
</p>

> **IA capaz rodando no seu bolso, sem nuvem** — arrume a mochila e veja,
> em estimativas rotuladas, que tamanho de modelo caberia no seu aparelho.

O ARA 950 é uma **mochila de bolso** para pensar sobre modelos pequenos
locais: cada modelo do catálogo entra num bolso costurado com etiqueta de
peso (GB de arquivo, GB de RAM, tok/s estimados), e o que não cabe fica no
chão, fora da mochila. Ele responde perguntas do tipo *"um modelo de 7B em
Q4 caberia num celular médio? E rodaria a quantos tokens por segundo,
mais ou menos?"* — com contas simples, transparentes e honestas sobre o
que são: **estimativas grosseiras**.

> ⚠️ **Ressalva honesta:** os modelos do catálogo são **fictícios, de
> brinquedo** (Bolinha, Pipoca, Formiga, Mochila, Trilha, Acampamento,
> Expedição, Montanha), com aptidões inventadas. **Nenhum modelo é baixado
> ou executado**, e a qualidade/velocidade real de qualquer modelo de
> verdade varia muito com arquitetura, runtime, quantização exata,
> temperatura e aparelho. Use só para ordens de grandeza e para aprender
> as contas — não como promessa de desempenho nem recomendação de compra.

## O que ele faz

- **Catálogo de brinquedo rotulado**: 8 modelos fictícios de 0,5B a 14B de
  parâmetros, com quantizações disponíveis (Q2–Q8), contexto máximo e
  aptidões fictícias por tarefa (conversa, código, resumo, tradução,
  escrita, raciocínio).
- **Catálogo de aparelhos**: celular de entrada (4 GB), celular médio
  (8 GB), notebook leve (16 GB), notebook forte (32 GB) e desktop (64 GB),
  cada um com RAM, reserva do sistema e largura de banda de memória
  estimada — ou um aparelho personalizado seu.
- **Estimativas com fórmula aberta** (todas rotuladas como estimativa):
  - tamanho do arquivo ≈ `parâmetros × bits/8 × 1,08` GB;
  - cache KV ≈ `contexto/1000 × parâmetros × 0,02` GB;
  - RAM necessária ≈ arquivo + cache KV + 0,35 GB de runtime;
  - velocidade ≈ `banda de memória ÷ tamanho do arquivo × 0,65` tok/s
    (cada token relê os pesos — é a banda que manda);
  - pontuação = aptidão ajustada pela quantização × bônus de folga de RAM.
- **Recomendação por aparelho/tarefa**: filtra o que cabe na RAM com a
  folga mínima que você pedir, escolhe a melhor quantização de cada modelo
  e ranqueia por aptidão × folga. O que não cabe nem na menor quantização
  é listado fora da mochila, com a RAM mínima estimada.
- **Interface-objeto**: uma mochila de tecido com alças, zíperes, bolsos
  costurados e etiquetas de peso; seletores de aparelho/tarefa/contexto
  numa lista de arrumação de papel pautado.
- **Local e privado**: só biblioteca padrão de Python, zero dependências,
  servidor só em `127.0.0.1:9500`, sem rede externa, sem CDN, sem telemetria.

## Exemplo conferido (demo)

`./bin/ara950 demo` — celular médio + conversa, dados fictícios fixos,
saída real:

```text
ARA 950 — Modelos Pequenos (mochila de bolso)
ESTIMATIVAS GROSSEIRAS com modelos fictícios de brinquedo: nenhum modelo é baixado ou executado, e a qualidade/velocidade real de qualquer modelo de verdade varia muito com arquitetura, runtime, temperatura e aparelho. Use só para ordens de grandeza.

aparelho: Celular médio · RAM 8 GB (reserva do sistema 2,40 GB, disponível 5,60 GB) · banda estimada 25 GB/s
tarefa: conversa — Conversa e perguntas do dia a dia · contexto 4096 tokens · margem de folga 10%

NA MOCHILA (cabe com folga, melhor primeiro — estimativas):
★ recomendado: Trilha 4B Q4 · arquivo 2,16 GB · RAM 2,84 GB (folga 2,76 GB) · ~7,5 tok/s · aptidão 7,2/10 · pontuação 8,09
  #2: Acampamento 7B Q4 · arquivo 3,78 GB · RAM 4,70 GB (folga 0,90 GB) · ~4,3 tok/s · aptidão 7,7/10 · pontuação 7,99
  #3: Expedição 8B Q3 · arquivo 3,24 GB · RAM 4,25 GB (folga 1,35 GB) · ~5,0 tok/s · aptidão 7,5/10 · pontuação 7,93
  #4: Mochila 3B Q5 · arquivo 2,02 GB · RAM 2,62 GB (folga 2,98 GB) · ~8,0 tok/s · aptidão 6,9/10 · pontuação 7,77
  #5: Formiga 1,5B Q5 · arquivo 1,01 GB · RAM 1,49 GB (folga 4,12 GB) · ~16,0 tok/s · aptidão 5,9/10 · pontuação 6,96
  #6: Pipoca 1B Q8 · arquivo 1,08 GB · RAM 1,51 GB (folga 4,09 GB) · ~15,0 tok/s · aptidão 5,5/10 · pontuação 6,50
  #7: Bolinha 0,5B Q8 · arquivo 0,54 GB · RAM 0,93 GB (folga 4,67 GB) · ~30,1 tok/s · aptidão 4,5/10 · pontuação 5,44

FORA DA MOCHILA (não cabe nem na menor quantização):
  Montanha 14B: precisaria de pelo menos 7,17 GB de RAM estimada
```

Repare na lição que a mochila ensina: o maior modelo que cabe nem sempre
é o recomendado — o Trilha 4B Q4 vence o Acampamento 7B porque sobra
folga de RAM e ele é bem mais rápido na banda estimada do celular.

![Print da mochila com os bolsos e etiquetas de peso](assets/print.png)

![Gráfico de RAM estimada por modelo contra a RAM disponível](assets/grafico.svg)

## Como rodar

Requer Python 3.12+ (só biblioteca padrão).

```bash
./bin/ara950 demo                                   # demo fictícia fixa
./bin/ara950 recomendar exemplo/aparelho.json       # seu aparelho/tarefa
./bin/ara950 recomendar --aparelho notebook_leve --tarefa codigo --contexto 8192
./bin/ara950 grafico assets/grafico.svg             # SVG gerado pelo código
./bin/ara950 serve                                  # mochila web em 127.0.0.1:9500
./bin/ara950 --version
./bin/ara950 --help
```

O arquivo de exemplo [`exemplo/aparelho.json`](exemplo/aparelho.json):

```json
{"aparelho": "celular_medio", "tarefa": "conversa", "contexto_tokens": 4096, "margem_folga_pct": 10}
```

`aparelho` também aceita um objeto personalizado, por exemplo
`{"nome": "Tablet da gaveta", "ram_gb": 6, "banda_gb_s": 18, "reserva_sistema_gb": 2}`.
Tarefas: `conversa`, `codigo`, `resumo`, `traducao`, `escrita`,
`raciocinio`. Aparelhos: `celular_entrada`, `celular_medio`,
`notebook_leve`, `notebook_forte`, `desktop`.

## API local

Com `./bin/ara950 serve` no ar (só `127.0.0.1:9500`):

| Rota | O que devolve |
|---|---|
| `GET /` | a mochila web (bolsos, etiquetas, seletores) |
| `GET /api/health` | `{"ok": true, "agente": "ara950", "porta": 9500, ...}` |
| `GET /api/demo` | recomendação da demo em JSON |
| `GET /api/catalogo` | modelos fictícios, aparelhos e tarefas |
| `POST /api/recomendar` | corpo `{"aparelho": ..., "tarefa": ..., "contexto_tokens": ..., "margem_folga_pct": ...}` → ranking completo, com todas as quantizações avaliadas e as fórmulas usadas |

Erros de validação voltam como `400 {"erro": "..."}`; rotas desconhecidas,
`404`.

## Testes

```bash
make test    # unittest: contas, filtro por RAM, ranking, validações,
             # demo/gráfico determinísticos, servidor (health/demo/POST/página)
make check   # testes + gráfico byte a byte (diff) + demo + exemplo
make assets  # redesenha print.png/demo.gif com PIL a partir da demo real
```

## Privacidade

Tudo roda na sua máquina: sem nuvem, sem conta, sem telemetria, sem
download de modelo algum. O servidor escuta só em `127.0.0.1` e não grava
logs de requisições. Seus dados de aparelho/tarefa não saem do processo.

## Limites honestos

- As fórmulas são **ordens de grandeza**: cache KV real depende de camadas,
  cabeças e dimensão; velocidade real depende de runtime, núcleos, GPU/NPU,
  térmicas e do formato exato da quantização.
- Aptidões e penalidades de quantização são **inventadas para o brinquedo**;
  modelos reais de mesmo tamanho variam enormemente de qualidade.
- "Cabe na RAM" aqui ignora fragmentação, outros apps e limites do sistema
  operacional — por isso a margem de folga existe; use-a.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
