# -*- coding: utf-8 -*-
"""Gera os 3 bancos (Escola, Loja, Biblioteca) como scripts SQL.
Dados fictícios, gerados de forma determinística (semente fixa)."""
import random
import unicodedata
from datetime import date, timedelta

FEM = ["Ana", "Beatriz", "Camila", "Daniela", "Eduarda", "Fernanda", "Gabriela", "Helena", "Isabela", "Júlia",
       "Larissa", "Luana", "Mariana", "Natália", "Olívia", "Patrícia", "Rafaela", "Sofia", "Tatiane", "Valentina",
       "Yasmin", "Alice", "Bianca", "Carolina", "Débora", "Elisa", "Giovana", "Lívia", "Manuela", "Letícia",
       "Lorena", "Priscila", "Renata", "Sabrina", "Vitória", "Clara", "Joana", "Luísa", "Marina", "Paula"]
MASC = ["André", "Bruno", "Carlos", "Diego", "Eduardo", "Felipe", "Gabriel", "Henrique", "Igor", "João",
        "Lucas", "Marcelo", "Matheus", "Nicolas", "Otávio", "Pedro", "Rafael", "Samuel", "Thiago", "Vinícius",
        "Arthur", "Bernardo", "Caio", "Davi", "Enzo", "Fábio", "Gustavo", "Heitor", "Leonardo", "Miguel",
        "Murilo", "Renan", "Rodrigo", "Sérgio", "Vitor", "Wesley", "Luiz", "Paulo", "Ricardo", "Tiago"]
SOBRE = ["Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves", "Pereira", "Lima", "Gomes",
         "Costa", "Ribeiro", "Martins", "Carvalho", "Almeida", "Lopes", "Soares", "Fernandes", "Vieira", "Barbosa",
         "Rocha", "Dias", "Nascimento", "Andrade", "Moreira", "Nunes", "Marques", "Machado", "Mendes", "Freitas",
         "Cardoso", "Ramos", "Gonçalves", "Santana", "Teixeira", "Araújo", "Pinto", "Correia", "Monteiro", "Moura"]


def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def q(v):
    """Valor Python -> literal SQL."""
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v:.2f}"
    if isinstance(v, date):
        return f"'{v.isoformat()}'"
    return "'" + str(v).replace("'", "''") + "'"


def inserts(tabela, colunas, linhas, por_bloco=25):
    out = []
    for i in range(0, len(linhas), por_bloco):
        bloco = linhas[i:i + por_bloco]
        vals = ",\n  ".join("(" + ", ".join(q(v) for v in l) + ")" for l in bloco)
        out.append(f"INSERT INTO {tabela} ({', '.join(colunas)}) VALUES\n  {vals};")
    return "\n".join(out)


def data_aleatoria(r, ini, fim):
    return ini + timedelta(days=r.randint(0, (fim - ini).days))


class Nomes:
    def __init__(self, r):
        self.r = r
        self.usados = set()

    def novo(self):
        while True:
            primeiro = self.r.choice(FEM if self.r.random() < 0.5 else MASC)
            n = f"{primeiro} {self.r.choice(SOBRE)}"
            if self.r.random() < 0.35:
                n += " " + self.r.choice(SOBRE)
            if n not in self.usados and len(set(n.split())) == len(n.split()):
                self.usados.add(n)
                return n


def email_de(nome, dominio, usados, r=None):
    partes = sem_acento(nome).lower().split()
    base = f"{partes[0]}.{partes[-1]}"
    e = f"{base}@{dominio}"
    k = 2
    while e in usados:
        e = f"{base}{k}@{dominio}"
        k += 1
    usados.add(e)
    return e


def telefone(r, ddd="11"):
    return f"({ddd}) 9{r.randint(1000, 9999)}-{r.randint(1000, 9999)}"


