"""Núcleo do ARA 950 — Modelos Pequenos (mochila de bolso).

Catálogo de modelos de BRINQUEDO, com nomes fictícios: nenhum modelo é
baixado, executado ou recomendado de verdade. As contas são estimativas
grosseiras e rotuladas como tal — servem para entender ordens de grandeza
(tamanho ≈ parâmetros × bits, RAM com cache KV, velocidade limitada pela
largura de banda de memória), não para prever desempenho real.
"""

from __future__ import annotations

import html
import math

AVISO = (
    "ESTIMATIVAS GROSSEIRAS com modelos fictícios de brinquedo: nenhum "
    "modelo é baixado ou executado, e a qualidade/velocidade real de "
    "qualquer modelo de verdade varia muito com arquitetura, runtime, "
    "temperatura e aparelho. Use só para ordens de grandeza."
)

# Constantes das estimativas (documentadas no README).
OVERHEAD_ARQUIVO = 1.08       # +8% sobre os pesos (metadados, escalas…)
RUNTIME_GB = 0.35             # runtime + buffers, chute rotulado
KV_GB_POR_BILHAO_E_1K = 0.02  # cache KV estimado: 0,02 GB por bilhão de
#                               parâmetros a cada 1.000 tokens de contexto
EFICIENCIA_BANDA = 0.65       # fração da banda que vira leitura de pesos

TAREFAS = {
    "conversa": "Conversa e perguntas do dia a dia",
    "codigo": "Ajuda com código",
    "resumo": "Resumir e organizar textos",
    "traducao": "Tradução entre idiomas",
    "escrita": "Escrita criativa e rascunhos",
    "raciocinio": "Raciocínio passo a passo",
}

# Aptidões fictícias de 0 a 10 por tarefa (brinquedo rotulado).
MODELOS = [
    {"id": "bolinha-05", "nome": "Bolinha 0,5B", "parametros_b": 0.5,
     "contexto_max": 4096, "quantizacoes_bits": [2, 3, 4, 8],
     "aptidoes": {"conversa": 4.5, "codigo": 3.0, "resumo": 4.0,
                  "traducao": 4.0, "escrita": 3.5, "raciocinio": 2.5}},
    {"id": "pipoca-1", "nome": "Pipoca 1B", "parametros_b": 1.0,
     "contexto_max": 8192, "quantizacoes_bits": [2, 3, 4, 5, 8],
     "aptidoes": {"conversa": 5.5, "codigo": 4.0, "resumo": 5.5,
                  "traducao": 5.0, "escrita": 5.0, "raciocinio": 3.5}},
    {"id": "formiga-15", "nome": "Formiga 1,5B", "parametros_b": 1.5,
     "contexto_max": 8192, "quantizacoes_bits": [2, 3, 4, 5, 8],
     "aptidoes": {"conversa": 6.0, "codigo": 5.5, "resumo": 6.0,
                  "traducao": 5.5, "escrita": 5.5, "raciocinio": 4.5}},
    {"id": "mochila-3", "nome": "Mochila 3B", "parametros_b": 3.0,
     "contexto_max": 16384, "quantizacoes_bits": [2, 3, 4, 5, 8],
     "aptidoes": {"conversa": 7.0, "codigo": 6.5, "resumo": 7.0,
                  "traducao": 6.5, "escrita": 6.5, "raciocinio": 5.5}},
    {"id": "trilha-4", "nome": "Trilha 4B", "parametros_b": 4.0,
     "contexto_max": 32768, "quantizacoes_bits": [3, 4, 5, 8],
     "aptidoes": {"conversa": 7.5, "codigo": 7.0, "resumo": 7.5,
                  "traducao": 7.0, "escrita": 7.0, "raciocinio": 6.0}},
    {"id": "acampamento-7", "nome": "Acampamento 7B", "parametros_b": 7.0,
     "contexto_max": 32768, "quantizacoes_bits": [2, 3, 4, 5, 8],
     "aptidoes": {"conversa": 8.0, "codigo": 8.0, "resumo": 8.0,
                  "traducao": 7.5, "escrita": 7.5, "raciocinio": 7.0}},
    {"id": "expedicao-8", "nome": "Expedição 8B", "parametros_b": 8.0,
     "contexto_max": 65536, "quantizacoes_bits": [3, 4, 5, 8],
     "aptidoes": {"conversa": 8.5, "codigo": 8.5, "resumo": 8.5,
                  "traducao": 8.0, "escrita": 8.0, "raciocinio": 7.5}},
    {"id": "montanha-14", "nome": "Montanha 14B", "parametros_b": 14.0,
     "contexto_max": 65536, "quantizacoes_bits": [3, 4, 5, 8],
     "aptidoes": {"conversa": 9.0, "codigo": 9.0, "resumo": 9.0,
                  "traducao": 8.5, "escrita": 8.5, "raciocinio": 8.5}},
]

