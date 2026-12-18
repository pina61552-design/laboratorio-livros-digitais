#!/usr/bin/env bash
# Instala o gerador de imagens local (stable-diffusion.cpp + FLUX.2 Klein 4B) em .sd/
set -e
cd "$(dirname "$0")/.."; mkdir -p .sd; cd .sd
if [ ! -x sd-cli ]; then
  URL=$(curl -s https://api.github.com/repos/leejet/stable-diffusion.cpp/releases/latest | python3 -c "
import sys,json
a=json.load(sys.stdin)['assets']
c=[x['browser_download_url'] for x in a if 'linux' in x['name'].lower() and x['name'].endswith('.zip') and not any(k in x['name'].lower() for k in ('cuda','rocm','vulkan','arm','aarch','win','macos','sycl'))]
print(c[0] if c else '')")
  if [ -n "$URL" ]; then echo "binario: $URL"; curl -sL "$URL" -o sd.zip; unzip -oq sd.zip; rm sd.zip
    F=$(find . -name 'sd-cli' -o -name 'sd' | head -1); if [ -n "$F" ] && [ "$(realpath "$F")" != "$(realpath -m ./sd-cli)" ]; then cp "$F" ./sd-cli; fi; chmod +x sd-cli || true
  fi
  if [ ! -x sd-cli ]; then echo "a compilar..."; git clone -q --depth 1 --recurse-submodules https://github.com/leejet/stable-diffusion.cpp src
    cmake -S src -B src/build -DCMAKE_BUILD_TYPE=Release >/dev/null && cmake --build src/build -j4 --config Release >/dev/null
    cp "$(find src/build -name sd-cli | head -1)" ./sd-cli; fi
fi
dl(){ [ -s "$2" ] || curl -sL --retry 3 "$1" -o "$2"; ls -la "$2"; }
dl https://huggingface.co/unsloth/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q4_K_M.gguf flux-2-klein-4b-Q4_K_M.gguf
dl https://huggingface.co/Comfy-Org/vae-text-encorder-for-flux-klein-4b/resolve/main/split_files/vae/flux2-vae.safetensors flux2-vae.safetensors
dl https://huggingface.co/unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf Qwen3-4B-Q4_K_M.gguf
./sd-cli --help 2>&1 | head -3 || true