# ---------------------------------------------------------------- ESCOLA
def banco_escola():
    r = random.Random(2026)
    nomes = Nomes(r)
    ddl = """-- Banco ESCOLA (dados fictícios)
CREATE TABLE professores (
  id            INTEGER PRIMARY KEY,
  nome          VARCHAR(100) NOT NULL,
  email         VARCHAR(120) NOT NULL UNIQUE,
  salario       DECIMAL(10,2) NOT NULL CHECK (salario > 0),
  data_admissao DATE NOT NULL,
  telefone      VARCHAR(20)
);

CREATE TABLE disciplinas (
  id            INTEGER PRIMARY KEY,
  nome          VARCHAR(60) NOT NULL UNIQUE,
  area          VARCHAR(20) NOT NULL CHECK (area IN ('Exatas','Humanas','Linguagens','Natureza','Outras')),
  carga_horaria INTEGER NOT NULL CHECK (carga_horaria BETWEEN 20 AND 200),
  professor_id  INTEGER,
  CONSTRAINT fk_disciplina_professor FOREIGN KEY (professor_id) REFERENCES professores(id)
);

CREATE TABLE turmas (
  id           INTEGER PRIMARY KEY,
  codigo       VARCHAR(10) NOT NULL UNIQUE,
  ano          INTEGER NOT NULL CHECK (ano BETWEEN 2020 AND 2030),
  serie        INTEGER NOT NULL CHECK (serie BETWEEN 1 AND 3),
  turno        VARCHAR(10) NOT NULL CHECK (turno IN ('manhã','tarde','noite')),
  regente_id   INTEGER,
  CONSTRAINT fk_turma_regente FOREIGN KEY (regente_id) REFERENCES professores(id)
);

CREATE TABLE alunos (
  id              INTEGER PRIMARY KEY,
  matricula       CHAR(8) NOT NULL UNIQUE,
  nome            VARCHAR(100) NOT NULL,
  data_nascimento DATE NOT NULL,
  email           VARCHAR(120) UNIQUE,
  cidade          VARCHAR(60) NOT NULL,
  bolsista        INTEGER NOT NULL DEFAULT 0 CHECK (bolsista IN (0,1)),
  turma_id        INTEGER,
  CONSTRAINT fk_aluno_turma FOREIGN KEY (turma_id) REFERENCES turmas(id)
);

CREATE TABLE notas (
  id              INTEGER PRIMARY KEY,
  aluno_id        INTEGER NOT NULL,
  disciplina_id   INTEGER NOT NULL,
  bimestre        INTEGER NOT NULL CHECK (bimestre BETWEEN 1 AND 4),
  nota            DECIMAL(4,2) CHECK (nota BETWEEN 0 AND 10),
  data_lancamento DATE,
  CONSTRAINT uq_nota UNIQUE (aluno_id, disciplina_id, bimestre),
  CONSTRAINT fk_nota_aluno FOREIGN KEY (aluno_id) REFERENCES alunos(id),
  CONSTRAINT fk_nota_disciplina FOREIGN KEY (disciplina_id) REFERENCES disciplinas(id)
);
"""
    # professores
    profs, emails = [], set()
    salarios = set()
    for i in range(1, 31):
        n = nomes.novo()
        while True:
            s = round(r.uniform(3200, 9800), 2)
            if s not in salarios:
                salarios.add(s)
                break
        tel = None if i in (4, 11, 19, 23, 28) else telefone(r)
        profs.append((i, n, email_de(n, "escola.edu.br", emails), s,
                      data_aleatoria(r, date(2008, 2, 1), date(2026, 8, 1)), tel))

    disc_def = [("Matemática", "Exatas", 160), ("Língua Portuguesa", "Linguagens", 160), ("História", "Humanas", 80),
                ("Geografia", "Humanas", 80), ("Física", "Natureza", 120), ("Química", "Natureza", 120),
                ("Biologia", "Natureza", 120), ("Inglês", "Linguagens", 80), ("Espanhol", "Linguagens", 40),
                ("Artes", "Linguagens", 40), ("Educação Física", "Outras", 80), ("Filosofia", "Humanas", 40),
                ("Sociologia", "Humanas", 40), ("Redação", "Linguagens", 80), ("Literatura", "Linguagens", 80),
                ("Informática", "Exatas", 40), ("Música", "Linguagens", 40), ("Teatro", "Linguagens", 40),
                ("Robótica", "Exatas", 60), ("Empreendedorismo", "Outras", 40), ("Programação", "Exatas", 60),
                ("Estatística", "Exatas", 40), ("Geometria", "Exatas", 80), ("Álgebra", "Exatas", 80),
                ("Ética e Cidadania", "Humanas", 40), ("Educação Financeira", "Outras", 40),
                ("Projeto de Vida", "Outras", 40), ("Ciências Ambientais", "Natureza", 40),
                ("Astronomia", "Natureza", 40), ("Libras", "Linguagens", 40)]
    sem_prof = {18, 26, 29}  # Teatro, Projeto de Vida, Astronomia
    disc = []
    pool = list(range(1, 27))  # professores 27..30 ficam sem disciplina
    r.shuffle(pool)
    for i, (n, a, c) in enumerate(disc_def, start=1):
        pid = None if i in sem_prof else (pool.pop() if pool else r.randint(1, 26))
        disc.append((i, n, a, c, pid))

    # turmas: 8 em 2024, 10 em 2025, 12 em 2026
    turmas = []
    tid = 1
    conf = {2024: ["1A", "1B", "2A", "2B", "3A", "3B", "1C", "2C"],
            2025: ["1A", "1B", "1C", "2A", "2B", "2C", "3A", "3B", "3C", "1D"],
            2026: ["1A", "1B", "1C", "1D", "2A", "2B", "2C", "2D", "3A", "3B", "3C", "3D"]}
    turno_de = {"A": "manhã", "B": "manhã", "C": "tarde", "D": "noite"}
    for ano, cods in conf.items():
        for c in cods:
            reg = None if (ano, c) in ((2024, "2C"), (2026, "3D")) else r.randint(1, 30)
            turmas.append((tid, f"{ano}-{c}", ano, int(c[0]), turno_de[c[1]], reg))
            tid += 1
    # turmas sem alunos: 2026-3D e 2025-1D
    vazias = {t[0] for t in turmas if t[1] in ("2026-3D", "2025-1D")}
    pesos = []
    for t in turmas:
        if t[0] in vazias:
            pesos.append(0)
        else:
            pesos.append({2024: 1.0, 2025: 2.0, 2026: 4.0}[t[2]] * (0.4 + r.random()))
    cidades = (["São Paulo"] * 9 + ["Campinas"] * 4 + ["Santos"] * 3 + ["Guarulhos"] * 3 + ["Osasco"] * 2 +
               ["Sorocaba"] * 2 + ["Jundiaí"] * 2 + ["Santo André"] * 2)
    alunos, emails_al = [], set()
    seq = {}
    sem_turma = {17, 44, 71, 98, 125, 149}
    sem_email = {5, 22, 38, 51, 67, 80, 93, 109, 118, 133, 141, 147}
    for i in range(1, 151):
        n = nomes.novo()
        if i in sem_turma:
            t = None
            ano_ing, serie, ano_t = 2026, 1, 2026
        else:
            t = r.choices(turmas, weights=pesos)[0]
            ano_t, serie = t[2], t[3]
            ano_ing = ano_t - serie + 1
        nasc_ano = ano_t - 14 - serie
        nasc = data_aleatoria(r, date(nasc_ano, 1, 1), date(nasc_ano, 12, 31))
        seq[ano_ing] = seq.get(ano_ing, 0) + 1
        matricula = f"A{ano_ing}{seq[ano_ing]:03d}"
        em = None if i in sem_email else email_de(n, "aluno.escola.edu.br", emails_al)
        alunos.append((i, matricula, n, nasc, em, r.choice(cidades), 1 if r.random() < 0.22 else 0,
                       t[0] if t else None))

    # notas
    nucleo = [1, 2, 3, 4, 5, 6, 7, 8]
    turma_por_id = {t[0]: t for t in turmas}
    candidatos = [a for a in alunos if a[7] is not None]
    r.shuffle(candidatos)
    com_nota = candidatos[:58]
    combos = []
    for a in com_nota:
        ano = turma_por_id[a[7]][2]
        ds = r.sample(nucleo, 3)
        for d in ds:
            for b in (1, 2):
                combos.append((a, d, b, ano))
    r.shuffle(combos)
    combos = combos[:200]
    combos.sort(key=lambda x: (x[3], x[2], x[0][0], x[1]))
    notas = []
    mes_b = {1: 4, 2: 6, 3: 9, 4: 11}
    nulas = set(r.sample(range(200), 9))
    for k, (a, d, b, ano) in enumerate(combos, start=1):
        if (k - 1) in nulas:
            nota, dt = None, None
        else:
            nota = round(min(10, max(0, r.gauss(6.6, 1.9))), 1)
            dt = date(ano, mes_b[b], r.randint(10, 28))
        notas.append((k, a[0], d, b, nota, dt))

    sql = ddl + "\n" + "\n\n".join([
        inserts("professores", ["id", "nome", "email", "salario", "data_admissao", "telefone"], profs),
        inserts("disciplinas", ["id", "nome", "area", "carga_horaria", "professor_id"], disc),
        inserts("turmas", ["id", "codigo", "ano", "serie", "turno", "regente_id"], turmas),
        inserts("alunos", ["id", "matricula", "nome", "data_nascimento", "email", "cidade", "bolsista", "turma_id"],
                alunos),
        inserts("notas", ["id", "aluno_id", "disciplina_id", "bimestre", "nota", "data_lancamento"], notas),
    ]) + "\n"
    return sql