# Penalidade fictícia de aptidão por quantização (menos bits, mais perda).
FATOR_QUANT = {2: 0.72, 3: 0.88, 4: 0.96, 5: 0.98, 8: 1.0, 16: 1.0}

APARELHOS = {
    "celular_entrada": {"nome": "Celular de entrada", "ram_gb": 4.0,
                        "banda_gb_s": 12.0, "reserva_sistema_gb": 1.6},
    "celular_medio": {"nome": "Celular médio", "ram_gb": 8.0,
                      "banda_gb_s": 25.0, "reserva_sistema_gb": 2.4},
    "notebook_leve": {"nome": "Notebook leve", "ram_gb": 16.0,
                      "banda_gb_s": 50.0, "reserva_sistema_gb": 4.0},
    "notebook_forte": {"nome": "Notebook forte", "ram_gb": 32.0,
                       "banda_gb_s": 90.0, "reserva_sistema_gb": 6.0},
    "desktop": {"nome": "Desktop", "ram_gb": 64.0,
                "banda_gb_s": 120.0, "reserva_sistema_gb": 8.0},
}

PEDIDO_DEMO = {"aparelho": "celular_medio", "tarefa": "conversa",
               "contexto_tokens": 4096, "margem_folga_pct": 10}


def tamanho_gb(parametros_b: float, bits: int) -> float:
    """Estimativa: parâmetros × bits/8 × overhead (GB decimais)."""
    return parametros_b * bits / 8 * OVERHEAD_ARQUIVO


def cache_kv_gb(parametros_b: float, contexto_tokens: int) -> float:
    """Estimativa grosseira do cache KV para o contexto em uso."""
    return contexto_tokens / 1000 * parametros_b * KV_GB_POR_BILHAO_E_1K


def ram_necessaria_gb(parametros_b: float, bits: int,
                      contexto_tokens: int) -> float:
    return (tamanho_gb(parametros_b, bits)
            + cache_kv_gb(parametros_b, contexto_tokens) + RUNTIME_GB)


def velocidade_tok_s(banda_gb_s: float, tamanho: float) -> float:
    """Estimativa: cada token relê os pesos; banda ÷ tamanho × eficiência."""
    if tamanho <= 0:
        raise ValueError("tamanho precisa ser positivo")
    return banda_gb_s / tamanho * EFICIENCIA_BANDA


def _numero(valor, campo: str, minimo: float, maximo: float) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{campo} precisa ser um número")
    valor = float(valor)
    if not math.isfinite(valor) or not minimo <= valor <= maximo:
        raise ValueError(f"{campo} precisa estar entre {minimo} e {maximo}")
    return valor


def resolver_aparelho(entrada) -> dict:
    if isinstance(entrada, str):
        if entrada not in APARELHOS:
            raise ValueError(
                "aparelho desconhecido; opções: " + ", ".join(APARELHOS)
                + " (ou um objeto {nome, ram_gb, banda_gb_s, "
                  "reserva_sistema_gb})")
        return {"id": entrada, **APARELHOS[entrada]}
    if isinstance(entrada, dict):
        nome = entrada.get("nome", "Aparelho personalizado")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("aparelho.nome precisa ser um texto não vazio")
        aparelho = {
            "id": "personalizado", "nome": nome.strip()[:60],
            "ram_gb": _numero(entrada.get("ram_gb"), "aparelho.ram_gb", 1, 1024),
            "banda_gb_s": _numero(entrada.get("banda_gb_s"),
                                  "aparelho.banda_gb_s", 1, 5000),
            "reserva_sistema_gb": _numero(
                entrada.get("reserva_sistema_gb", 0),
                "aparelho.reserva_sistema_gb", 0, 512),
        }
        if aparelho["reserva_sistema_gb"] >= aparelho["ram_gb"]:
            raise ValueError("reserva do sistema precisa ser menor que a RAM")
        return aparelho
    raise ValueError("aparelho precisa ser um id do catálogo ou um objeto")


