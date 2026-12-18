#!/usr/bin/env python3
"""Melhora imagens geradas de graca (baixa resolucao): ampliacao Lanczos em 2 passos, nitidez suave,
leve contraste/cor e grao fino (tira o aspeto 'plastico'), saida JPG de alta qualidade.
Uso: python3 scripts/melhorar_imagem.py in.jpg [out.jpg] [LARGxALT]   (por defeito 1080x1920 vertical, mantem proporcao e corta ao centro)"""
import sys, numpy as np
from PIL import Image, ImageEnhance, ImageFilter
ent = sys.argv[1]; sai = sys.argv[2] if len(sys.argv) > 2 else ent
W, H = map(int, (sys.argv[3] if len(sys.argv) > 3 else '1080x1920').split('x'))
im = Image.open(ent).convert('RGB')
esc = max(W / im.width, H / im.height)
if esc > 1:   # 2 passos suaves dao menos serrilhado que 1 salto grande
    meio = esc ** .5
    im = im.resize((round(im.width * meio), round(im.height * meio)), Image.LANCZOS)
    im = im.resize((max(W, round(im.width * meio)), max(H, round(im.height * meio))), Image.LANCZOS)
l, t = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((l, t, l + W, t + H))
im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
im = ImageEnhance.Contrast(im).enhance(1.05); im = ImageEnhance.Color(im).enhance(1.06)
r = np.random.default_rng(7); a = np.asarray(im, np.float32) + r.normal(0, 2.2, (H, W, 1)).astype(np.float32)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(sai, quality=95, subsampling=0)
print('imagem melhorada ->', sai, '%dx%d' % (W, H))