# ---------------------------------------------------------------- LOJA
CATALOGO = {
    "Celulares": [("Smartphone Galaxy A55 128GB", 1899.00), ("Smartphone Moto G85 256GB", 1499.00),
                  ("iPhone 15 128GB", 4999.00), ("Smartphone Redmi Note 13", 1299.00)],
    "Fones de Ouvido": [("Fone Bluetooth JBL Tune 520", 279.90), ("Fone sem fio Galaxy Buds FE", 399.00),
                        ("Headset Gamer HyperX Cloud", 349.90), ("Fone com fio Philips", 39.90)],
    "TVs": [("Smart TV 50\" 4K LG", 2399.00), ("Smart TV 43\" Samsung", 1899.00),
            ("Smart TV 65\" TCL QLED", 3999.00), ("Smart TV 32\" Philco", 1099.00)],
    "Caixas de Som": [("Caixa JBL Flip 6", 699.00), ("Caixa JBL Go 3", 229.90),
                      ("Soundbar Samsung 2.1", 899.00), ("Caixa Echo Dot 5ª geração", 379.00)],
    "Notebooks": [("Notebook Lenovo IdeaPad 3 i5", 3299.00), ("Notebook Dell Inspiron 15", 3799.00),
                  ("MacBook Air M2", 8499.00), ("Chromebook Samsung", 1599.00)],
    "Periféricos": [("Mouse sem fio Logitech M170", 59.90), ("Teclado mecânico Redragon", 229.90),
                    ("Webcam Full HD Logitech", 299.90), ("Mousepad gamer grande", 49.90)],
    "Monitores": [("Monitor 24\" LG Full HD", 799.00), ("Monitor 27\" Samsung curvo", 1299.00),
                  ("Monitor 22\" AOC", 599.00), ("Monitor 34\" ultrawide LG", 2499.00)],
    "Armazenamento": [("SSD Kingston 480GB", 229.90), ("HD externo Seagate 1TB", 349.90),
                      ("Pen drive SanDisk 64GB", 39.90), ("Cartão microSD 128GB", 79.90)],
    "Eletroportáteis": [("Air fryer Mondial 4L", 399.90), ("Liquidificador Oster", 189.90),
                        ("Cafeteira Nespresso Essenza", 599.00), ("Batedeira Arno", 249.90)],
    "Utensílios": [("Jogo de panelas Tramontina 5 peças", 459.90), ("Faqueiro inox 24 peças", 129.90),
                   ("Garrafa térmica 1L", 89.90), ("Tábua de corte de bambu", 49.90)],
    "Cama e Banho": [("Jogo de lençol casal 400 fios", 219.90), ("Toalha de banho felpuda", 59.90),
                     ("Travesseiro de plumas", 129.90), ("Edredom queen", 289.90)],
    "Decoração": [("Luminária de mesa", 119.90), ("Quadro decorativo 60x40", 89.90),
                  ("Vaso de cerâmica", 69.90), ("Espelho redondo 50cm", 159.90)],
    "Fitness": [("Halteres 2kg (par)", 79.90), ("Tapete de yoga", 99.90),
                ("Corda de pular", 29.90), ("Esteira elétrica dobrável", 2199.00)],
    "Ciclismo": [("Capacete ciclismo", 149.90), ("Bicicleta aro 29", 1899.00),
                 ("Luz LED para bike", 59.90), ("Bomba de ar portátil", 69.90)],
    "Camping": [("Barraca 4 pessoas", 399.90), ("Saco de dormir", 179.90),
                ("Lanterna de cabeça", 49.90), ("Cadeira dobrável", 119.90)],
    "Futebol": [("Bola de futebol campo", 129.90), ("Chuteira society", 249.90),
                ("Camisa de time oficial", 349.90), ("Caneleira", 39.90)],
    "Livros": [("Livro: Torto Arado", 59.90), ("Livro: O Pequeno Príncipe", 29.90),
               ("Livro: Sapiens", 69.90), ("Livro: Hábitos Atômicos", 54.90)],
    "Cadernos": [("Caderno universitário 10 matérias", 32.90), ("Caderno de desenho A4", 24.90),
                 ("Planner 2026", 59.90), ("Bloco de notas adesivas", 12.90)],
    "Material de Escritório": [("Caneta esferográfica azul (cx 50)", 39.90), ("Grampeador", 29.90),
                               ("Calculadora científica Casio", 99.90), ("Organizador de mesa", 44.90)],
    "Mochilas": [("Mochila notebook 15\"", 179.90), ("Mochila escolar", 129.90),
                 ("Mochila de trilha 40L", 299.90), ("Pochete", 49.90)],
    "Calçados": [("Tênis de corrida Asics", 499.90), ("Sandália Havaianas", 49.90),
                 ("Tênis casual Nike", 399.90), ("Bota de couro", 349.90)],
    "Camisetas": [("Camiseta básica algodão", 49.90), ("Camiseta dry fit", 69.90),
                  ("Camisa polo", 99.90), ("Regata esportiva", 39.90)],
    "Acessórios": [("Relógio digital Casio", 199.90), ("Óculos de sol", 159.90),
                   ("Boné aba curva", 59.90), ("Carteira de couro", 89.90)],
    "Bolsas": [("Bolsa transversal", 149.90), ("Mala de viagem média", 459.90),
               ("Necessaire", 39.90), ("Bolsa tote de lona", 79.90)],
}
PAIS = {"Eletrônicos": ["Celulares", "Fones de Ouvido", "TVs", "Caixas de Som"],
        "Informática": ["Notebooks", "Periféricos", "Monitores", "Armazenamento"],
        "Casa e Cozinha": ["Eletroportáteis", "Utensílios", "Cama e Banho", "Decoração"],
        "Esporte e Lazer": ["Fitness", "Ciclismo", "Camping", "Futebol"],
        "Livros e Papelaria": ["Livros", "Cadernos", "Material de Escritório", "Mochilas"],
        "Moda": ["Calçados", "Camisetas", "Acessórios", "Bolsas"]}