def avaliar_modelo(modelo: dict, aparelho: dict, tarefa: str,
                   contexto_tokens: int, margem_folga_pct: float) -> dict:
    """Avalia todas as quantizações de um modelo e escolhe a melhor que cabe.

    'Cabe com folga': RAM necessária ≤ RAM disponível − margem. Entre as
    quantizações que cabem, vence a maior pontuação aptidão × folga.
    """
    disponivel = aparelho["ram_gb"] - aparelho["reserva_sistema_gb"]
    teto = disponivel * (1 - margem_folga_pct / 100)
    contexto_uso = min(contexto_tokens, modelo["contexto_max"])
    opcoes = []
    for bits in modelo["quantizacoes_bits"]:
        tam = tamanho_gb(modelo["parametros_b"], bits)
        ram = ram_necessaria_gb(modelo["parametros_b"], bits, contexto_uso)
        folga = disponivel - ram
        aptidao = modelo["aptidoes"][tarefa] * FATOR_QUANT[bits]
        # aptidão × folga: folga relativa (0..1) rende até +25% de bônus.
        pontuacao = aptidao * (1 + 0.25 * max(0.0, min(folga / disponivel, 1.0)))
        opcoes.append({
            "bits": bits, "tamanho_gb": round(tam, 3),
            "cache_kv_gb": round(cache_kv_gb(modelo["parametros_b"],
                                             contexto_uso), 3),
            "ram_necessaria_gb": round(ram, 3),
            "folga_gb": round(folga, 3),
            "velocidade_tok_s": round(
                velocidade_tok_s(aparelho["banda_gb_s"], tam), 1),
            "aptidao_estimada": round(aptidao, 2),
            "pontuacao": round(pontuacao, 3),
            "cabe_com_folga": ram <= teto,
        })
    cabem = [o for o in opcoes if o["cabe_com_folga"]]
    melhor = (max(cabem, key=lambda o: (o["pontuacao"],
                                        o["velocidade_tok_s"]))
              if cabem else None)
    menor = min(opcoes, key=lambda o: o["ram_necessaria_gb"])
    return {
        "id": modelo["id"], "nome": modelo["nome"],
        "parametros_b": modelo["parametros_b"],
        "contexto_max": modelo["contexto_max"],
        "contexto_uso": contexto_uso,
        "contexto_limitado": contexto_uso < contexto_tokens,
        "cabe": melhor is not None,
        "escolha": melhor,
        "menor_ram_possivel_gb": menor["ram_necessaria_gb"],
        "opcoes": opcoes,
    }


def recomendar(pedido: dict | None = None) -> dict:
    pedido = dict(PEDIDO_DEMO if pedido is None else pedido)
    if not isinstance(pedido, dict):
        raise ValueError("pedido precisa ser um objeto JSON")
    desconhecidos = set(pedido) - {"aparelho", "tarefa", "contexto_tokens",
                                   "margem_folga_pct"}
    if desconhecidos:
        raise ValueError("campos desconhecidos: "
                         + ", ".join(sorted(desconhecidos)))
    aparelho = resolver_aparelho(pedido.get("aparelho", "celular_medio"))
    tarefa = pedido.get("tarefa", "conversa")
    if tarefa not in TAREFAS:
        raise ValueError("tarefa desconhecida; opções: " + ", ".join(TAREFAS))
    contexto = pedido.get("contexto_tokens", 4096)
    if isinstance(contexto, bool) or not isinstance(contexto, int):
        raise ValueError("contexto_tokens precisa ser um inteiro")
    if not 256 <= contexto <= 262144:
        raise ValueError("contexto_tokens precisa estar entre 256 e 262144")
    margem = _numero(pedido.get("margem_folga_pct", 10),
                     "margem_folga_pct", 0, 90)

    avaliados = [avaliar_modelo(m, aparelho, tarefa, contexto, margem)
                 for m in MODELOS]
    dentro = sorted((a for a in avaliados if a["cabe"]),
                    key=lambda a: (-a["escolha"]["pontuacao"],
                                   -a["escolha"]["velocidade_tok_s"],
                                   a["nome"]))
    fora = sorted((a for a in avaliados if not a["cabe"]),
                  key=lambda a: a["menor_ram_possivel_gb"])
    for posicao, item in enumerate(dentro, 1):
        item["posicao"] = posicao
    disponivel = aparelho["ram_gb"] - aparelho["reserva_sistema_gb"]
    return {
        "aviso": AVISO,
        "aparelho": {**aparelho, "ram_disponivel_gb": round(disponivel, 2)},
        "tarefa": tarefa, "tarefa_descricao": TAREFAS[tarefa],
        "contexto_tokens": contexto, "margem_folga_pct": margem,
        "recomendado": dentro[0] if dentro else None,
        "na_mochila": dentro,
        "fora_da_mochila": fora,
        "formulas": {
            "tamanho_gb": "parametros_b × bits/8 × 1,08",
            "cache_kv_gb": "contexto/1000 × parametros_b × 0,02",
            "ram_necessaria_gb": "tamanho + cache KV + 0,35 (runtime)",
            "velocidade_tok_s": "banda_gb_s ÷ tamanho_gb × 0,65",
            "pontuacao": "aptidão ajustada × (1 + 0,25 × folga relativa)",
        },
    }


