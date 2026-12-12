import sys
from collections import deque

sys.setrecursionlimit(10000)

direcoes = {"cima": (-1, 0), "baixo": (1, 0), "esq": (0, -1), "dir": (0, 1)}
opostos = {"cima": "baixo", "baixo": "cima", "esq": "dir", "dir": "esq"}
formas = {
    "|": {"cima", "baixo"}, "-": {"esq", "dir"},
    "F": {"baixo", "dir"},  "7": {"baixo", "esq"},
    "L": {"cima", "dir"},   "J": {"cima", "esq"},
}
chaves = {frozenset(v): k for k, v in formas.items()}
delta_para_dir = {v: k for k, v in direcoes.items()}
TEMPO = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def calcular_tempo(mapa):
    return sum(
        TEMPO[ch] * (1 + r + 1000 * c)
        for r, linha in enumerate(mapa)
        for c, ch in enumerate(linha)
        if ch in TEMPO
    )


# Parte 1
def deduzir_tile(mapa, r, c):
    n, m = len(mapa), len(mapa[0])
    obrigatorias, permitidas = set(), set()

    for d, (dr, dc) in direcoes.items():
        rr, cc = r + dr, c + dc
        if not (0 <= rr < n and 0 <= cc < m):
            continue
        viz = mapa[rr][cc]
        if viz == "#":
            continue
        if viz == ".":
            permitidas.add(d)
        elif opostos[d] in formas[viz]:
            obrigatorias.add(d)
            permitidas.add(d)

    if len(obrigatorias) == 2:
        return chaves[frozenset(obrigatorias)]
    if len(permitidas) == 2:
        return chaves[frozenset(permitidas)]
    return None


def resolver_parte1(mapa_orig):
    mapa = [list(linha) for linha in mapa_orig]
    n, m = len(mapa), len(mapa[0])
    fila = deque((r, c) for r in range(n) for c in range(m) if mapa[r][c] == ".")

    while fila:
        r, c = fila.popleft()
        if mapa[r][c] != ".":
            continue
        forma = deduzir_tile(mapa, r, c)
        if forma:
            mapa[r][c] = forma
            for dr, dc in direcoes.values():
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < m and mapa[rr][cc] == ".":
                    fila.append((rr, cc))
    return mapa


