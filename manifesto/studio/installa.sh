#!/bin/bash
# Rimette in piedi lo studio voci (serve solo per REGISTRARE voci nuove, non per fare i film). Circa 10 GB e 15 minuti, tutto gratis e sul computer.
# Uso: bash manifesto/studio/installa.sh            poi:  /home/user/voci/mamba/root/envs/recita/bin/python manifesto/voce_studio.py registra <film>
# Passaggi gia' usati uno per uno il 26-27/12/2026; la sequenza intera non e' ancora stata riprovata da zero.
set -e
QUI=$(cd "$(dirname "$0")" && pwd); V=${VOCI:-/home/user/voci}; export VOCI_PESI=$V/modelli; mkdir -p $V/mamba $V/modelli $V/prove; cd $V
[ -x mamba/mm/bin/micromamba ] || { u=$(curl -fsSL https://conda.anaconda.org/conda-forge/linux-64/repodata.json.zst | zstd -d | grep -o '"micromamba-2[0-9.]*-[0-9]*\.tar\.bz2"' | tr -d '"' | sort -V | tail -1); curl -fsSL -o mamba/mm.tar.bz2 https://conda.anaconda.org/conda-forge/linux-64/$u; mkdir -p mamba/mm; tar -xjf mamba/mm.tar.bz2 -C mamba/mm; }
export MAMBA_ROOT_PREFIX=$V/mamba/root; P=$V/mamba/root/envs/recita/bin/python
[ -x $P ] || mamba/mm/bin/micromamba create -y -q -n recita -c conda-forge --override-channels python=3.12 "pytorch-cpu>=2.9" "blas=*=mkl" torchaudio pip
$P -m pip install -q "transformers==4.57.3" "accelerate==1.12.0" librosa soundfile sox onnxruntime einops pydantic inflect regex pillow faster-whisper praat-parselmouth
$P -m pip install -q --no-deps voxcpm==2.0.3
[ -x .dl/bin/hf ] || { python3 -m venv .dl; .dl/bin/pip install -q "huggingface_hub[hf_xet]"; }
cp $QUI/*.py $QUI/scarica.sh $V/
for m in "openbmb/VoxCPM2 voxcpm2" "facebook/wav2vec2-base-960h w2v2" "microsoft/wavlm-base-plus-sv wavlm_sv" "Systran/faster-whisper-small.en whisper_small" "Systran/faster-whisper-small whisper_multi" "Wespeaker/wespeaker-voxceleb-resnet34-LM wespeaker voxceleb_resnet34_LM.onnx config.yaml" "balacoon/utmos utmos utmos.jit"; do bash scarica.sh $m; done
[ -f modelli/utmos/utmos_cpu.jit ] || python3 -I cpu_jit.py modelli/utmos/utmos.jit modelli/utmos/utmos_cpu.jit
echo "Studio pronto: $P"
