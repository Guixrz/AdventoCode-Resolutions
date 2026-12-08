from collections import defaultdict,deque

# Parte 1

vizinhos = defaultdict(set) # conjunto de luzes ligadas à luz

with open("input6") as f:
    for linha in f:
        linha = linha.strip()
        if not linha:
            continue
        esquerda, direita = linha.split("-")
        a = int(esquerda)
        for x in direita.split(","):
            b = int(x)
            # conexão vale nos dois sentidos
            vizinhos[a].add(b)
            vizinhos[b].add(a)

ativos = set(vizinhos)
while(len(ativos) > 1):
    # fica apenas quem tem 4 vizinhos entre as luzes ativas
    ativos = {luz for luz in ativos if len(vizinhos[luz] & ativos) == 4}

print(ativos.pop())

# Parte 2

def bfs_distancia(inicio):
    dist = {inicio:0}
    fila = deque([inicio])
    while fila:
        atual = fila.popleft()
        for v in vizinhos[atual]:
            if v not in dist:
                dist[v] = dist[atual] + 1
                fila.append(v)

    return dist

dist = bfs_distancia(2026)
ancoras = [
    (47, 30, dist[1]),
    (29, 59, dist[2]),
    (56, 35, dist[3]),
]

x1,y1,d1 = ancoras[0]
candidatos = set()

for dx in range(-d1,d1+1):
    dy = d1 - abs(dx)
    for x,y in ((x1+dx,y1+dy),(x1+dx,y1-dy)):
        if all(abs(x-ax) + abs(y-ay) == d for ax,ay,d in ancoras):
            candidatos.add((x,y))

print(candidatos)

# Parte 2

# 1. Monta a linha 0 (de um canto ao outro pela borda)
canto = next(luz for luz, v in vizinhos.items() if len(v) == 2)
linha = [canto, next(iter(vizinhos[canto]))]

while len(vizinhos[linha[-1]]) > 2:
    prox = next(v for v in vizinhos[linha[-1]] if v != linha[-2] and len(vizinhos[v]) <= 3)
    linha.append(prox)

# 2. Preenche o resto do grid descendo linha por linha
coords = {luz: (x, 0) for x, luz in enumerate(linha)}
y = 1
while True:
    prox_linha = [
        v for luz in linha
        for v in vizinhos[luz] if v not in coords
    ]
    if not prox_linha:
        break
    for x, luz in enumerate(prox_linha):
        coords[luz] = (x, y)
    linha = prox_linha
    y += 1

# 3. Testa as 8 orientações possíveis (rotações + espelhamentos)
def orientacoes(u, v):
    return [
        (u, v), (u, -v), (-u, v), (-u, -v),
        (v, u), (v, -u), (-v, u), (-v, -u),
    ]

for i in range(8):
    u1, v1 = orientacoes(*coords[1])[i]
    dx, dy = 47 - u1, 30 - v1

    u2, v2 = orientacoes(*coords[2])[i]
    u3, v3 = orientacoes(*coords[3])[i]

    if (u2 + dx, v2 + dy) == (29, 59) and (u3 + dx, v3 + dy) == (56, 35):
        u, v = orientacoes(*coords[2026])[i]
        print(f"Parte 2: {u + dx},{v + dy}")
        break