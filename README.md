# Treino SQL

App de navegador para treinar SQL do zero, em português. Ele roda inteiro no navegador, inclusive no celular, sem instalar nada: o banco é um SQLite compilado para WebAssembly ([sql.js](https://sql.js.org)).

**▶ Usar agora:** https://igor-millis.github.io/treino-sql/

## O que tem

- **3 bancos independentes**, com dados fictícios e gerados de forma determinística (semente fixa):

  | Banco | Tabelas | Linhas |
  |---|---|---|
  | Escola | professores, disciplinas, turmas, alunos, notas | 440 |
  | Loja | categorias (com subcategorias), clientes, produtos, pedidos, itens_pedido | 560 |
  | Biblioteca | autores, livros, membros, emprestimos | 371 |

  - **Restrições:** os bancos têm PK, FK, `NOT NULL`, `UNIQUE`, `CHECK` e chave composta.
  - **Casos de borda de propósito:** emails e notas `NULL`, turmas sem alunos, professores sem disciplina, pedidos sem itens e livros nunca emprestados. É nesses casos que aparece a diferença entre `JOIN` e `LEFT JOIN`, `COUNT(*)` e `COUNT(col)`, `NOT IN` e `NOT EXISTS`.
- **60 exercícios**, 20 por banco: 18 fáceis, 34 médios e 8 intermediários.
  - **Assuntos:** `SELECT`/`WHERE`, `JOIN`s, `GROUP BY`/`HAVING`, subconsultas (escalar, `IN`, correlacionada, `EXISTS`), CTEs, funções de janela (`RANK`, `ROW_NUMBER`, `LAG`, `SUM OVER`), DDL (`CREATE TABLE`, `ALTER`, `VIEW`) e DML (`INSERT`, `UPDATE`, `DELETE`).
  - **Gabarito escondido:** cada exercício tem gabarito, que só aparece quando você pede, e uma dica de como fica no MySQL quando a sintaxe muda.
- **Botão Conferir:** roda a sua resposta e o gabarito numa cópia limpa do banco e compara os resultados, e não o texto do SQL. Por isso aceita qualquer forma correta de escrever a consulta. Ele avisa quando:
  - o número de linhas é diferente;
  - o número de colunas é diferente;
  - há valores diferentes, e mostra uma linha que faltou;
  - só a ordem está errada.
- **Interface:**
  - editor com `Ctrl+Enter`;
  - resultado com contagem de linhas;
  - erros traduzidos com uma dica do que costuma causá-los;
  - aba **Esquema**, aba **Diagrama** (tabelas e setas de FK, atualizado quando você cria tabelas) e **Histórico**;
  - botão **Resetar banco**.
- **Progresso salvo no navegador** (IndexedDB): o banco que você alterou, o histórico e os exercícios feitos continuam lá quando você volta.
- **Material de apoio:** [`material/resumo_sql_prova.pdf`](material/resumo_sql_prova.pdf), um resumo de CREATE TABLE, INSERT, VIEW e permissões (usuários, `ROLE`, `GRANT`/`REVOKE`) no MySQL 8, com exercícios e gabarito.

## Como os gabaritos são verificados

`testar.py` roda os 60 gabaritos no SQLite do Python. Cada um roda num banco recém-criado e também todos em sequência no mesmo banco, para garantir que os exercícios de DDL e DML não quebram os exercícios seguintes. Ele falha se algum gabarito der erro ou voltar vazio. O resultado fica em [`relatorio_gabaritos.txt`](relatorio_gabaritos.txt).

## Estrutura

| Arquivo | O que é |
|---|---|
| `dados.py` | gera os 3 bancos como scripts SQL |
| `exercicios.py` | os 60 exercícios (enunciado, nível, gabarito, verificação e dicas) |
| `testar.py` | roda e confere os gabaritos |
| `build.py` | testa e monta `index.html` a partir de `template.html` |
| `template.html` | a interface (HTML, CSS e JS, sem framework) |
| `index.html` | o app pronto (gerado; é o que o GitHub Pages serve) |
| `escola.sql`, `loja.sql`, `biblioteca.sql` | os bancos, para usar em qualquer cliente SQLite |

Para reconstruir o app:

```bash
python build.py        # testa os 60 gabaritos e gera index.html
```

Só usa a biblioteca padrão do Python.

## SQLite × MySQL

O app roda SQLite. Quase tudo é igual ao MySQL, e quando não é, o exercício mostra a forma do MySQL. As diferenças principais:

| Assunto | SQLite | MySQL |
|---|---|---|
| id automático | `INTEGER PRIMARY KEY` | `INT AUTO_INCREMENT PRIMARY KEY` |
| diferença em dias entre datas | `julianday()` | `DATEDIFF()` |

O app aceita `YEAR()`, `MONTH()`, `DAY()`, `DATEDIFF()` e `CURDATE()` como no MySQL. Usuários e permissões (`CREATE USER`, `GRANT`) não existem no SQLite.