def banco_loja():
    r = random.Random(1234)
    nomes = Nomes(r)
    ddl = """-- Banco LOJA (dados fictícios)
CREATE TABLE categorias (
  id               INTEGER PRIMARY KEY,
  nome             VARCHAR(60) NOT NULL UNIQUE,
  categoria_pai_id INTEGER,
  CONSTRAINT fk_categoria_pai FOREIGN KEY (categoria_pai_id) REFERENCES categorias(id)
);

CREATE TABLE clientes (
  id            INTEGER PRIMARY KEY,
  nome          VARCHAR(100) NOT NULL,
  email         VARCHAR(120) NOT NULL UNIQUE,
  cpf           CHAR(14) NOT NULL UNIQUE,
  telefone      VARCHAR(20),
  cidade        VARCHAR(60) NOT NULL,
  uf            CHAR(2) NOT NULL CHECK (length(uf) = 2),
  data_cadastro DATE NOT NULL
);

CREATE TABLE produtos (
  id           INTEGER PRIMARY KEY,
  nome         VARCHAR(100) NOT NULL,
  sku          VARCHAR(20) NOT NULL UNIQUE,
  preco        DECIMAL(10,2) NOT NULL CHECK (preco > 0),
  estoque      INTEGER NOT NULL DEFAULT 0 CHECK (estoque >= 0),
  ativo        INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0,1)),
  categoria_id INTEGER,
  CONSTRAINT fk_produto_categoria FOREIGN KEY (categoria_id) REFERENCES categorias(id)
);

CREATE TABLE pedidos (
  id          INTEGER PRIMARY KEY,
  cliente_id  INTEGER NOT NULL,
  data_pedido DATE NOT NULL,
  status      VARCHAR(12) NOT NULL CHECK (status IN ('pendente','pago','enviado','entregue','cancelado')),
  frete       DECIMAL(8,2) NOT NULL DEFAULT 0 CHECK (frete >= 0),
  cupom       VARCHAR(20),
  CONSTRAINT fk_pedido_cliente FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

CREATE TABLE itens_pedido (
  pedido_id      INTEGER NOT NULL,
  produto_id     INTEGER NOT NULL,
  quantidade     INTEGER NOT NULL CHECK (quantidade > 0),
  preco_unitario DECIMAL(10,2) NOT NULL CHECK (preco_unitario >= 0),
  PRIMARY KEY (pedido_id, produto_id),
  CONSTRAINT fk_item_pedido FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
  CONSTRAINT fk_item_produto FOREIGN KEY (produto_id) REFERENCES produtos(id)
);
"""
    cats, cid = [], {}
    i = 1
    for p in PAIS:
        cats.append((i, p, None)); cid[p] = i; i += 1
    for p, subs in PAIS.items():
        for s in subs:
            cats.append((i, s, cid[p])); cid[s] = i; i += 1

    prods = []
    pid = 1
    for sub, itens in CATALOGO.items():
        for nome, preco in itens:
            pref = sem_acento(sub)[:3].upper()
            estoque = 0 if r.random() < 0.08 else r.randint(1, 120)
            ativo = 0 if r.random() < 0.06 else 1
            prods.append((pid, nome, f"{pref}-{pid:04d}", preco, estoque, ativo, cid[sub]))
            pid += 1
    for nome, preco in [("Cartão-presente R$ 50", 50.00), ("Cartão-presente R$ 100", 100.00),
                        ("Embalagem para presente", 9.90), ("Kit surpresa", 79.90)]:
        prods.append((pid, nome, f"DIV-{pid:04d}", preco, r.randint(10, 200), 1, None))
        pid += 1

    cidades = ([("São Paulo", "SP")] * 8 + [("Campinas", "SP")] * 2 + [("Rio de Janeiro", "RJ")] * 4 +
               [("Niterói", "RJ")] + [("Belo Horizonte", "MG")] * 3 + [("Uberlândia", "MG")] +
               [("Curitiba", "PR")] * 2 + [("Porto Alegre", "RS")] * 2 + [("Salvador", "BA")] * 2 +
               [("Recife", "PE")] * 2 + [("Fortaleza", "CE")] + [("Brasília", "DF")] * 2 + [("Goiânia", "GO")] +
               [("Florianópolis", "SC")] + [("Manaus", "AM")])
    ddd = {"SP": "11", "RJ": "21", "MG": "31", "PR": "41", "RS": "51", "BA": "71", "PE": "81", "CE": "85",
           "DF": "61", "GO": "62", "SC": "48", "AM": "92"}
    dominios = ["gmail.com", "gmail.com", "hotmail.com", "outlook.com", "yahoo.com.br", "uol.com.br"]
    clientes, emails, cpfs = [], set(), set()
    for i in range(1, 81):
        n = nomes.novo()
        c, uf = r.choice(cidades)
        while True:
            d = [r.randint(0, 9) for _ in range(11)]
            cpf = f"{d[0]}{d[1]}{d[2]}.{d[3]}{d[4]}{d[5]}.{d[6]}{d[7]}{d[8]}-{d[9]}{d[10]}"
            if cpf not in cpfs:
                cpfs.add(cpf); break
        tel = None if r.random() < 0.15 else telefone(r, ddd[uf])
        clientes.append((i, n, email_de(n, r.choice(dominios), emails), cpf, tel, c, uf,
                         data_aleatoria(r, date(2022, 1, 10), date(2026, 10, 31))))

    # pedidos: 66 clientes compram; alguns compram muito
    compradores = r.sample(clientes, 66)
    pesos = [6 if k < 6 else (3 if k < 18 else 1) for k in range(66)]
    fim = date(2026, 11, 30)
    pedidos = []
    usados = set()
    while len(pedidos) < 150:
        cl = r.choices(compradores, weights=pesos)[0]
        ini = max(cl[7], date(2024, 1, 2))
        if ini >= fim:
            continue
        d = data_aleatoria(r, ini, fim)
        if (cl[0], d) in usados:
            continue
        usados.add((cl[0], d))
        pedidos.append([cl[0], d])
    pedidos.sort(key=lambda p: p[1])
    ped = []
    for k, (cli, d) in enumerate(pedidos, start=1):
        dias = (fim - d).days
        if r.random() < 0.09:
            st = "cancelado"
        elif dias < 6:
            st = r.choice(["pendente", "pago"])
        elif dias < 15:
            st = r.choice(["pago", "enviado", "enviado"])
        else:
            st = "entregue"
        frete = 0.0 if r.random() < 0.3 else r.choice([9.90, 14.90, 19.90, 24.90, 29.90, 39.90])
        cupom = None if r.random() < 0.82 else r.choice(["BEMVINDO10", "BLACK25", "FRETEGRATIS", "VOLTA10"])
        ped.append((k, cli, d, st, frete, cupom))
    # pedidos sem itens: 6 cancelados e 4 pendentes/pagos
    canc = [p[0] for p in ped if p[3] == "cancelado"]
    sem_itens = set(canc[:6])
    abertos = [p[0] for p in ped if p[3] in ("pendente", "pago")]
    sem_itens |= set(abertos[:2])
    com_itens = [p[0] for p in ped if p[0] not in sem_itens]
    vendaveis = [p for p in prods if p[0] not in {3, 15, 19, 27, 35, 48, 52, 66, 71, 83, 90, 99}]
    pesos_p = [5 if p[3] < 100 else (3 if p[3] < 500 else 1) for p in vendaveis]
    itens = []
    pares = set()
    def novo_item(pid_):
        while True:
            pr = r.choices(vendaveis, weights=pesos_p)[0]
            if (pid_, pr[0]) not in pares:
                break
        pares.add((pid_, pr[0]))
        qtd = r.choice([1, 1, 1, 1, 2, 2, 3]) if pr[3] < 300 else 1
        preco = pr[3] if r.random() < 0.8 else round(pr[3] * r.choice([0.9, 0.95, 0.85]), 2)
        itens.append((pid_, pr[0], qtd, preco))
    for p in com_itens:
        novo_item(p)
    while len(itens) < 200:
        novo_item(r.choice(com_itens))
    itens.sort()

    sql = ddl + "\n" + "\n\n".join([
        inserts("categorias", ["id", "nome", "categoria_pai_id"], cats),
        inserts("clientes", ["id", "nome", "email", "cpf", "telefone", "cidade", "uf", "data_cadastro"], clientes),
        inserts("produtos", ["id", "nome", "sku", "preco", "estoque", "ativo", "categoria_id"], prods),
        inserts("pedidos", ["id", "cliente_id", "data_pedido", "status", "frete", "cupom"], ped),
        inserts("itens_pedido", ["pedido_id", "produto_id", "quantidade", "preco_unitario"], itens, 40),
    ]) + "\n"
    return sql


