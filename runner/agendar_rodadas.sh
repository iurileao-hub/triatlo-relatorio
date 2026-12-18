#!/bin/bash
# Rodadas de retomada (D2) de UMA raia até não sobrar nada, ou até o teto de rodadas.
# uso: runner/agendar_rodadas.sh <cli> "<AAAA-MM-DD HH:MM>"   (rodar com setsid nohup … &)
# Raia do runner principal em curso → espera 5 min. Rodada terminou com pendências → espera 30 min
# e faz outra (em janela sem cota, cada item falha rápido e espera 10+30 min: a rodada se autorregula).
set -u
cli=$1; alvo=$(date -d "$2" +%s); TETO=16
cd "$(dirname "$0")/.."
echo "$(date '+%F %T') agendado: rodadas $cli a partir de $2 (teto $TETO)"
agora=$(date +%s); [ "$alvo" -gt "$agora" ] && sleep $((alvo - agora))
rodada=0
while [ $rodada -lt $TETO ]; do
  saida=$(python3 runner/retomar.py executar --cli="$cli" 2>&1); rc=$?
  echo "$saida" | tail -2
  if [ $rc -ne 0 ] && echo "$saida" | grep -q "ainda em curso\|outra retomada"; then
    sleep 300; continue
  fi
  rodada=$((rodada + 1))
  resta=$(python3 runner/retomar.py plano --cli="$cli" 2>/dev/null | wc -l)
  echo "$(date '+%F %T') rodada $rodada terminou (rc=$rc); pendentes: $resta"
  [ "$resta" -eq 0 ] && { echo "$(date '+%F %T') raia $cli FECHADA"; break; }
  sleep 1800
done
