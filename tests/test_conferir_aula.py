import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from conferir_aula import faltas, falta_aula

BOA = """# Aula
**Nível:** Iniciante
## 1. Token
- **O que é:** x
- **No dia a dia:** x
- **Por que:** x
- **Como:** x
- **Tema:** x
- **Explique em uma frase:** x
## Teste-se
"""


def test_aula_no_padrao_passa():
    assert faltas(BOA) == []


def test_secao_numerada_sem_bloco_e_apontada():
    assert faltas(BOA.replace("- **Como:** x\n", "")) == ["1. Token: falta Como"]


def test_ultima_secao_nao_empresta_bloco_da_seguinte():
    texto = BOA.replace("- **Tema:** x\n", "") + "**Tema:** solto\n"
    assert faltas(texto) == ["1. Token: falta Tema"]


def test_aula_ainda_sem_nivel_nao_e_cobrada():
    assert faltas("## 1. Antiga\n- **O que fizemos:** x\n") == []


def test_codigo_sem_aula_e_barrado_e_sem_aula_libera():
    codigo = ["ecossistema-ia/src/projeto_ai/x.py"]
    assert falta_aula(codigo, "muda x")
    assert not falta_aula(codigo, "muda x [sem-aula]")
    assert not falta_aula(codigo + ["ecossistema-ia/laboratorio/aula-11.md"], "muda x")
    assert not falta_aula(["o segundo cérebro (pasta privada)scripts/y.py"], "outro projeto")
