"""Mapa de uma pasta de notas: MAPA.md (lista) e mapa.html (grafo visual), sem modelo e sem rede.

Uso: uv run python scripts/mapa.py <pasta> [pasta_de_saida]

Lê só os .md. Para cada um: título, descrição curta, data e as ligações para outros .md
(links [texto](caminho.md) e [[nome]]). O HTML não carrega nada de fora: abre offline.
"""
import html
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

PULAR = {".git", ".venv", "node_modules", "__pycache__"}
LINK_MD = re.compile(r"\]\(([^)#\s]+\.md)")
LINK_WIKI = re.compile(r"\[\[([^\]|#]+)")


def ler_nota(arq: Path) -> tuple[str, str, str]:
    texto = arq.read_text(encoding="utf-8", errors="replace")
    titulo, desc, corpo = "", "", texto
    cab = re.match(r"---\n(.*?)\n---\n", texto, re.S)  # cabeçalho YAML: só vale o description
    if cab:
        corpo = texto[cab.end():]
        m = re.search(r"^description:\s*(.+)$", cab.group(1), re.M)
        desc = m.group(1).strip() if m else ""
    for linha in corpo.splitlines():
        s = linha.strip()
        if not titulo and s.startswith("# "):
            titulo = s[2:].strip()
        elif not desc and s and not s.startswith(("#", "---", "|", "<", ">", "```")):
            desc = re.sub(r"^[-*+]\s+|\*\*|`", "", s)  # sem marcação de lista, negrito e código
        if titulo and desc:
            break
    return titulo or arq.stem, desc[:140], texto


def montar(pasta: Path) -> tuple[list[dict], list[list[int]]]:
    """Notas e ligações com direção: [i, j] = a nota i aponta para a j."""
    arqs: list[Path] = []
    for raiz, dirs, files in os.walk(pasta, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in PULAR and not d.startswith("."))
        for nome in files:
            if nome.endswith(".md") and nome != "MAPA.md":
                p = Path(raiz) / nome
                if not p.is_symlink() and p.is_file():
                    arqs.append(p)
    arqs.sort()
    idx = {p.resolve(): i for i, p in enumerate(arqs)}
    por_nome = {p.stem.lower(): i for i, p in enumerate(arqs)}
    nos, ligas = [], set()
    for i, p in enumerate(arqs):
        titulo, desc, texto = ler_nota(p)
        rel = p.relative_to(pasta)
        nos.append({"id": i, "caminho": rel.as_posix(), "grupo": rel.parts[0] if len(rel.parts) > 1 else "(raiz)",
                    "titulo": titulo, "desc": desc, "tamanho": p.stat().st_size,
                    "data": date.fromtimestamp(p.stat().st_mtime).isoformat()})
        for alvo in LINK_MD.findall(texto):
            if "://" in alvo or alvo.startswith(("mailto:", "data:")):
                continue
            try:
                j = idx.get((p.parent / alvo).resolve())
            except OSError:
                continue
            if j is not None and j != i:
                ligas.add((i, j))
        for nome in LINK_WIKI.findall(texto):
            j = por_nome.get(Path(nome.strip()).stem.lower())
            if j is not None and j != i:
                ligas.add((i, j))
    return nos, sorted(map(list, ligas))


def escrever_md(nos: list[dict], ligas: list[list[int]], titulo: str) -> str:
    grau = [0] * len(nos)
    for a, b in {(min(a, b), max(a, b)) for a, b in ligas}:
        grau[a] += 1
        grau[b] += 1
    linhas = [f"# Mapa de {titulo}", "",
              f"Gerado por `scripts/mapa.py` em {date.today().isoformat()}: {len(nos)} notas, {len(ligas)} ligações. "
              "Não edite à mão. Consulte antes de procurar arquivo por arquivo.", ""]
    grupo = None
    for n in sorted(nos, key=lambda n: (n["grupo"], n["caminho"])):
        if n["grupo"] != grupo:
            grupo = n["grupo"]
            linhas += ["", f"## {grupo}"]
        desc = f": {n['desc']}" if n["desc"] else ""
        linhas.append(f"- `{n['caminho']}` · **{n['titulo']}**{desc} ({n['data']}, {grau[n['id']]} lig.)")
    return "\n".join(linhas) + "\n"


HTML = (Path(__file__).with_name("mapa_modelo.html")).read_text(encoding="utf-8")


def escrever_html(nos: list[dict], ligas: list[list[int]], titulo: str) -> str:
    # "<" escapado: o texto das notas não pode fechar nem confundir a tag <script>
    dados = json.dumps({"titulo": titulo, "nos": nos, "ligas": ligas}, ensure_ascii=False).replace("<", "\\u003c")
    tit = html.escape(titulo)
    return re.sub(r"__TITULO__|__DADOS__", lambda m: tit if m.group(0) == "__TITULO__" else dados, HTML)


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("uso: mapa.py <pasta> [pasta_de_saida]")
    pasta = Path(sys.argv[1]).resolve()
    saida = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else pasta
    nos, ligas = montar(pasta)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "MAPA.md").write_text(escrever_md(nos, ligas, pasta.name), encoding="utf-8")
    (saida / "mapa.html").write_text(escrever_html(nos, ligas, pasta.name), encoding="utf-8")
    print(f"{len(nos)} notas, {len(ligas)} ligações -> {saida}/MAPA.md e mapa.html")


if __name__ == "__main__":
    main()
