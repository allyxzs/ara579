#!/usr/bin/env python3
"""Gera assets/logo.svg, print.png e demo.gif da sala de imprensa (PIL)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from imprensa import core  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 1000, 600
NAVY, PAPEL, OURO, VERMELHO, VERDE, AZUL, MESA = (
    (20, 36, 62), (246, 241, 229), (201, 162, 39), (178, 58, 46),
    (46, 125, 91), (31, 78, 140), (59, 42, 24))
CORES_CUBO = [VERMELHO, AZUL, VERDE, (138, 109, 47), (91, 46, 125), (55, 71, 79)]


def fonte(tamanho, negrito=False):
    caminho = ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
               if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def microfone(d, x, y_base, cor, cubo, valor, rotulo, aceso=False):
    if aceso:
        d.ellipse([x - 42, y_base - 168, x + 42, y_base - 84],
                  outline=OURO, width=4)
    d.rounded_rectangle([x - 17, y_base - 158, x + 17, y_base - 112], 15,
                        fill=(20, 20, 20), outline=(110, 110, 110), width=2)
    for i in range(5):
        yy = y_base - 150 + i * 8
        d.line([x - 14, yy, x + 14, yy], fill=(70, 70, 70), width=2)
    d.line([x, y_base - 112, x - 12, y_base - 40], fill=(30, 30, 30), width=6)
    d.rounded_rectangle([x - 46, y_base - 88, x + 46, y_base - 56], 5,
                        fill=cor, outline=(0, 0, 0), width=2)
    d.text((x, y_base - 72), cubo, font=fonte(13, True), fill=(255, 255, 255),
           anchor="mm")
    d.text((x, y_base - 34), str(valor), font=fonte(24, True), fill=PAPEL,
           anchor="mm")
    d.text((x, y_base - 8), rotulo, font=fonte(14), fill=(232, 223, 196),
           anchor="mm")


def cena(demo, destaque=0, carimbo_ate=None):
    painel = demo["painel"]
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    # parede de logotipos repetidos
    for linha in range(3):
        texto = "ARA 579 · IMPRENSA · " * 4
        d.text((W // 2, 26 + linha * 34), texto, font=fonte(15),
               fill=(58, 76, 108), anchor="mm")
    d.text((W // 2, 138), "ARA 579 — Relações Públicas",
           font=fonte(38, True), fill=PAPEL, anchor="mm")
    d.text((W // 2, 174), "sala de imprensa local: releases, reputação e crise",
           font=fonte(18), fill=(216, 207, 174), anchor="mm")
    # faixa de menções registradas (telejornal)
    m0 = painel["mencoes"]
    d.rectangle([40, 206, W - 40, 252], fill=PAPEL)
    d.rectangle([40, 206, 196, 252], fill=VERMELHO)
    d.text((118, 229), "MENÇÕES", font=fonte(17, True), fill=(255, 255, 255), anchor="mm")
    d.text((214, 229), f'{m0["por_tom"]["positivo"]} positivas · {m0["por_tom"]["neutro"]} neutras · '
           f'{m0["por_tom"]["negativo"]} negativa · alcance {m0["alcance_total_estimado"]}',
           font=fonte(19), fill=(34, 32, 42), anchor="lm")
    # mesa da coletiva
    d.rectangle([40, 336, W - 40, 470], fill=MESA, outline=(36, 24, 9), width=3)
    d.rectangle([40, 336, W - 40, 354], fill=(84, 60, 32))
    r, m = painel["releases"], painel["mencoes"]
    mics = [("TODOS", r["total"], "releases"),
            ("PRONTOS", r["por_status"]["aprovado"], "p/ envio"),
            ("REVISÃO", r["por_status"]["revisao"], "em revisão"),
            ("NO AR", r["por_status"]["publicado"], "publicados"),
            ("ÍNDICE", m["indice_reputacao"], "reputação"),
            ("CRISE", f'{painel["crise"]["percentual_feito"]}%', "checklist")]
    for i, (cubo, valor, rotulo) in enumerate(mics):
        microfone(d, 118 + i * 154, 462, CORES_CUBO[i], cubo, valor, rotulo,
                  aceso=(i == destaque))
    # folha de release sobre a mesa
    d.rectangle([230, 486, 770, 556], fill=PAPEL)
    d.text((250, 500), "RELEASE · cidades", font=fonte(13, True), fill=MESA)
    d.text((250, 528), "Nova unidade de atendimento abre em janeiro",
           font=fonte(16), fill=(34, 32, 42))
    if carimbo_ate:
        d.rounded_rectangle([624, 494, 752, 532], 5, outline=VERDE, width=3)
        d.text((688, 513), carimbo_ate, font=fonte(16, True), fill=VERDE,
               anchor="mm")
    return im


def main():
    demo = core.demo()
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    logo = """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
  <rect width="240" height="240" rx="28" fill="#14243e"/>
  <rect x="98" y="34" width="44" height="66" rx="22" fill="#161616" stroke="#8a8a8a" stroke-width="3"/>
  <path d="M104 52h32M104 66h32M104 80h32" stroke="#555" stroke-width="4"/>
  <path d="M120 100 L106 168" stroke="#161616" stroke-width="9"/>
  <rect x="72" y="118" width="96" height="44" rx="7" fill="#b23a2e"/>
  <text x="120" y="149" text-anchor="middle" font-family="Georgia,serif" font-size="27" font-weight="bold" fill="#ffffff">579</text>
  <text x="120" y="206" text-anchor="middle" font-family="Georgia,serif" font-size="19" letter-spacing="3" fill="#c9a227">IMPRENSA</text>
</svg>
"""
    with open(os.path.join(RAIZ, "assets", "logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo)
    cena(demo, destaque=1, carimbo_ate="APROVADO").save(
        os.path.join(RAIZ, "assets", "print.png"))
    quadros = []
    carimbos = [None, "REVISÃO", "APROVADO", "ENVIADO", "PUBLICADO"]
    for i in range(10):
        carimbo = carimbos[min(i // 2, len(carimbos) - 1)]
        quadros.append(cena(demo, destaque=i % 6, carimbo_ate=carimbo))
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=420, loop=0)
    print("assets gerados: logo.svg, print.png, demo.gif")


if __name__ == "__main__":
    main()
