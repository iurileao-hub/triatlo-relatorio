#!/bin/bash
# vigia2.sh <linha_inicial> <pid...> : sai no 1º evento que NÃO seja a ladainha da espera de cota, ou se um runner morrer.
LOG=/srv/triatlo/runner.log; N=$1; shift
PAD='concluida|EXCEÇÃO|!!!|=== fim|Traceback|início|esgotad|desist|ABORT'
while true; do
  L=$(tail -n +"$N" "$LOG" | grep -m1 -nE "$PAD")
  if [ -n "$L" ]; then echo "EVENTO (linha $((N - 1 + ${L%%:*}))): ${L#*:}"; echo "--- desde a linha $N:"; tail -n +"$N" "$LOG" | grep -vE 'nova tentativa em|continuação [0-9]+ da criação' ; exit 0; fi
  for P in "$@"; do kill -0 "$P" 2>/dev/null || { echo "RUNNER $P MORREU"; tail -5 "$LOG"; exit 1; }; done
  sleep 30
done
