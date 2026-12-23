#!/bin/sh
# Rotina das 5:30 (Fase 5): roda as provas que não dependem do PC e guarda o placar. Sem modelo de fora.
cd "$(dirname "$0")/.." || exit 1
log="${PROVAS_LOG:-$HOME/.local/state/ecossistema-ia/provas.log}"
mkdir -p "$(dirname "$log")"
saida=$("$HOME/.local/bin/uv" run pytest -q -m "not pc" -p no:cacheprovider 2>&1)
codigo=$?
{
  printf '%s codigo=%s %s\n' "$(date '+%F %H:%M')" "$codigo" "$(printf '%s\n' "$saida" | tail -n 1)"
  printf '%s\n' "$saida" | grep -E '^FAILED|❌' | cut -c1-200
} >> "$log"
exit "$codigo"