# ---------------------------------------------------------------- BIBLIOTECA
AUTORES = [  # chave, nome, nacionalidade, ano
    ("machado", "Machado de Assis", "Brasileira", 1839), ("clarice", "Clarice Lispector", "Brasileira", 1920),
    ("amado", "Jorge Amado", "Brasileira", 1912), ("graciliano", "Graciliano Ramos", "Brasileira", 1892),
    ("drummond", "Carlos Drummond de Andrade", "Brasileira", 1902), ("cecilia", "Cecília Meireles", "Brasileira", 1901),
    ("alencar", "José de Alencar", "Brasileira", 1829), ("rachel", "Rachel de Queiroz", "Brasileira", 1910),
    ("rosa", "João Guimarães Rosa", "Brasileira", 1908), ("lygia", "Lygia Fagundes Telles", "Brasileira", 1918),
    ("conceicao", "Conceição Evaristo", "Brasileira", 1946), ("itamar", "Itamar Vieira Junior", "Brasileira", 1979),
    ("aluisio", "Aluísio Azevedo", "Brasileira", 1857), ("lima", "Lima Barreto", "Brasileira", 1881),
    ("lobato", "Monteiro Lobato", "Brasileira", 1882), ("erico", "Erico Verissimo", "Brasileira", 1905),
    ("ariano", "Ariano Suassuna", "Brasileira", 1927), ("coelho", "Paulo Coelho", "Brasileira", 1947),
    ("carolina", "Carolina Maria de Jesus", "Brasileira", 1914), ("saramago", "José Saramago", "Portuguesa", 1922),
    ("eca", "Eça de Queirós", "Portuguesa", 1845), ("pessoa", "Fernando Pessoa", "Portuguesa", 1888),
    ("ggm", "Gabriel García Márquez", "Colombiana", 1927), ("orwell", "George Orwell", "Britânica", 1903),
    ("austen", "Jane Austen", "Britânica", 1775), ("christie", "Agatha Christie", "Britânica", 1890),
    ("tolkien", "J. R. R. Tolkien", "Britânica", 1892), ("chimamanda", "Chimamanda Ngozi Adichie", "Nigeriana", 1977),
    ("cortazar", "Julio Cortázar", "Argentina", 1914), ("borges", "Jorge Luis Borges", "Argentina", 1899),
    ("allende", "Isabel Allende", "Chilena", 1942), ("mia", "Mia Couto", "Moçambicana", 1955),
    ("vhm", "Valter Hugo Mãe", "Portuguesa", 1971), ("asimov", "Isaac Asimov", "Americana", 1920),
    ("bradbury", "Ray Bradbury", "Americana", 1920),
    # sem livros no acervo
    ("hilda", "Hilda Hilst", "Brasileira", 1930), ("bandeira", "Manuel Bandeira", "Brasileira", 1886),
    ("rafaela", "Rafaela Duarte", "Brasileira", None),
]
LIVROS = [  # titulo, autor, ano, genero
    ("Dom Casmurro", "machado", 1899, "Romance"), ("Memórias Póstumas de Brás Cubas", "machado", 1881, "Romance"),
    ("Quincas Borba", "machado", 1891, "Romance"), ("O Alienista", "machado", 1882, "Conto"),
    ("Helena", "machado", 1876, "Romance"),
    ("A Hora da Estrela", "clarice", 1977, "Romance"), ("A Paixão Segundo G.H.", "clarice", 1964, "Romance"),
    ("Laços de Família", "clarice", 1960, "Conto"), ("Perto do Coração Selvagem", "clarice", 1943, "Romance"),
    ("Capitães da Areia", "amado", 1937, "Romance"), ("Gabriela, Cravo e Canela", "amado", 1958, "Romance"),
    ("Dona Flor e Seus Dois Maridos", "amado", 1966, "Romance"), ("Tieta do Agreste", "amado", 1977, "Romance"),
    ("Vidas Secas", "graciliano", 1938, "Romance"), ("São Bernardo", "graciliano", 1934, "Romance"),
    ("Angústia", "graciliano", 1936, "Romance"),
    ("Sentimento do Mundo", "drummond", 1940, "Poesia"), ("A Rosa do Povo", "drummond", 1945, "Poesia"),
    ("Romanceiro da Inconfidência", "cecilia", 1953, "Poesia"), ("Ou Isto ou Aquilo", "cecilia", 1964, "Infantojuvenil"),
    ("Iracema", "alencar", 1865, "Romance"), ("O Guarani", "alencar", 1857, "Romance"), ("Senhora", "alencar", 1875, "Romance"),
    ("O Quinze", "rachel", 1930, "Romance"),
    ("Grande Sertão: Veredas", "rosa", 1956, "Romance"), ("Sagarana", "rosa", 1946, "Conto"),
    ("As Meninas", "lygia", 1973, "Romance"), ("Ciranda de Pedra", "lygia", 1954, "Romance"),
    ("Ponciá Vicêncio", "conceicao", 2003, "Romance"), ("Olhos d'Água", "conceicao", 2014, "Conto"),
    ("Torto Arado", "itamar", 2019, "Romance"),
    ("O Cortiço", "aluisio", 1890, "Romance"), ("O Mulato", "aluisio", 1881, "Romance"),
    ("Triste Fim de Policarpo Quaresma", "lima", 1915, "Romance"),
    ("Reinações de Narizinho", "lobato", 1931, "Infantojuvenil"), ("O Picapau Amarelo", "lobato", 1939, "Infantojuvenil"),
    ("O Continente", "erico", 1949, "Romance"), ("Incidente em Antares", "erico", 1971, "Romance"),
    ("Auto da Compadecida", "ariano", 1955, "Teatro"),
    ("O Alquimista", "coelho", 1988, "Romance"),
    ("Quarto de Despejo", "carolina", 1960, "Não ficção"),
    ("Ensaio sobre a Cegueira", "saramago", 1995, "Romance"),
    ("O Evangelho Segundo Jesus Cristo", "saramago", 1991, "Romance"),
    ("Memorial do Convento", "saramago", 1982, "Romance"),
    ("Os Maias", "eca", 1888, "Romance"), ("O Primo Basílio", "eca", 1878, "Romance"),
    ("Mensagem", "pessoa", 1934, "Poesia"), ("Livro do Desassossego", "pessoa", 1982, "Não ficção"),
    ("Cem Anos de Solidão", "ggm", 1967, "Romance"), ("O Amor nos Tempos do Cólera", "ggm", 1985, "Romance"),
    ("1984", "orwell", 1949, "Distopia"), ("A Revolução dos Bichos", "orwell", 1945, "Distopia"),
    ("Orgulho e Preconceito", "austen", 1813, "Romance"), ("Razão e Sensibilidade", "austen", 1811, "Romance"),
    ("Assassinato no Expresso do Oriente", "christie", 1934, "Policial"),
    ("E Não Sobrou Nenhum", "christie", 1939, "Policial"), ("Morte no Nilo", "christie", 1937, "Policial"),
    ("O Hobbit", "tolkien", 1937, "Fantasia"), ("A Sociedade do Anel", "tolkien", 1954, "Fantasia"),
    ("Americanah", "chimamanda", 2013, "Romance"), ("Hibisco Roxo", "chimamanda", 2003, "Romance"),
    ("O Jogo da Amarelinha", "cortazar", 1963, "Romance"),
    ("Ficções", "borges", 1944, "Conto"), ("O Aleph", "borges", 1949, "Conto"),
    ("A Casa dos Espíritos", "allende", 1982, "Romance"),
    ("Terra Sonâmbula", "mia", 1992, "Romance"),
    ("O Filho de Mil Homens", "vhm", 2011, "Romance"),
    ("Eu, Robô", "asimov", 1950, "Ficção científica"), ("Fundação", "asimov", 1951, "Ficção científica"),
    ("Fahrenheit 451", "bradbury", 1953, "Distopia"),
    ("Antologia de Contos Brasileiros", None, 2010, "Conto"),
    ("Dicionário Escolar da Língua Portuguesa", None, 2015, "Referência"),
    ("Atlas Geográfico Escolar", None, 2018, "Referência"),
]
EDITORAS = ["Companhia das Letras", "Record", "Rocco", "Antofágica", "Penguin-Companhia", "Martin Claret",
            "Globo Livros", "Todavia", "Ática", "Editora 34", "Aleph", "HarperCollins Brasil"]


