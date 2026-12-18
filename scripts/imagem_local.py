#!/usr/bin/env python3
"""Gera imagem GRATIS, sem marca de agua, sem chave e sem conta, no proprio computador do GitHub (CPU).
Modelo: FLUX.2 Klein 4B (Apache 2.0, uso comercial livre) via stable-diffusion.cpp.
Uso: python3 scripts/imagem_local.py "prompt em ingles" saida.jpg [LARGxALT_final] [seed]
Requer: pasta .sd/ criada por scripts/instalar_sd.sh (binario sd-cli + modelos)."""
import os, subprocess, sys, tempfile
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.join(RAIZ, '.sd')
prompt, saida = sys.argv[1], sys.argv[2]
final = sys.argv[3] if len(sys.argv) > 3 else '1080x1920'
seed = sys.argv[4] if len(sys.argv) > 4 else '7'
W, H = map(int, final.split('x'))
# gera pequeno (CPU) mantendo a proporcao, multiplos de 64, e depois amplia/melhora
gw = 576 if H >= W else 1024; gh = 1024 if H >= W else 576
if abs(W / H - 1) < .05: gw = gh = 768
tmp = tempfile.mktemp(suffix='.png')
cmd = [os.path.join(SD, 'sd-cli'), '--diffusion-model', os.path.join(SD, 'flux-2-klein-4b-Q4_K_M.gguf'),
       '--vae', os.path.join(SD, 'flux2-vae.safetensors'), '--llm', os.path.join(SD, 'Qwen3-4B-Q4_K_M.gguf'),
       '-p', prompt, '--cfg-scale', '1.0', '--steps', '4', '-W', str(gw), '-H', str(gh), '-s', seed,
       '--flash-attn', 'off,diffusion=on', '--offload-to-cpu', '-t', str(os.cpu_count() or 2), '-o', tmp]
print(' '.join(cmd[:3]), '...'); r = subprocess.run(cmd)
if r.returncode or not os.path.exists(tmp): sys.exit('sd-cli falhou')
subprocess.run([sys.executable, os.path.join(RAIZ, 'scripts', 'melhorar_imagem.py'), tmp, saida, final], check=True)
