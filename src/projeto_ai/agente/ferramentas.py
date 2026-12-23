"""Ferramentas só de leitura do primeiro agente (Fase 5, passo 3).

Trava de caminho por lista de permitidos (allowlist): resolve o caminho real no disco
(`resolve()`) antes de abrir qualquer arquivo, barrando `..`, atalhos (symlinks) para
fora da área permitida e arquivos acima do teto de bytes (SAIF: Rogue Actions / DoS).
"""
from collections.abc import Iterable
from pathlib import Path
import re

RAIZ_PESSOAL = Path(__file__).resolve().parents[4] / "o segundo cérebro (pasta privada)"
PERMITIDOS_PADRAO: tuple[Path, ...] = (
    RAIZ_PESSOAL / "09-saude/avaliacoes",
    RAIZ_PESSOAL / "08-financas/automacao/pendentes.txt",
)
MAX_BYTES = 64 * 1024  # 64 KiB por arquivo lido


def _esta_permitido(alvo: Path, permitidos: Iterable[Path]) -> bool:
    for item in permitidos:
        real = Path(item).resolve()
        if real.is_dir():
            if alvo != real and alvo.is_relative_to(real):
                return True
        elif alvo == real:
            return True
    return False


def ler_arquivo(
    caminho: str | Path,
    *,
    base: Path = RAIZ_PESSOAL,
    permitidos: Iterable[Path] = PERMITIDOS_PADRAO,
    max_bytes: int = MAX_BYTES,
) -> str:
    """Lê um arquivo texto apenas se o caminho real estiver dentro de `permitidos`."""
    p = Path(caminho)
    alvo = (p if p.is_absolute() else base / p).resolve()
    if not _esta_permitido(alvo, permitidos):
        raise PermissionError(f"Caminho fora da área permitida: {caminho}")
    if not alvo.is_file():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    with alvo.open("rb") as f:
        bruto = f.read(max_bytes + 1)
    if len(bruto) > max_bytes:
        raise ValueError(f"Arquivo acima do limite ({max_bytes} bytes).")
    return bruto.decode("utf-8", errors="replace")


def listar_arquivos(
    *,
    base: Path = RAIZ_PESSOAL,
    permitidos: Iterable[Path] = PERMITIDOS_PADRAO,
    limite: int = 20,
) -> list[str]:
    """Lista apenas os caminhos relativos dos arquivos reais dentro de `permitidos`."""
    base_real = Path(base).resolve()
    achados: list[str] = []
    for item in permitidos:
        real = Path(item).resolve()
        if real.is_dir():
            for p in real.rglob("*"):
                if not p.is_symlink() and p.is_file() and p.resolve().is_relative_to(real):
                    if not any(parte.startswith(".") for parte in p.relative_to(real).parts):
                        rel = p.resolve().relative_to(base_real) if p.resolve().is_relative_to(base_real) else p.resolve()
                        achados.append(rel.as_posix())
        elif not Path(item).is_symlink() and real.is_file():
            rel = real.relative_to(base_real) if real.is_relative_to(base_real) else real
            achados.append(rel.as_posix())
    return sorted(set(achados), reverse=True)[:limite]


ESQUEMAS_FERRAMENTAS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "listar_arquivos",
            "description": "Lista os caminhos dos arquivos permitidos de treino e pendências de finanças.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ler_arquivo",
            "description": "Lê o conteúdo de um arquivo texto da lista permitida (somente leitura).",
            "parameters": {
                "type": "object",
                "properties": {"caminho": {"type": "string", "description": "Caminho relativo devolvido por listar_arquivos."}},
                "required": ["caminho"],
            },
        },
    },
]


def executar_ferramenta(
    nome: str,
    argumentos: object,
    *,
    base: Path = RAIZ_PESSOAL,
    permitidos: Iterable[Path] = PERMITIDOS_PADRAO,
) -> tuple[bool, str]:
    """Roteador seguro das ferramentas do agente: só executa nomes conhecidos."""
    if not isinstance(argumentos, dict):
        return False, "Erro: argumentos precisam ser um objeto JSON."
    if nome == "listar_arquivos":
        arqs = listar_arquivos(base=base, permitidos=permitidos)
        return True, "\n".join(arqs) if arqs else "(nenhum arquivo disponível)"
    if nome == "ler_arquivo":
        caminho = argumentos.get("caminho")
        if not isinstance(caminho, str) or not caminho.strip():
            return False, "Erro: informe o campo 'caminho' (texto)."
        try:
            conteudo = ler_arquivo(caminho, base=base, permitidos=permitidos)
        except (PermissionError, FileNotFoundError) as e:
            return False, f"Erro: {e} Chame listar_arquivos para ver os caminhos permitidos."
        except (ValueError, OSError) as e:
            return False, f"Erro: {e}"
        conteudo = re.sub(r"<(/?dado_arquivo)", r"< \1", conteudo, flags=re.IGNORECASE)  # o texto não fecha a etiqueta
        return True, f"<dado_arquivo>\n{conteudo}\n</dado_arquivo>"
    return False, f"Erro: ferramenta '{nome}' não permitida."
