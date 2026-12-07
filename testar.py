# -*- coding: utf-8 -*-
"""Roda os 60 gabaritos, cada um num banco recém-criado, e gera relatorio_gabaritos.txt."""
import sqlite3
import sys
import dados
import exercicios

BANCOS = {"escola": (dados.banco_escola, exercicios.escola),
          "loja": (dados.banco_loja, exercicios.loja),
          "biblioteca": (dados.banco_biblioteca, exercicios.biblioteca)}


def novo(seed):
    c = sqlite3.connect(":memory:")
    c.execute("PRAGMA foreign_keys = ON")
    c.executescript(seed)
    return c


def rodar(conn, sql):
    """Executa comando por comando; devolve (colunas, linhas) do último que retornou linhas."""
    ultimo = None
    buf = ""
    for linha in sql.splitlines(keepends=True):
        buf += linha
        if sqlite3.complete_statement(buf):
            cur = conn.execute(buf)
            if cur.description:
                ultimo = ([d[0] for d in cur.description], cur.fetchall())
            buf = ""
    if buf.strip():
        cur = conn.execute(buf)
        if cur.description:
            ultimo = ([d[0] for d in cur.description], cur.fetchall())
    return ultimo


def main():
    out = []
    falhas = 0
    tudo = {}
    for nome, (gerar, exs) in BANCOS.items():
        seed = gerar()
        base = novo(seed)
        lista = exs(base)
        assert len(lista) == 20, (nome, len(lista))
        tudo[nome] = (seed, lista)
        out.append(f"\n{'=' * 70}\nBANCO {nome.upper()}\n{'=' * 70}")
        seq = novo(seed)  # todos em sequência no mesmo banco
        for i, e in enumerate(lista, 1):
            c = novo(seed)
            try:
                res = rodar(c, e["s"])
                if e.get("c"):
                    res = rodar(c, e["c"])
                cols, linhas = res
                status = "OK" if linhas else "VAZIO!"
                if not linhas:
                    falhas += 1
            except Exception as err:
                status, cols, linhas = f"ERRO: {err}", [], []
                falhas += 1
            try:
                r2 = rodar(seq, e["s"])
                if e.get("c"):
                    r2 = rodar(seq, e["c"])
                seq_ok = "igual" if r2 and r2[1] == linhas else "DIFERENTE"
            except Exception as err:
                seq_ok = f"ERRO em sequência: {err}"
            out.append(f"\n[{nome} {i:02d}] {e['t']} ({e['n']}) — {status} — {len(linhas)} linha(s) — sequência: {seq_ok}")
            out.append("  " + e["e"])
            out.append("  colunas: " + ", ".join(cols))
            for l in linhas[:8]:
                out.append("    " + repr(l))
            if len(linhas) > 8:
                out.append(f"    ... (+{len(linhas) - 8})")
    with open("relatorio_gabaritos.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("falhas:", falhas)
    return tudo, falhas


if __name__ == "__main__":
    _, f = main()
    sys.exit(1 if f else 0)
