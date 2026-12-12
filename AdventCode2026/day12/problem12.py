import heapq
import re
from collections import deque

N, S, W, E = 0, 1, 2, 3
direcoes = ((-1, 0), (1, 0), (0, -1), (0, 1))
sala = re.compile(r'^Room "(.+)":$')


def ler_esquema(caminho):
    """Lê o arquivo e retorna dicts {nome: grade_recursiva} e {nome: grade_mundana}"""
    with open(caminho, encoding="utf-8") as f:
        linhas = [linha.strip()
                  for linha in f.read().replace("\r\n", "\n").splitlines()]

    recursivas = {}
    mundanas = {}
    i = 0
    total = len(linhas)

    while i < total:
        if not linhas[i]:
            i += 1
            continue
        m = sala.match(linhas[i])
        if not m:
            raise ValueError(
                f"Cabeçalho inesperado na linha {i + 1}: {linhas[i]}")
        nome = m.group(1)
        i += 1

        while i < total and not linhas[i]:
            i += 1
        grade_rec = []
        while i < total and linhas[i]:
            grade_rec.append(linhas[i])
            i += 1

        while i < total and not linhas[i]:
            i += 1
        grade_mun = []
        while i < total and linhas[i]:
            grade_mun.append(linhas[i])
            i += 1

        recursivas[nome] = grade_rec
        mundanas[nome] = grade_mun

    return recursivas, mundanas


def distancias_mundanas(grade):
    """Calcula a matriz 4x4 de distâncias (N, S, W, E) em uma sala de nível 0"""
    h, w = len(grade), len(grade[0])

    # Localiza a abertura única de cada uma das 4 paredes
    portas = [
        next((0, c) for c in range(w) if grade[0][c] == "."),          # N
        next((h - 1, c) for c in range(w) if grade[h - 1][c] == "."),  # S
        next((r, 0) for r in range(h) if grade[r][0] == "."),          # W
        next((r, w - 1) for r in range(h) if grade[r][w - 1] == "."),  # E
    ]

    matriz = [[None] * 4 for _ in range(4)]
    for i, origem in enumerate(portas):
        matriz[i][i] = 0
        dist = {origem: 0}
        fila = deque([origem])

        while fila:
            r, c = fila.popleft()
            d = dist[(r, c)]
            for dr, dc in direcoes:
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and grade[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = d + 1
                    fila.append((nr, nc))

        for j, destino in enumerate(portas):
            if destino in dist:
                matriz[i][j] = dist[destino]

    return matriz


def verificar_portas_nao_centrais(adj, g, mid, nome, nivel):
    """Garante que nenhuma porta fora do centro se conecta a outra porta da borda"""
    centrais = {
        (0 * g + mid) * 4 + N,
        ((g - 1) * g + mid) * 4 + S,
        (mid * g + 0) * 4 + W,
        (mid * g + (g - 1)) * 4 + E,
    }
    borda = set()
    for idx in range(g):
        borda.add((0 * g + idx) * 4 + N)
        borda.add(((g - 1) * g + idx) * 4 + S)
        borda.add((idx * g + 0) * 4 + W)
        borda.add((idx * g + (g - 1)) * 4 + E)

    visitado = [False] * len(adj)
    for inicio in borda:
        if visitado[inicio]:
            continue
        pilha = [inicio]
        visitado[inicio] = True
        borda_na_comp = []

        while pilha:
            u = pilha.pop()
            if u in borda:
                borda_na_comp.append(u)
            for v, _ in adj[u]:
                if not visitado[v]:
                    visitado[v] = True
                    pilha.append(v)

        if len(borda_na_comp) >= 2 and any(u not in centrais for u in borda_na_comp):
            raise RuntimeError(
                f"Sala '{nome}' no nível {nivel} possui porta não-central conectada a outra porta da borda"
            )


def expandir_sala(grade_rec, dist_anterior, nome, nivel):
    """Calcula a matriz 4x4 de uma sala no nível atual usando as matrizes do nível anterior"""
    g = len(grade_rec)
    mid = g // 2
    num_nos = 4 * g * g
    adj = [[] for _ in range(num_nos)]

    for r in range(g):
        for c in range(g):
            base = (r * g + c) * 4
            dmat = dist_anterior[grade_rec[r][c]]

            # Conexões internas da sub-sala (r, c)
            for s1 in range(4):
                linha_d = dmat[s1]
                for s2 in range(4):
                    if s1 != s2 and linha_d[s2] is not None:
                        adj[base + s1].append((base + s2, linha_d[s2]))

            # Travessias para as sub-salas vizinhas (custo 1)
            if r + 1 < g:
                u = base + S
                v = ((r + 1) * g + c) * 4 + N
                adj[u].append((v, 1))
                adj[v].append((u, 1))
            if c + 1 < g:
                u = base + E
                v = (r * g + (c + 1)) * 4 + W
                adj[u].append((v, 1))
                adj[v].append((u, 1))

    verificar_portas_nao_centrais(adj, g, mid, nome, nivel)

    portais_centrais = [
        (0 * g + mid) * 4 + N,
        ((g - 1) * g + mid) * 4 + S,
        (mid * g + 0) * 4 + W,
        (mid * g + (g - 1)) * 4 + E,
    ]

    nova_matriz = [[None] * 4 for _ in range(4)]
    for i in range(4):
        nova_matriz[i][i] = 0

    #  a partir de N, S e W
    for i in range(3):
        origem = portais_centrais[i]
        dist = [None] * num_nos
        dist[origem] = 0
        heap = [(0, origem)]

        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            for v, peso in adj[u]:
                nd = d + peso
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))

        for j in range(i + 1, 4):
            d_ij = dist[portais_centrais[j]]
            nova_matriz[i][j] = d_ij
            nova_matriz[j][i] = d_ij

    return nova_matriz


def resolver(caminho, num_expansoes=8, sala_raiz="T"):
    recursivas, mundanas = ler_esquema(caminho)

    # Nível 0 -> salas em modo mundano
    dist_atual = {nome: distancias_mundanas(
        grade) for nome, grade in mundanas.items()}

    # Níveis 1 ->  num_expansoes + 1 (nível 1 = 0 expansões, nível 9 = 8 expansões)
    for nivel in range(1, num_expansoes + 2):
        prox_dist = {}
        for nome, grade_rec in recursivas.items():
            prox_dist[nome] = expandir_sala(grade_rec, dist_atual, nome, nivel)
        dist_atual = prox_dist

    return dist_atual[sala_raiz][W][E]


if __name__ == "__main__":
    print("parte 1:", resolver("input12.txt", num_expansoes=8))
