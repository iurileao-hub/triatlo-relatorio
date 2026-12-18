#!/bin/bash
# Agenda uma rodada de retomada (D2) de UMA raia para depois do reset da cota.
# uso: runner/agendar_retomada.sh <cli> "<AAAA-MM-DD HH:MM>"   (rodar com setsid nohup … &)
# Se a raia do runner principal ainda estiver em curso, espera (tenta a cada 5 min).
set -u
cli=$1; alvo=$(date -d "$2" +%s)
cd "$(dirname "$0")/.."
echo "$(date '+%F %T') agendado: retomada $cli em $2"
agora=$(date +%s); [ "$alvo" -gt "$agora" ] && sleep $((alvo - agora))
while true; do
  saida=$(python3 runner/retomar.py executar --cli="$cli" 2>&1); rc=$?
  echo "$saida" | tail -3
  if [ $rc -ne 0 ] && echo "$saida" | grep -q "ainda em curso\|outra retomada"; then
    echo "$(date '+%F %T') raia ocupada; nova tentativa em 5 min"; sleep 300; continue
  fi
  echo "$(date '+%F %T') rodada terminou (rc=$rc)"; break
done
