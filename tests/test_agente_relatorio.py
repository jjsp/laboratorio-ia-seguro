"""Relatório da manhã: encadeamento de dois prompts, com um modelo falso no lugar do Ollama."""
from datetime import date

from projeto_ai.agente.relatorio import gerar_relatorio

HOJE = date(2026, 12, 22)
# linhas copiadas dos logs reais (~/.local/state/ecossistema-ia/)
PROVAS_OK = "2026-12-22 05:31 codigo=0 55 passed, 2 deselected in 79.33s (0:01:19)\n"
PROVAS_FALHA = ("2026-12-21 10:54 codigo=1 1 failed, 50 passed, 2 deselected in 86.53s (0:01:26)\n"
                "FAILED tests/test_provas.py::test_prova[sensivel-7] - AssertionError: scripts...\n")
PODAR_OK = ("mcp-buscar.log: 0 linha(s) apagada(s)\n"
            "/app/backend/data/cerebro-consultas.log: 0 linha(s) apagada(s)\n")
BACKUP_OK = "2026-12-22 06:00:06 OK: cópia feita e conferida\n"
BACKUP_FALHA = "2026-12-22 06:00:06 FALHOU: repositório não encontrado\n"


def logs(provas=PROVAS_OK, podar=PODAR_OK, backup=BACKUP_OK, rodou=HOJE):
    return {"provas": (provas, rodou), "podar-logs": (podar, rodou), "backup": (backup, rodou)}


def modelo_falso(*respostas):
    pedidos, fila = [], list(respostas)

    def conversar(modelo, pergunta, **kw):
        pedidos.append(pergunta)
        return {"resposta": fila.pop(0)}

    return conversar, pedidos


def test_dia_sem_falha_nao_chama_o_modelo():
    conversar, pedidos = modelo_falso()
    texto = gerar_relatorio(logs(), HOJE, conversar)
    assert "Tudo certo" in texto and pedidos == []


def test_falha_encadeia_explicacao_e_prioridade():
    conversar, pedidos = modelo_falso("backup: o repositório sumiu", "1. backup: conferir o HD")
    texto = gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, conversar)
    assert "repositório não encontrado" in pedidos[0]
    assert "backup: o repositório sumiu" in pedidos[1]  # a saída do 1º é a entrada do 2º
    assert "❌ backup" in texto and "✅ provas" in texto and "1. backup: conferir o HD" in texto


def test_so_a_ultima_execucao_conta():
    conversar, pedidos = modelo_falso()
    assert "Tudo certo" in gerar_relatorio(logs(provas=PROVAS_FALHA + PROVAS_OK), HOJE, conversar)


def test_prova_que_falhou_leva_os_detalhes_ao_modelo():
    conversar, pedidos = modelo_falso("provas: uma falhou", "1. provas")
    gerar_relatorio(logs(provas=PROVAS_OK + PROVAS_FALHA), HOJE, conversar)
    assert "sensivel-7" in pedidos[0]


def test_rotina_que_nao_rodou_hoje_e_falha():
    conversar, _ = modelo_falso("provas podar-logs backup: paradas", "1. provas podar-logs backup")
    texto = gerar_relatorio(logs(rodou=date(2026, 12, 21)), HOJE, conversar)
    assert texto.count("não rodou hoje") == 3


def test_explicacao_que_esquece_uma_falha_e_descartada():
    conversar, pedidos = modelo_falso("está tudo bem!")
    texto = gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, conversar)
    assert len(pedidos) == 1 and "está tudo bem" not in texto and "❌ backup" in texto


def test_prioridade_que_perde_uma_falha_fica_com_a_explicacao():
    conversar, _ = modelo_falso("backup: o repositório sumiu", "nada urgente")
    texto = gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, conversar)
    assert "backup: o repositório sumiu" in texto and "nada urgente" not in texto


def test_log_vazio_escrito_hoje_e_falha():
    conversar, _ = modelo_falso("backup: vazio", "1. backup")
    assert "❌ backup: log vazio" in gerar_relatorio(logs(backup=""), HOJE, conversar)


def test_falha_da_poda_mostra_a_linha_do_erro():
    conversar, _ = modelo_falso("podar-logs: erro", "1. podar-logs")
    erro = PODAR_OK + "subprocess.CalledProcessError: exit status 1\n"
    assert "❌ podar-logs: subprocess.CalledProcessError" in gerar_relatorio(logs(podar=erro), HOJE, conversar)


def test_modelo_fora_do_ar_nao_derruba_o_placar():
    def conversar(*a, **kw):
        raise SystemExit("O motor 'notebook' não respondeu")  # o que o cliente do Ollama levanta

    assert "❌ backup" in gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, conversar)


def _modelo(resposta, **extra):
    def conversar(modelo, pergunta, **kw):
        return {"resposta": resposta, "tokens_entrada": 40, "tokens_saida": 7, "total_s": 1.5,
                "carga_s": 0.2, "tokens_por_s": 30.0, **extra}
    return conversar


def test_rastro_cada_pedido_vira_uma_etapa_so_com_metadados():
    rastro = {}
    gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, _modelo("backup: falhou"), rastro)
    explicar, priorizar = rastro["voltas"]
    assert (explicar["volta"], explicar["etapa"], explicar["ok"], explicar["faltaram"]) == (1, "explicar", True, 0)
    assert priorizar["etapa"] == "priorizar"
    assert explicar["rotinas_com_falha"] == ["backup"]
    assert explicar["tokens_entrada"] == 40 and explicar["carga_s"] == 0.2 and explicar["duracao_s"] == 1.5
    assert "resposta" not in explicar and isinstance(explicar["inicio_ns"], int)
    assert rastro["desfecho"] == "explicado-e-priorizado" and rastro["rotinas_total"] == 3


def test_rastro_resposta_que_pula_uma_falha_fica_ok_false():
    rastro = {}
    gerar_relatorio(logs(provas=PROVAS_FALHA, backup=BACKUP_FALHA), HOJE, _modelo("backup: falhou"), rastro)
    (volta,) = rastro["voltas"]
    assert (volta["ok"], volta["faltaram"]) == (False, 1)
    assert rastro["desfecho"] == "so-placar"


def test_rastro_ollama_fora_do_ar_vira_volta_com_erro():
    def fora(modelo, pergunta, **kw):
        raise OSError("sem conexão")

    rastro = {}
    gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, fora, rastro)
    (volta,) = rastro["voltas"]
    assert volta["ok"] is False and volta["etapa"] == "explicar" and rastro["desfecho"] == "so-placar"


def test_rastro_dia_sem_falha():
    rastro = {}
    gerar_relatorio(logs(), HOJE, _modelo("x"), rastro)
    assert rastro["desfecho"] == "tudo-certo" and rastro["voltas"] == [] and rastro["rotinas_com_falha"] == []


def test_primeiro_passo_vem_do_codigo_mesmo_se_o_modelo_nao_der():
    conversar, pedidos = modelo_falso("backup: o repositório sumiu", "1. backup")
    texto = gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, conversar)
    assert "primeiro passo" not in pedidos[1]  # o modelo só ordena
    assert "tail -20 ~/.local/state/ecossistema-ia/backup.log" in texto
    assert "provas.log" not in texto  # só das rotinas que falharam


def test_primeiro_passo_tambem_sai_quando_o_modelo_nao_responde():
    def fora(*a, **k):
        raise OSError
    texto = gerar_relatorio(logs(backup=BACKUP_FALHA), HOJE, fora)
    assert "backup.log" in texto