def catalogo() -> dict:
    return {"aviso": AVISO, "tarefas": TAREFAS, "aparelhos": APARELHOS,
            "modelos": MODELOS}


def grafico_svg(resultado: dict | None = None) -> str:
    """SVG determinístico: RAM estimada por modelo × RAM disponível."""
    r = resultado or recomendar()
    itens = sorted(r["na_mochila"] + r["fora_da_mochila"],
                   key=lambda a: (a["escolha"] or {}).get(
                       "ram_necessaria_gb", a["menor_ram_possivel_gb"]))
    disponivel = r["aparelho"]["ram_disponivel_gb"]
    maior = max([disponivel] + [
        (a["escolha"] or {}).get("ram_necessaria_gb",
                                 a["menor_ram_possivel_gb"]) for a in itens])
    largura, altura = 820, 460
    x0, x1 = 190, 760
    escala = (x1 - x0) / (maior * 1.08)
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="820" height="460" fill="#f3ead8"/>',
        '<text x="30" y="40" font-family="monospace" font-size="20" '
        'fill="#3b2d1e">ARA 950 — o que cabe na mochila (estimativas)</text>',
        f'<text x="30" y="64" font-family="monospace" font-size="13" '
        f'fill="#6b5636">{html.escape(r["aparelho"]["nome"])} · '
        f'RAM disponível estimada {disponivel:.1f} GB · tarefa '
        f'{html.escape(r["tarefa"])} · modelos fictícios</text>',
    ]
    y = 92
    for a in itens:
        ram = (a["escolha"] or {}).get("ram_necessaria_gb",
                                       a["menor_ram_possivel_gb"])
        cor = "#4c7a3f" if a["cabe"] else "#b04a32"
        rotulo = (f'Q{a["escolha"]["bits"]}' if a["cabe"]
                  else "não cabe nem no menor")
        linhas.append(
            f'<text x="30" y="{y + 15}" font-family="monospace" '
            f'font-size="13" fill="#3b2d1e">{html.escape(a["nome"])}</text>')
        linhas.append(
            f'<rect x="{x0}" y="{y}" width="{ram * escala:.1f}" height="20" '
            f'rx="4" fill="{cor}"/>')
        linhas.append(
            f'<text x="{x0 + ram * escala + 8:.1f}" y="{y + 15}" '
            f'font-family="monospace" font-size="12" fill="#3b2d1e">'
            f'{ram:.2f} GB · {rotulo}</text>')
        y += 40
    x_disp = x0 + disponivel * escala
    linhas.append(
        f'<line x1="{x_disp:.1f}" y1="80" x2="{x_disp:.1f}" y2="{y}" '
        'stroke="#8a5a1e" stroke-width="2" stroke-dasharray="6 4"/>')
    linhas.append(
        f'<text x="{x_disp + 6:.1f}" y="80" font-family="monospace" '
        f'font-size="12" fill="#8a5a1e">RAM disponível {disponivel:.1f} GB</text>')
    linhas.append(
        '<text x="30" y="440" font-family="monospace" font-size="11" '
        'fill="#6b5636">Estimativas grosseiras com modelos fictícios — '
        'nada é baixado ou executado.</text>')
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
