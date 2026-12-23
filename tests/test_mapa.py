"""O mapa de notas: ligações por link e por [[nome]], e o HTML sem fechar a tag <script>."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("mapa", Path(__file__).resolve().parents[1] / "scripts/mapa.py")
mapa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mapa)


def test_mapa(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a/um.md").write_text("# Um\nLiga em [dois](../dois.md) e [[tres]].\n", encoding="utf-8")
    (tmp_path / "dois.md").write_text("# Dois\n</script> texto\n", encoding="utf-8")
    (tmp_path / "tres.md").write_text("---\ndescription: a terceira\n---\n# Três\nVolta para [[um]].\n", encoding="utf-8")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git/x.md").write_text("# fora\n", encoding="utf-8")
    nos, ligas = mapa.montar(tmp_path)
    assert [n["caminho"] for n in nos] == ["a/um.md", "dois.md", "tres.md"]
    assert ligas == [[0, 1], [0, 2], [2, 0]]  # com direção: quem aponta para quem
    assert "2 lig." in mapa.escrever_md(nos, ligas, "t").splitlines()[-1]  # ida e volta contam uma vez
    assert nos[2]["desc"] == "a terceira"
    assert "</script> texto" not in mapa.escrever_html(nos, ligas, "t")


def test_html_nao_duplica_dados_no_comentario(tmp_path):
    (tmp_path / "nota.md").write_text("# Nota --> teste\nFala de __TITULO__ e __DADOS__.\n", encoding="utf-8")
    nos, ligas = mapa.montar(tmp_path)
    out = mapa.escrever_html(nos, ligas, "meu-proj")
    assert out.count('"nos":') == 1
    assert '"nos":' not in out.splitlines()[1]
    assert "Fala de __TITULO__ e __DADOS__." in out


def test_ignora_diretorio_md_e_poda_pastas_ocultas(tmp_path):
    (tmp_path / "pasta.md").mkdir()
    (tmp_path / ".venv/sub").mkdir(parents=True)
    (tmp_path / ".venv/sub/fora.md").write_text("# fora\n", encoding="utf-8")
    (tmp_path / "ok.md").write_text("# Ok\n", encoding="utf-8")
    nos, _ = mapa.montar(tmp_path)
    assert [n["caminho"] for n in nos] == ["ok.md"]


def test_ignora_links_externos_e_resolve_invalido(tmp_path, monkeypatch):
    (tmp_path / "a.md").write_text(
        "# A\n[ext](https://example.com/README.md) e [local](b.md)\n", encoding="utf-8"
    )
    (tmp_path / "b.md").write_text("# B\n", encoding="utf-8")
    orig_resolve = Path.resolve

    def resolve_windows(self, strict=False):
        if "https:" in str(self):
            raise OSError("WinError 123 simulado")
        return orig_resolve(self, strict=strict)

    monkeypatch.setattr(Path, "resolve", resolve_windows)
    nos, ligas = mapa.montar(tmp_path)
    assert [n["caminho"] for n in nos] == ["a.md", "b.md"]
    assert ligas == [[0, 1]]


def test_main_cria_pasta_saida_e_saida_cp1252(tmp_path, monkeypatch, capsys):
    origem = tmp_path / "proj"
    origem.mkdir()
    (origem / "a.md").write_text("# A\n", encoding="utf-8")
    saida = tmp_path / "destino/novo"
    monkeypatch.setattr("sys.argv", ["mapa.py", str(origem), str(saida)])
    mapa.main()
    assert (saida / "MAPA.md").is_file()
    assert (saida / "mapa.html").is_file()
    capsys.readouterr().out.encode("cp1252")


def test_html_escapa_menor_que(tmp_path):
    (tmp_path / "a.md").write_text("# a <!--<script> b\n", encoding="utf-8")
    nos, ligas = mapa.montar(tmp_path)
    assert "<!--<script>" not in mapa.escrever_html(nos, ligas, "t")
