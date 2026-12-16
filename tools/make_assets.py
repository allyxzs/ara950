#!/usr/bin/env python3
"""Desenha assets/print.png e assets/demo.gif (820×460) com PIL.

Os números vêm da saída real da demo (bolso.core.recomendar) — nada é
inventado na arte. Rode com: python3 tools/make_assets.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "src"))
from bolso.core import recomendar  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LARGURA, ALTURA = 820, 460

FUNDO = (233, 223, 201)
TECIDO = (122, 92, 51)
TECIDO_BOLSO = (138, 106, 60)
TECIDO_FRONTAL = (109, 81, 56)
CONTORNO = (67, 48, 28)
COSTURA = (232, 217, 176)
ETIQUETA = (253, 246, 223)
TINTA = (59, 45, 30)
OURO = (201, 162, 39)
VERMELHO = (176, 74, 50)
VERDE = (76, 122, 63)


def fonte(tamanho, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    for pasta in ("/usr/share/fonts/truetype/dejavu/", ""):
        try:
            return ImageFont.truetype(pasta + nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def gb(valor):
    return f"{valor:.2f}".replace(".", ",") + " GB"


def tracejado(d, xy, cor, largura=2, passo=7):
    (x0, y0), (x1, y1) = xy
    comprimento = max(abs(x1 - x0), abs(y1 - y0)) or 1
    for i in range(0, int(comprimento), passo):
        t0, t1 = i / comprimento, min(i + passo * 0.55, comprimento) / comprimento
        d.line([x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0,
                x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1],
               fill=cor, width=largura)


def retangulo_costurado(d, caixa, preenchimento, raio=10):
    d.rounded_rectangle(caixa, radius=raio, fill=preenchimento,
                        outline=CONTORNO, width=3)
    x0, y0, x1, y1 = caixa
    # costura: retângulo tracejado interno (aproximado por 4 linhas)
    m = 6
    for xy in (((x0 + m, y0 + m), (x1 - m, y0 + m)),
               ((x0 + m, y1 - m), (x1 - m, y1 - m)),
               ((x0 + m, y0 + m), (x0 + m, y1 - m)),
               ((x1 - m, y0 + m), (x1 - m, y1 - m))):
        tracejado(d, xy, COSTURA, 2, 6)


def desenhar(resultado, visiveis=None, ziper=1.0):
    """Uma cena da mochila; visiveis = quantos bolsos já entraram."""
    img = Image.new("RGB", (LARGURA, ALTURA), FUNDO)
    d = ImageDraw.Draw(img)
    # trama do fundo
    for x in range(0, LARGURA, 26):
        d.line([x, 0, x, ALTURA], fill=(224, 212, 184), width=1)
    for y in range(0, ALTURA, 26):
        d.line([0, y, LARGURA, y], fill=(224, 212, 184), width=1)

    d.text((28, 14), "ARA 950 — Modelos Pequenos", font=fonte(23, True),
           fill=TINTA)
    d.text((28, 44), "IA capaz no seu bolso, sem nuvem (estimativas, "
                     "modelos fictícios)", font=fonte(13), fill=(107, 86, 54))

    # alças de ombro + alça de mão
    d.rounded_rectangle([52, 120, 84, 420], radius=16, outline=(109, 81, 56),
                        width=11)
    d.rounded_rectangle([506, 120, 538, 420], radius=16,
                        outline=(109, 81, 56), width=11)
    d.arc([235, 58, 355, 128], start=180, end=360, fill=(93, 70, 48), width=12)

    # corpo da mochila
    d.rounded_rectangle([84, 92, 506, 438], radius=64, fill=TECIDO,
                        outline=CONTORNO, width=3)
    for x in range(96, 500, 9):  # trama do tecido
        d.line([x, 100, x - 26, 430], fill=(114, 86, 47), width=2)

    # zíper de cima + cursor que anda no GIF
    tracejado(d, ((150, 118), (440, 118)), (46, 32, 19), 4, 9)
    zx = 150 + (440 - 150) * ziper
    d.rounded_rectangle([zx - 7, 112, zx + 7, 136], radius=4, fill=OURO,
                        outline=(124, 97, 20), width=2)

    # etiqueta da marca
    d.rounded_rectangle([218, 128, 372, 152], radius=3, fill=(246, 236, 210),
                        outline=(138, 106, 53), width=2)
    d.text((295, 140), "ARA·950 · BOLSO", font=fonte(13, True), fill=TINTA,
           anchor="mm")

    dentro = resultado["na_mochila"]
    if visiveis is None:
        visiveis = len(dentro)
    # bolsos em 2 colunas
    for i, a in enumerate(dentro[:visiveis]):
        col, lin = i % 2, i // 2
        x0 = 108 + col * 198
        y0 = 166 + lin * 62
        x1, y1 = x0 + 186, y0 + 54
        retangulo_costurado(d, [x0, y0, x1, y1], TECIDO_BOLSO, 10)
        tracejado(d, ((x0 + 14, y0 + 11), (x1 - 14, y0 + 11)), (46, 32, 19), 3, 8)
        e = a["escolha"]
        d.text((x0 + 14, y0 + 17), f"{a['nome']} Q{e['bits']}",
               font=fonte(14, True), fill=(253, 243, 216))
        # etiqueta de peso
        d.rounded_rectangle([x0 + 12, y0 + 34, x1 - 10, y0 + 50], radius=3,
                            fill=ETIQUETA, outline=(165, 129, 63), width=1)
        d.ellipse([x0 + 16, y0 + 39, x0 + 22, y0 + 45], outline=(165, 129, 63))
        tok = f"{e['velocidade_tok_s']:.1f}".replace(".", ",")
        d.text((x0 + 27, y0 + 42),
               f"RAM {gb(e['ram_necessaria_gb'])} · ~{tok} tok/s",
               font=fonte(11), fill=(74, 58, 32), anchor="lm")
        if a["posicao"] == 1 and visiveis >= len(dentro):
            d.rounded_rectangle([x0 - 4, y0 - 10, x0 + 118, y0 + 8], radius=3,
                                fill=VERMELHO, outline=(255, 217, 168), width=1)
            d.text((x0 + 57, y0 - 1), "★ RECOMENDADO", font=fonte(11, True),
                   fill=(255, 247, 230), anchor="mm")

    # bolso frontal: o que ficou fora
    fora = resultado["fora_da_mochila"]
    retangulo_costurado(d, [150, 404, 440, 432], TECIDO_FRONTAL, 12)
    texto_fora = ("fora da mochila: " + ", ".join(
        f"{a['nome']} (≥{gb(a['menor_ram_possivel_gb'])})" for a in fora)
        if fora else "tudo coube!")
    d.text((295, 418), texto_fora, font=fonte(12), fill=(246, 236, 210),
           anchor="mm")

    # lista de arrumação (papel pautado)
    d.rounded_rectangle([562, 92, 792, 438], radius=4, fill=(253, 249, 236),
                        outline=(201, 185, 138), width=2)
    for y in range(150, 430, 28):
        d.line([572, y, 782, y], fill=(220, 205, 170), width=1)
    ap = resultado["aparelho"]
    rec = resultado["recomendado"]
    linhas = [
        ("Lista de arrumação", 17, True, TINTA),
        (f"aparelho: {ap['nome']}", 13, False, TINTA),
        (f"RAM disponível ~{gb(ap['ram_disponivel_gb'])}", 13, False, TINTA),
        (f"tarefa: {resultado['tarefa']}", 13, False, TINTA),
        (f"contexto: {resultado['contexto_tokens']} tokens", 13, False, TINTA),
        ("", 13, False, TINTA),
        ("★ recomendado:", 14, True, VERDE),
        (f"{rec['nome']} Q{rec['escolha']['bits']}", 16, True, TINTA),
        (f"arquivo {gb(rec['escolha']['tamanho_gb'])}", 13, False, TINTA),
        (f"folga {gb(rec['escolha']['folga_gb'])}", 13, False, TINTA),
        ("~" + f"{rec['escolha']['velocidade_tok_s']:.1f}".replace(".", ",")
         + " tok/s estimados", 13, False, TINTA),
        ("", 13, False, TINTA),
        ("nada é baixado nem", 12, False, (107, 86, 54)),
        ("executado: é estimativa", 12, False, (107, 86, 54)),
        ("com modelo fictício.", 12, False, (107, 86, 54)),
    ]
    y = 108
    for texto, tam, negrito, cor in linhas:
        if texto:
            d.text((580, y), texto, font=fonte(tam, negrito), fill=cor)
        y += 23 if tam > 14 else 21
    return img


def main():
    resultado = recomendar()
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    desenhar(resultado).save(os.path.join(RAIZ, "assets", "print.png"))

    total = len(resultado["na_mochila"])
    quadros = []
    for i in range(total + 1):  # bolsos entrando um a um
        quadros.append(desenhar(resultado, visiveis=i,
                                ziper=i / max(total, 1)))
    quadros += [desenhar(resultado, ziper=1.0)] * 3  # pausa no final
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"),
                    save_all=True, append_images=quadros[1:],
                    duration=650, loop=0)
    print("assets/print.png e assets/demo.gif gerados da demo real")


if __name__ == "__main__":
    main()