def banco_biblioteca():
    r = random.Random(777)
    nomes = Nomes(r)
    ddl = """-- Banco BIBLIOTECA (dados fictícios; autores e títulos reais)
CREATE TABLE autores (
  id             INTEGER PRIMARY KEY,
  nome           VARCHAR(100) NOT NULL UNIQUE,
  nacionalidade  VARCHAR(30) NOT NULL,
  ano_nascimento INTEGER CHECK (ano_nascimento BETWEEN 1500 AND 2026)
);

CREATE TABLE livros (
  id              INTEGER PRIMARY KEY,
  titulo          VARCHAR(150) NOT NULL,
  isbn            CHAR(17) NOT NULL UNIQUE,
  autor_id        INTEGER,
  ano_publicacao  INTEGER NOT NULL CHECK (ano_publicacao BETWEEN 1500 AND 2026),
  genero          VARCHAR(30) NOT NULL,
  editora         VARCHAR(60),
  exemplares      INTEGER NOT NULL DEFAULT 1 CHECK (exemplares >= 0),
  preco_reposicao DECIMAL(8,2) NOT NULL CHECK (preco_reposicao > 0),
  CONSTRAINT fk_livro_autor FOREIGN KEY (autor_id) REFERENCES autores(id)
);

CREATE TABLE membros (
  id              INTEGER PRIMARY KEY,
  nome            VARCHAR(100) NOT NULL,
  email           VARCHAR(120) NOT NULL UNIQUE,
  telefone        VARCHAR(20),
  tipo            VARCHAR(12) NOT NULL CHECK (tipo IN ('estudante','professor','comunidade')),
  data_nascimento DATE,
  data_adesao     DATE NOT NULL,
  ativo           INTEGER NOT NULL DEFAULT 1 CHECK (ativo IN (0,1))
);

CREATE TABLE emprestimos (
  id              INTEGER PRIMARY KEY,
  livro_id        INTEGER NOT NULL,
  membro_id       INTEGER NOT NULL,
  data_emprestimo DATE NOT NULL,
  data_prevista   DATE NOT NULL,
  data_devolucao  DATE,
  multa           DECIMAL(6,2) CHECK (multa >= 0),
  CONSTRAINT ck_prazo CHECK (data_prevista > data_emprestimo),
  CONSTRAINT ck_devolucao CHECK (data_devolucao IS NULL OR data_devolucao >= data_emprestimo),
  CONSTRAINT fk_emp_livro FOREIGN KEY (livro_id) REFERENCES livros(id),
  CONSTRAINT fk_emp_membro FOREIGN KEY (membro_id) REFERENCES membros(id)
);
"""
    autores = []
    aid = {}
    for i, (k, n, nac, ano) in enumerate(AUTORES, start=1):
        autores.append((i, n, nac, ano)); aid[k] = i
    livros = []
    isbns = set()
    for i, (t, a, ano, g) in enumerate(LIVROS, start=1):
        while True:
            isbn = f"978-85-{r.randint(1000, 9999)}-{r.randint(100, 999)}-{r.randint(0, 9)}"
            if isbn not in isbns:
                isbns.add(isbn); break
        ed = None if i in (12, 47, 71) else r.choice(EDITORAS)
        ex = 0 if i in (22, 55) else r.randint(1, 5)
        livros.append((i, t, isbn, aid[a] if a else None, ano, g, ed, ex,
                       round(r.choice([29.9, 39.9, 44.9, 49.9, 54.9, 59.9, 69.9, 79.9, 89.9, 119.9]), 2)))

    membros, emails = [], set()
    for i in range(1, 61):
        n = nomes.novo()
        tipo = r.choices(["estudante", "professor", "comunidade"], weights=[60, 15, 25])[0]
        nasc = None if r.random() < 0.15 else (
            data_aleatoria(r, date(2000, 1, 1), date(2010, 12, 31)) if tipo == "estudante"
            else data_aleatoria(r, date(1955, 1, 1), date(1995, 12, 31)))
        ades = data_aleatoria(r, date(2021, 2, 1), date(2026, 10, 15))
        ativo = 0 if r.random() < 0.1 else 1
        tel = None if r.random() < 0.2 else telefone(r)
        dom = "uni.edu.br" if tipo != "comunidade" and r.random() < 0.6 else r.choice(["gmail.com", "outlook.com", "hotmail.com"])
        membros.append((i, n, email_de(n, dom, emails), tel, tipo, nasc, ades, ativo))

    leitores = r.sample(membros, 49)
    peso_m = [7 if k < 5 else (3 if k < 18 else 1) for k in range(49)]
    nunca = {10, 22, 26, 37, 44, 52, 58, 61, 64, 68, 73}  # livros nunca emprestados
    emprestaveis = [l for l in livros if l[0] not in nunca]
    peso_l = [8 if l[0] in (1, 14, 51, 31, 6, 57) else (3 if l[0] % 4 == 0 else 2) for l in emprestaveis]
    fim = date(2026, 11, 30)
    regs = []
    usados = set()
    while len(regs) < 200:
        m = r.choices(leitores, weights=peso_m)[0]
        ini = max(m[6], date(2023, 1, 2))
        if ini >= fim:
            continue
        d = data_aleatoria(r, ini, fim)
        if (m[0], d) in usados:
            continue
        usados.add((m[0], d))
        lv = r.choices(emprestaveis, weights=peso_l)[0]
        regs.append((lv[0], m[0], d, m[4]))
    regs.sort(key=lambda x: (x[2], x[1]))
    emps = []
    for k, (lid, mid, d, tipo) in enumerate(regs, start=1):
        prazo = 21 if tipo == "professor" else 14
        prev = d + timedelta(days=prazo)
        dias_ate_hoje = (fim - d).days
        if dias_ate_hoje < 25:
            aberto = r.random() < 0.65
        elif dias_ate_hoje < 120:
            aberto = r.random() < 0.12
        else:
            aberto = r.random() < 0.02
        dev, multa = None, None
        if not aberto:
            dur = r.choice([3, 5, 7, 9, 10, 12, 13, 14, 14, 15, 18, 20, 21, 25, 30])
            dev = d + timedelta(days=dur)
            if dev > fim:
                dev = fim
            atraso = (dev - prev).days
            if atraso > 0:
                multa = round(atraso * 1.5, 2)
        emps.append((k, lid, mid, d, prev, dev, multa))

    sql = ddl + "\n" + "\n\n".join([
        inserts("autores", ["id", "nome", "nacionalidade", "ano_nascimento"], autores),
        inserts("livros", ["id", "titulo", "isbn", "autor_id", "ano_publicacao", "genero", "editora", "exemplares",
                           "preco_reposicao"], livros),
        inserts("membros", ["id", "nome", "email", "telefone", "tipo", "data_nascimento", "data_adesao", "ativo"],
                membros),
        inserts("emprestimos", ["id", "livro_id", "membro_id", "data_emprestimo", "data_prevista", "data_devolucao",
                                "multa"], emps, 40),
    ]) + "\n"
    return sql
