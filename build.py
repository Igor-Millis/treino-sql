# -*- coding: utf-8 -*-
"""Testa os gabaritos e monta index.html (página única) a partir de template.html."""
import json
import sys
import dados
import testar

INFO = {
    "escola": ("Escola", "professores, disciplinas, turmas, alunos e notas",
               "-- Banco Escola. Experimente executar (Ctrl+Enter):\nSELECT nome, cidade, data_nascimento\nFROM alunos\nLIMIT 10;\n"),
    "loja": ("Loja", "categorias, clientes, produtos, pedidos e itens",
             "-- Banco Loja. Experimente executar (Ctrl+Enter):\nSELECT nome, preco, estoque\nFROM produtos\nORDER BY preco DESC\nLIMIT 10;\n"),
    "biblioteca": ("Biblioteca", "autores, livros, membros e empréstimos",
                   "-- Banco Biblioteca. Experimente executar (Ctrl+Enter):\nSELECT titulo, ano_publicacao, genero\nFROM livros\nLIMIT 10;\n"),
}

tudo, falhas = testar.main()
if falhas:
    sys.exit("Há gabaritos com problema; veja relatorio_gabaritos.txt")

payload = {}
for nome, (seed, lista) in tudo.items():
    titulo, desc, inicio = INFO[nome]
    payload[nome] = {"nome": titulo, "desc": desc, "inicio": inicio, "seed": seed, "ex": lista}
    with open(f"{nome}.sql", "w", encoding="utf-8") as f:
        f.write(seed)

js = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
html = open("template.html", encoding="utf-8").read().replace("__DADOS__", js)
open("index.html", "w", encoding="utf-8").write(html)
print("index.html:", len(html.encode("utf-8")), "bytes")
