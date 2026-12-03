#!/bin/sh
# Installe la voix neuronale Kokoro-82M (modèle + timbres) depuis le registre npm, hors HuggingFace.
set -e
cd "$(dirname "$0")"
pip install -q kokoro-onnx soundfile
T=$(mktemp -d); (cd "$T" && npm pack -q expo-kokoro@1.1.9 >/dev/null && tar xzf expo-kokoro-1.1.9.tgz)
cp "$T/package/build/kokoro-quantized.onnx" .
echo "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478  kokoro-quantized.onnx" | sha256sum -c
python3 -c "
import numpy as np,glob,os
np.savez('voices.npz',**{os.path.basename(f)[:-4]:np.fromfile(f,np.float32).reshape(-1,1,256) for f in glob.glob('$T/package/build/voices/*.bin')})"
rm -rf "$T"
