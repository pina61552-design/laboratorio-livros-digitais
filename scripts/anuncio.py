#!/usr/bin/env python3
"""Monta anuncios (imagem de post, imagem vertical e video curto) a partir de fotos geradas.
Uso: python3 scripts/anuncio.py anuncios/anuncios.json fotos/ saida/
Cada anuncio do JSON tem: id, titulo, subtitulo. A foto de fundo e fotos/<id>.jpg."""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

NUMERO = "946 819 298"
LINK = "wa.me/244946819298"
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VERDE = (37, 211, 102)

def fonte(t): return ImageFont.truetype(FONTE, t)

def cobrir(img, W, H):
    r = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * r) + 1, int(img.height * r) + 1), Image.LANCZOS)
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))

def quebrar(d, texto, f, largura):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if d.textlength(t, font=f) <= largura: atual = t
        else: linhas.append(atual); atual = p
    if atual: linhas.append(atual)
    return linhas

def compor(foto, titulo, sub, W, H):
    base = cobrir(Image.open(foto).convert("RGB"), W, H).convert("RGBA")
    # sombra suave em baixo e em cima para o texto ler-se bem
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sombra)
    for i in range(int(H * 0.62)):
        a = int(215 * (i / (H * 0.62)) ** 1.6)
        sd.line([(0, H - 1 - (int(H * 0.62) - i)), (W, H - 1 - (int(H * 0.62) - i))], fill=(0, 0, 0, a))
    base = Image.alpha_composite(base, sombra)
    d = ImageDraw.Draw(base)
    m = int(W * 0.07); larg = W - 2 * m
    # barra do WhatsApp
    bh = int(H * 0.085); by = H - bh - int(H * 0.04)
    d.rounded_rectangle([m, by, W - m, by + bh], radius=bh // 2, fill=VERDE)
    fb = fonte(int(bh * 0.46)); t = "WhatsApp  " + NUMERO
    d.text((W // 2, by + bh // 2), t, font=fb, fill=(255, 255, 255), anchor="mm")
    fl = fonte(int(bh * 0.30))
    d.text((W // 2, by - int(bh * 0.28)), LINK, font=fl, fill=(255, 255, 255), anchor="mm")
    # titulo e subtitulo
    ft = fonte(int(W * 0.095)); fs = fonte(int(W * 0.05))
    ls = quebrar(d, sub, fs, larg); lt = quebrar(d, titulo, ft, larg)
    y = by - int(bh * 0.28) - int(bh * 0.55)
    for l in reversed(ls):
        y -= int(fs.size * 1.25); d.text((m, y), l, font=fs, fill=(255, 255, 255))
    y -= int(fs.size * 0.6)
    for l in reversed(lt):
        y -= int(ft.size * 1.15); d.text((m, y), l, font=ft, fill=(255, 224, 80))
    return base.convert("RGB")

def main():
    lista = json.load(open(sys.argv[1], encoding="utf-8"))
    fotos, saida = sys.argv[2], sys.argv[3]
    os.makedirs(saida, exist_ok=True)
    quadros = []
    for a in lista:
        foto = os.path.join(fotos, a["id"] + ".jpg")
        compor(foto, a["titulo"], a["subtitulo"], 1080, 1350).save(os.path.join(saida, a["id"] + "_post.jpg"), quality=92)
        vert = os.path.join(saida, a["id"] + "_vertical.jpg")
        compor(foto, a["titulo"], a["subtitulo"], 1080, 1920).save(vert, quality=92)
        quadros.append(vert)
    # video: cada anuncio 6 s com zoom lento, ligados com fusao de 0,5 s
    clips = []
    for i, q in enumerate(quadros):
        c = os.path.join(saida, f"_c{i}.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", q, "-t", "6", "-vf",
            "zoompan=z='min(zoom+0.0007,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1080x1920:fps=25,format=yuv420p",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", c], check=True); clips.append(c)
    video = os.path.join(saida, "anuncio_video.mp4")
    if len(clips) == 1: os.replace(clips[0], video)
    else:
        ins = sum([["-i", c] for c in clips], []); fc = ""; ant = "[0:v]"
        for i in range(1, len(clips)):
            fc += f"{ant}[{i}:v]xfade=transition=fade:duration=0.5:offset={i*5.5}[v{i}];"; ant = f"[v{i}]"
        fc = fc.rstrip(";")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", fc, "-map", ant,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", video], check=True)
    for c in clips:
        if os.path.exists(c): os.remove(c)
    print("feito:", sorted(os.listdir(saida)))

main()
