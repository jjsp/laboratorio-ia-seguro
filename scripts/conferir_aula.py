"""Confere o formato das aulas (skill escrever-aula). Sem modelo e sem rede.

Como gancho commit-msg: conferir_aula.py --commit <arquivo-da-mensagem>.
À mão: conferir_aula.py laboratorio/aula-NN-*.md
"""
import re
import subprocess
import sys
from pathlib import Path

BLOCOS = ("O que é", "No dia a dia", "Por que", "Como", "Tema", "Explique em uma frase")
CODIGO = tuple(f"ecossistema-ia/{pasta}/" for pasta in ("src", "scripts", "infra"))
AULA = re.compile(r"ecossistema-ia/laboratorio/aula-.*\.md")


def faltas(texto: str) -> list[str]:
    """Blocos que faltam em cada seção numerada. Só cobra aula que já tem **Nível:**."""
    if "**Nível:**" not in texto:
        return []
    achadas = []
    for secao in re.split(r"^## ", texto, flags=re.MULTILINE)[1:]:
        titulo = secao.splitlines()[0]
        if re.match(r"\d+\. ", titulo):
            achadas += [f"{titulo}: falta {b}" for b in BLOCOS if f"**{b}:**" not in secao]
    return achadas


def falta_aula(arquivos: list[str], mensagem: str) -> bool:
    return (any(a.startswith(CODIGO) for a in arquivos)
            and not any(a.startswith("ecossistema-ia/laboratorio/") for a in arquivos)
            and "[sem-aula]" not in mensagem)


def _git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", *args],
                          capture_output=True, text=True, check=True).stdout


def main(args: list[str]) -> int:
    if args[:1] == ["--commit"]:
        arquivos = _git("diff", "--cached", "--name-only", "--no-renames").splitlines()
        # confere o que vai no commit, não o que está no disco
        vivas = _git("diff", "--cached", "--name-only", "--diff-filter=AMR").splitlines()
        erros = [f"{a} · {f}" for a in vivas if AULA.fullmatch(a) for f in faltas(_git("show", f":{a}"))]
        if falta_aula(arquivos, Path(args[1]).read_text()):
            erros.append("código mudou e laboratorio/ não: escreva a seção da aula "
                         "(skill escrever-aula) ou ponha [sem-aula] na mensagem")
    else:
        erros = [f"{a} · {f}" for a in args for f in faltas(Path(a).read_text())]
    for erro in erros:
        print(erro, file=sys.stderr)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
