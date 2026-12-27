#!/bin/bash
# scarica.sh <repo> <cartella> [file...]: riprova con attese crescenti se il sito limita le richieste
repo=$1; dir=$2; shift 2
for i in 1 2 3 4 5 6 7 8; do
  /home/user/voci/.dl/bin/hf download "$repo" "$@" --local-dir "${VOCI_PESI:-/home/user/voci/modelli}/$dir" >/tmp/dl_$dir.log 2>&1 && { echo "OK $dir $(du -sh /home/user/voci/modelli/$dir | cut -f1)"; exit 0; }
  tail -2 /tmp/dl_$dir.log | cut -c1-300; sleep $((i*15))
done; echo "FALLITO $dir"; exit 1
