import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

spec = importlib.util.spec_from_file_location("podar", Path(__file__).resolve().parents[1] / "scripts/podar_logs.py")
podar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(podar)


def test_apaga_so_o_que_passou_de_90_dias(tmp_path):
    agora = datetime(2026, 12, 21, tzinfo=timezone.utc)
    hora = lambda dias: (agora - timedelta(days=dias)).strftime("%Y-%m-%dT%H:%M:%S%z")
    velha = f'{{"hora": "{hora(91)}", "pergunta": "a"}}\n'
    nova = f'{{"hora": "{hora(89)}", "pergunta": "b"}}\n'
    sem_data = "linha solta\n"
    arq = tmp_path / "x.log"
    arq.write_text(velha + nova + sem_data)
    inode = arq.stat().st_ino
    assert podar.podar(arq, agora) == 1
    assert arq.read_text() == nova + sem_data
    assert arq.stat().st_ino == inode  # quem está com o arquivo aberto continua gravando nele
    assert podar.podar(tmp_path / "nao-existe.log", agora) == 0