# Parte 2
def resolver_parte2(mapa):
    n, m = len(mapa), len(mapa[0])
    vid = [[-1] * m for _ in range(n)]
    coords = []

    for r in range(n):
        for c in range(m):
            if mapa[r][c] != "#":
                vid[r][c] = len(coords)
                coords.append((r, c))

    V = len(coords)
    eu, ev = [], []
    adj = [[] for _ in range(V)]          # adj[u] = lista de (vizinho, edge_id)
    edge_between = {}
    num_cuts = max(0, n - 1) + max(0, m - 1)
    edge_cut = []
    cut_edges = [[] for _ in range(num_cuts)]

    def add_edge(u, v, cut_id):
        e = len(eu)
        eu.append(u)
        ev.append(v)
        adj[u].append((v, e))
        adj[v].append((u, e))
        edge_between[(u, v)] = e
        edge_between[(v, u)] = e
        edge_cut.append(cut_id)
        cut_edges[cut_id].append(e)

    for r in range(n):
        for c in range(m):
            u = vid[r][c]
            if u == -1:
                continue
            if r + 1 < n and vid[r + 1][c] != -1:
                add_edge(u, vid[r + 1][c], r)               # corte horizontal
            if c + 1 < m and vid[r][c + 1] != -1:
                add_edge(u, vid[r][c + 1], (n - 1) + c)     # corte vertical

    E = len(eu)
    edge_state = [0] * E                  # 0 = ?, 1 = ON, -1 = OFF
    on_deg = [0] * V
    unk_deg = [len(adj[u]) for u in range(V)]
    other_end = list(range(V))
    comp_len = [1] * V
    cut_on = [0] * num_cuts
    cut_unk = [len(cut_edges[k]) for k in range(num_cuts)]

    edge_trail = []
    path_trail = []

    def rollback(e_mark, p_mark):
        while len(path_trail) > p_mark:
            a, old_ea, old_la, b, old_eb, old_lb = path_trail.pop()
            other_end[a], comp_len[a] = old_ea, old_la
            other_end[b], comp_len[b] = old_eb, old_lb
        while len(edge_trail) > e_mark:
            e = edge_trail.pop()
            val = edge_state[e]
            edge_state[e] = 0
            u, v = eu[e], ev[e]
            unk_deg[u] += 1
            unk_deg[v] += 1
            k = edge_cut[e]
            cut_unk[k] += 1
            if val == 1:
                on_deg[u] -= 1
                on_deg[v] -= 1
                cut_on[k] -= 1

    def checar_vizinho_comum(w, fila):
        if on_deg[w] != 0 or unk_deg[w] != 3:
            return
        unks = [(nb, e) for nb, e in adj[w] if edge_state[e] == 0]
        if len(unks) != 3:
            return
        (n0, e0), (n1, e1), (n2, e2) = unks
        if on_deg[n0] == 1 and on_deg[n1] == 1 and other_end[n0] == n1 and comp_len[n0] < V - 1:
            fila.append((e2, 1))
        elif on_deg[n0] == 1 and on_deg[n2] == 1 and other_end[n0] == n2 and comp_len[n0] < V - 1:
            fila.append((e1, 1))
        elif on_deg[n1] == 1 and on_deg[n2] == 1 and other_end[n1] == n2 and comp_len[n1] < V - 1:
            fila.append((e0, 1))

    def propagar(iniciais):
        fila = deque(iniciais)
        while fila:
            e, val = fila.popleft()
            st = edge_state[e]
            if st == val:
                continue
            if st == -val:
                return False

            u, v = eu[e], ev[e]
            if val == 1:
                if on_deg[u] == 2 or on_deg[v] == 2:
                    return False
                a, b = other_end[u], other_end[v]
                if a == v and comp_len[u] < V:
                    return False          # fecharia sub-loop prematuro

            edge_state[e] = val
            edge_trail.append(e)
            unk_deg[u] -= 1
            unk_deg[v] -= 1
            k = edge_cut[e]
            cut_unk[k] -= 1

            if val == 1:
                on_deg[u] += 1
                on_deg[v] += 1
                cut_on[k] += 1
                if a != v:
                    new_len = comp_len[u] + comp_len[v]
                    path_trail.append((a, other_end[a], comp_len[a], b, other_end[b], comp_len[b]))
                    other_end[a], comp_len[a] = b, new_len
                    other_end[b], comp_len[b] = a, new_len

                    if new_len < V:
                        e_ab = edge_between.get((a, b))
                        if e_ab is not None and edge_state[e_ab] == 0:
                            fila.append((e_ab, -1))
                        if new_len < V - 1:
                            ra, ca = coords[a]
                            rb, cb = coords[b]
                            if abs(ra - rb) + abs(ca - cb) == 2:
                                if ra == rb:
                                    cand = [(ra, (ca + cb) // 2)]
                                elif ca == cb:
                                    cand = [((ra + rb) // 2, ca)]
                                else:
                                    cand = [(ra, cb), (rb, ca)]
                                for rw, cw in cand:
                                    w = vid[rw][cw]
                                    if w != -1:
                                        checar_vizinho_comum(w, fila)

            # Regras de grau nos extremos u e v
            for x in (u, v):
                if on_deg[x] + unk_deg[x] < 2:
                    return False
                if on_deg[x] == 2 and unk_deg[x] > 0:
                    for _, e2 in adj[x]:
                        if edge_state[e2] == 0:
                            fila.append((e2, -1))
                elif on_deg[x] + unk_deg[x] == 2 and unk_deg[x] > 0:
                    for _, e2 in adj[x]:
                        if edge_state[e2] == 0:
                            fila.append((e2, 1))
                elif on_deg[x] == 0 and unk_deg[x] == 3:
                    checar_vizinho_comum(x, fila)

            # Regra de paridade no corte k
            cu, co = cut_unk[k], cut_on[k]
            if cu == 0:
                if co == 0 or co % 2 == 1:
                    return False
            elif cu == 1:
                if co % 2 == 1:
                    for e2 in cut_edges[k]:
                        if edge_state[e2] == 0:
                            fila.append((e2, 1))
                            break
                else:
                    if co == 0:
                        return False
                    for e2 in cut_edges[k]:
                        if edge_state[e2] == 0:
                            fila.append((e2, -1))
                            break
            elif cu == 2 and co == 0:
                for e2 in cut_edges[k]:
                    if edge_state[e2] == 0:
                        fila.append((e2, 1))

        return True

    def conectado():
        vis = bytearray(V)
        vis[0] = 1
        q = deque([0])
        cnt = 1
        while q:
            u = q.popleft()
            for v, e in adj[u]:
                if edge_state[e] != -1 and not vis[v]:
                    vis[v] = 1
                    cnt += 1
                    q.append(v)
        return cnt == V

    def escolher_aresta():
        melhor_e = -1
        melhor_score = -1
        for u in range(V):
            if unk_deg[u] == 0:
                continue
            if on_deg[u] == 1 and unk_deg[u] == 2:
                score = 100000 + comp_len[u]
            elif melhor_score < 100000:
                score = 100 - unk_deg[u]
            else:
                continue
            if score > melhor_score:
                for _, e in adj[u]:
                    if edge_state[e] == 0:
                        melhor_e = e
                        melhor_score = score
                        break
        return melhor_e

    def buscar():
        if len(edge_trail) == E:
            return True
        if not conectado():
            return False

        e = escolher_aresta()
        if e == -1:
            return False

        for val in (1, -1):
            e_mark = len(edge_trail)
            p_mark = len(path_trail)
            if propagar([(e, val)]) and buscar():
                return True
            rollback(e_mark, p_mark)

        return False

    # Inicializa com as peças já conhecidas e as restrições
    iniciais = []
    for u, (r, c) in enumerate(coords):
        ch = mapa[r][c]
        if ch in formas:
            for d, (dr, dc) in direcoes.items():
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < m and vid[rr][cc] != -1:
                    e = edge_between[(u, vid[rr][cc])]
                    iniciais.append((e, 1 if d in formas[ch] else -1))
        elif unk_deg[u] == 2:
            for _, e in adj[u]:
                iniciais.append((e, 1))

    for k in range(num_cuts):
        if len(cut_edges[k]) == 2:
            for e in cut_edges[k]:
                iniciais.append((e, 1))

    if not propagar(iniciais) or not buscar():
        raise ValueError("Nenhuma solução de circuito único encontrada.")

    # Reconstrói o mapa final com as formas de todas as peças
    resultado = [list(linha) for linha in mapa]
    for u, (r, c) in enumerate(coords):
        dirs = frozenset(
            delta_para_dir[(coords[v][0] - r, coords[v][1] - c)]
            for v, e in adj[u]
            if edge_state[e] == 1
        )
        resultado[r][c] = chaves[dirs]

    return resultado


if __name__ == "__main__":
    with open("input9") as f:
        mapa_inicial = [list(linha.strip()) for linha in f if linha.strip()]

    mapa_p1 = resolver_parte1(mapa_inicial)
    print("Parte 1:", calcular_tempo(mapa_p1))

    mapa_p2 = resolver_parte2(mapa_p1)
    print("Parte 2:", calcular_tempo(mapa_p2))