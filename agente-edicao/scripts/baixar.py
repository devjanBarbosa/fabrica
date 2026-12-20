"""Baixa os resultados do Higgsfield com segurança em internet instável.

Uso: python3 baixar.py <lista.txt> <pasta-destino> [paralelos=2]

Cada linha da lista: <nome-do-arquivo> <url>
- baixa para <nome>.part e só renomeia quando terminou;
- pula o que já existe (pode rodar de novo depois de uma queda);
- tenta cada arquivo até 5 vezes; 2 downloads por vez, porque mais que isso trava em conexão fraca.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

lista, destino = Path(sys.argv[1]), Path(sys.argv[2])
paralelos = int(sys.argv[3]) if len(sys.argv) > 3 else 2
destino.mkdir(parents=True, exist_ok=True)
itens = [l.split(None, 1) for l in lista.read_text().splitlines() if l.strip()]


def um(item):
    nome, url = item[0], item[1].strip()
    alvo = destino / nome
    if alvo.exists() and alvo.stat().st_size > 0:
        return f"já existe {nome}"
    part = alvo.with_name(alvo.name + ".part")
    r = subprocess.run(["curl", "-s", "--retry", "5", "--retry-delay", "2", "--retry-all-errors",
                        "--connect-timeout", "15", "--max-time", "240", "-o", str(part), url])
    if r.returncode == 0 and part.exists() and part.stat().st_size > 0:
        part.rename(alvo)
        return f"ok {nome}"
    return f"FALHOU {nome} (rode de novo quando a conexão voltar)"


with ThreadPoolExecutor(paralelos) as ex:
    res = list(ex.map(um, itens))
for r in res:
    print(r)
falhas = sum(r.startswith("FALHOU") for r in res)
print(f"{len(res) - falhas} de {len(res)} prontos")
sys.exit(1 if falhas else 0)
