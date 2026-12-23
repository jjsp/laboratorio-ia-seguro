#!/usr/bin/env bash
# Hook SessionStart: avisa quantos cartões de estudo vencem hoje. Sem modelo, custo zero; silêncio se não houver.
arq="$(dirname "$0")/../contexto/estudo/cartoes.md"
n=$(awk -F'|' -v hoje="$(date +%F)" '/^\| [0-9]/ { d=$(NF-1); gsub(/ /,"",d); if (d<=hoje) c++ } END { print c+0 }' "$arq" 2>/dev/null)
[ "${n:-0}" -gt 0 ] && echo "Cartões de estudo vencidos hoje: $n. Avise o Juan em uma linha no começo da primeira resposta desta sessão (sem insistir) e sugira /estudar quando ele tiver 25 minutos."
exit 0
