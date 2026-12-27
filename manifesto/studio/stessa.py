"""stessa.py: quanto ogni ripresa somiglia alla voce campione (1 = la stessa persona). Confronto con WavLM addestrato a riconoscere chi parla."""
import sys, json, os, warnings, numpy as np, torch, librosa; warnings.filterwarnings("ignore")
from transformers import WavLMForXVector, Wav2Vec2FeatureExtractor
M=os.environ.get("VOCI_PESI", "/home/user/voci/modelli") + "/wavlm_sv"; fe=Wav2Vec2FeatureExtractor.from_pretrained(M); m=WavLMForXVector.from_pretrained(M).eval()
def imp(p):
    y,_=librosa.load(p,sr=16000); y,_=librosa.effects.trim(y,top_db=35)
    if len(y)<16000*1.5: y=np.tile(y,int(np.ceil(16000*1.5/len(y))))
    with torch.no_grad(): e=m(**fe(y,sampling_rate=16000,return_tensors="pt")).embeddings[0]
    return (e/e.norm()).numpy()
if __name__=="__main__":
    rif=imp(sys.argv[1]); E={p:imp(p) for p in sys.argv[2:]}
    media=np.mean(list(E.values()),0); media/=np.linalg.norm(media)
    for p,e in E.items(): print("%-28s campione %.3f  gruppo %.3f"%("/".join(p.split("/")[-2:]),e@rif,e@media))
