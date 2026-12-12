import math
from array import array
from collections import deque
from itertools import combinations
from operator import getitem

DIRECOES = ((-1, 0), (1, 0), (0, -1), (0, 1))
INF = 65535


def ler_regioes(caminho):
    with open(caminho, encoding="utf-8") as f:
        texto = f.read().replace("\r\n", "\n").strip()
    blocos = texto.split("\n\n")
    return [
        [linha.strip() for linha in bloco.splitlines() if linha.strip()]
        for bloco in blocos
        if bloco.strip()
    ]


def extrair_camaras(grade):
    """Extrai cada câmara isolada e pré-computa transições diretas e reversas."""
    n, m = len(grade), len(grade[0])
    visitado = [[False] * m for _ in range(n)]
    camaras = []

    for r in range(n):
        for c in range(m):
            if grade[r][c] == "#" or visitado[r][c]:
                continue

            fila = deque([(r, c)])
            visitado[r][c] = True
            celulas = []
            robos = []
            abrigos = []

            while fila:
                cr, cc = fila.popleft()
                celulas.append((cr, cc))
                if grade[cr][cc] == "@":
                    robos.append((cr, cc))
                elif grade[cr][cc] == "S":
                    abrigos.append((cr, cc))

                for dr, dc in DIRECOES:
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < n
                        and 0 <= nc < m
                        and not visitado[nr][nc]
                        and grade[nr][nc] != "#"
                    ):
                        visitado[nr][nc] = True
                        fila.append((nr, nc))

            if not robos:
                continue
            if len(robos) != 1 or len(abrigos) != 1:
                raise ValueError("Esperado exatamente 1 robô e 1 abrigo por câmara.")

            pos_id = {pos: idx for idx, pos in enumerate(celulas)}
            num = len(celulas)
            nxt = [[0] * num for _ in range(4)]
            prev = [[[] for _ in range(num)] for _ in range(4)]

            for u, (cr, cc) in enumerate(celulas):
                for a, (dr, dc) in enumerate(DIRECOES):
                    v = pos_id.get((cr + dr, cc + dc), u)  # parede -> fica parado
                    nxt[a][u] = v
                    prev[a][v].append(u)

            camaras.append(
                {
                    "n": num,
                    "start": pos_id[robos[0]],
                    "goal": pos_id[abrigos[0]],
                    "nxt": nxt,
                    "prev": prev,
                }
            )

    return camaras


# --- BFS reversas para construir os Pattern Databases (1, 2, 3 e 4 robôs) ---

def bfs_1d(cam):
    dist = array("H", [INF]) * cam["n"]
    g = cam["goal"]
    dist[g] = 0
    q = deque([g])
    prev = cam["prev"]

    while q:
        v = q.popleft()
        nd = dist[v] + 1
        for a in range(4):
            for u in prev[a][v]:
                if dist[u] == INF:
                    dist[u] = nd
                    q.append(u)
    return dist


def bfs_2d(c0, c1):
    n0, n1 = c0["n"], c1["n"]
    dist = array("H", [INF]) * (n0 * n1)
    g_idx = c0["goal"] * n1 + c1["goal"]
    dist[g_idx] = 0
    q = deque([g_idx])
    p0, p1 = c0["prev"], c1["prev"]

    while q:
        idx = q.popleft()
        nd = dist[idx] + 1
        v0, v1 = divmod(idx, n1)
        for a in range(4):
            l0 = p0[a][v0]
            if not l0:
                continue
            l1 = p1[a][v1]
            if not l1:
                continue
            for u0 in l0:
                b0 = u0 * n1
                for u1 in l1:
                    nidx = b0 + u1
                    if dist[nidx] == INF:
                        dist[nidx] = nd
                        q.append(nidx)
    return dist


def bfs_3d(c0, c1, c2):
    n0, n1, n2 = c0["n"], c1["n"], c2["n"]
    s1 = n2
    s0 = n1 * s1
    dist = array("H", [INF]) * (n0 * s0)
    g_idx = c0["goal"] * s0 + c1["goal"] * s1 + c2["goal"]
    dist[g_idx] = 0
    q = deque([g_idx])
    p0, p1, p2 = c0["prev"], c1["prev"], c2["prev"]

    while q:
        idx = q.popleft()
        nd = dist[idx] + 1
        v0, rem = divmod(idx, s0)
        v1, v2 = divmod(rem, s1)
        for a in range(4):
            l0 = p0[a][v0]
            if not l0:
                continue
            l1 = p1[a][v1]
            if not l1:
                continue
            l2 = p2[a][v2]
            if not l2:
                continue
            for u0 in l0:
                b0 = u0 * s0
                for u1 in l1:
                    b1 = b0 + u1 * s1
                    for u2 in l2:
                        nidx = b1 + u2
                        if dist[nidx] == INF:
                            dist[nidx] = nd
                            q.append(nidx)
    return dist


def bfs_4d(c0, c1, c2, c3):
    n0, n1, n2, n3 = c0["n"], c1["n"], c2["n"], c3["n"]
    s2 = n3
    s1 = n2 * s2
    s0 = n1 * s1
    dist = array("H", [INF]) * (n0 * s0)
    g_idx = c0["goal"] * s0 + c1["goal"] * s1 + c2["goal"] * s2 + c3["goal"]
    dist[g_idx] = 0
    q = deque([g_idx])
    p0, p1, p2, p3 = c0["prev"], c1["prev"], c2["prev"], c3["prev"]

    while q:
        idx = q.popleft()
        nd = dist[idx] + 1
        v0, rem = divmod(idx, s0)
        v1, rem = divmod(rem, s1)
        v2, v3 = divmod(rem, s2)
        for a in range(4):
            l0 = p0[a][v0]
            if not l0:
                continue
            l1 = p1[a][v1]
            if not l1:
                continue
            l2 = p2[a][v2]
            if not l2:
                continue
            l3 = p3[a][v3]
            if not l3:
                continue
            for u0 in l0:
                b0 = u0 * s0
                for u1 in l1:
                    b1 = b0 + u1 * s1
                    for u2 in l2:
                        b2 = b1 + u2 * s2
                        for u3 in l3:
                            nidx = b2 + u3
                            if dist[nidx] == INF:
                                dist[nidx] = nd
                                q.append(nidx)
    return dist


# --- Resolvers da Parte 2 ---

def resolver_2_robos(c0, c1, d0, d1):
    """Caminho rápido em vetor plano para regiões com 2 robôs (ex.: labirintos 47x47)."""
    n0, n1 = c0["n"], c1["n"]
    s0, s1 = c0["start"], c1["start"]
    g0, g1 = c0["goal"], c1["goal"]
    nxt0, nxt1 = c0["nxt"], c1["nxt"]

    start_idx = s0 * n1 + s1
    goal_idx = g0 * n1 + g1
    if start_idx == goal_idx:
        return 0

    best_g = array("H", [INF]) * (n0 * n1)
    best_g[start_idx] = 0
    h0 = d0[s0] if d0[s0] >= d1[s1] else d1[s1]
    buckets = {h0: [(start_idx, 0)]}
    cur_f = h0

    while buckets:
        bucket = buckets.get(cur_f)
        if not bucket:
            buckets.pop(cur_f, None)
            cur_f += 1
            continue

        idx, g = bucket.pop()
        if g != best_g[idx]:
            continue
        if idx == goal_idx:
            return g

        u0, u1 = divmod(idx, n1)
        ng = g + 1
        for a in range(4):
            v0 = nxt0[a][u0]
            v1 = nxt1[a][u1]
            nidx = v0 * n1 + v1
            if ng < best_g[nidx]:
                best_g[nidx] = ng
                h = d0[v0] if d0[v0] >= d1[v1] else d1[v1]
                buckets.setdefault(ng + h, []).append((nidx, ng))

    raise ValueError("Nenhuma solução encontrada para 2 robôs.")


def construir_pdbs(camaras, dists_1d):
    """Monta automaticamente PDBs de 2, 3 e/ou 4 robôs conforme o tamanho das câmaras."""
    k = len(camaras)
    pdbs_4, pdbs_3, pdbs_2, pdbs_1 = [], [], [], []
    pares_dist = {}
    pares_inicio = {}
    pares_cobertos = set()
    robos_cobertos = set()

    # 1. Pré-calcula todos os pares viáveis
    for i, j in combinations(range(k), 2):
        if camaras[i]["n"] * camaras[j]["n"] <= 30_000:
            d = bfs_2d(camaras[i], camaras[j])
            pares_dist[(i, j)] = d
            pares_inicio[(i, j)] = d[camaras[i]["start"] * camaras[j]["n"] + camaras[j]["start"]]

    # 2. Se as câmaras são pequenas (ex.: 5x5 na Região 2), cria quádruplas de alto conflito
    tamanhos_ord = sorted(c["n"] for c in camaras)
    if k >= 4 and math.prod(tamanhos_ord[:4]) <= 150_000 and pares_inicio:
        def dist_par(a, b):
            return pares_inicio.get((a, b) if a < b else (b, a), 0)

        # Ordena robôs pelos mais difíceis no início
        ordem = sorted(
            range(k),
            key=lambda r: (
                max((dist_par(r, j) for j in range(k) if j != r), default=0),
                sum(dist_par(r, j) for j in range(k) if j != r),
            ),
            reverse=True,
        )

        grupos_4 = set()

        # Primeiro, partição disjunta cobrindo todos os robôs
        for base in range(0, k - 3, 4):
            g = tuple(sorted(ordem[base : base + 4]))
            if math.prod(camaras[r]["n"] for r in g) <= 150_000:
                grupos_4.add(g)
                for p in combinations(g, 2):
                    pares_cobertos.add(p)

        # Depois, adiciona quádruplas extras em torno dos pares mais difíceis ainda descobertos
        pares_ordenados = sorted(pares_inicio, key=pares_inicio.get, reverse=True)
        for i, j in pares_ordenados:
            if len(grupos_4) >= 12:
                break
            if (i, j) in pares_cobertos:
                continue
            g = [i, j]
            prod_atual = camaras[i]["n"] * camaras[j]["n"]
            while len(g) < 4:
                melhor_r = None
                melhor_score = -1
                for r in range(k):
                    if r in g or prod_atual * camaras[r]["n"] > 150_000:
                        continue
                    score = sum(dist_par(x, r) for x in g)
                    if score > melhor_score:
                        melhor_score = score
                        melhor_r = r
                if melhor_r is None:
                    break
                g.append(melhor_r)
                prod_atual *= camaras[melhor_r]["n"]

            if len(g) == 4:
                gt = tuple(sorted(g))
                if gt not in grupos_4:
                    grupos_4.add(gt)
                    for p in combinations(gt, 2):
                        pares_cobertos.add(p)

        for r0, r1, r2, r3 in grupos_4:
            dist = bfs_4d(camaras[r0], camaras[r1], camaras[r2], camaras[r3])
            s2 = camaras[r3]["n"]
            s1 = camaras[r2]["n"] * s2
            s0 = camaras[r1]["n"] * s1
            pdbs_4.append((r0, r1, r2, r3, s0, s1, s2, dist))
            robos_cobertos.update((r0, r1, r2, r3))

    # 3. Se não couberem quádruplas, mas couberem triplas (ex.: 7x7 nas Regiões 1 e 3)
    elif k >= 3 and math.prod(tamanhos_ord[:3]) <= 40_000:
        for r0, r1, r2 in combinations(range(k), 3):
            if camaras[r0]["n"] * camaras[r1]["n"] * camaras[r2]["n"] <= 40_000:
                dist = bfs_3d(camaras[r0], camaras[r1], camaras[r2])
                s1 = camaras[r2]["n"]
                s0 = camaras[r1]["n"] * s1
                pdbs_3.append((r0, r1, r2, s0, s1, dist))
                for p in ((r0, r1), (r0, r2), (r1, r2)):
                    pares_cobertos.add(p)
                robos_cobertos.update((r0, r1, r2))

    # 4. Mantém apenas os pares que não estão contidos em nenhuma tripla/quádrupla
    for (r0, r1), dist in pares_dist.items():
        if (r0, r1) not in pares_cobertos:
            pdbs_2.append((r0, r1, camaras[r1]["n"], dist))
            robos_cobertos.update((r0, r1))

    # 5. Fallback 1D para qualquer robô não coberto
    for r in range(k):
        if r not in robos_cobertos:
            pdbs_1.append((r, dists_1d[r]))

    return pdbs_4, pdbs_3, pdbs_2, pdbs_1


def resolver_broadcast(camaras, dists_1d):
    k = len(camaras)
    if k == 1:
        return dists_1d[0][camaras[0]["start"]]
    if k == 2:
        return resolver_2_robos(camaras[0], camaras[1], dists_1d[0], dists_1d[1])

    pdbs_4, pdbs_3, pdbs_2, pdbs_1 = construir_pdbs(camaras, dists_1d)

    def heuristica(s):
        h = 0
        for r0, r1, r2, r3, s0, s1, s2, dist in pdbs_4:
            d = dist[s[r0] * s0 + s[r1] * s1 + s[r2] * s2 + s[r3]]
            if d > h:
                if d == INF:
                    return INF
                h = d
        for r0, r1, r2, s0, s1, dist in pdbs_3:
            d = dist[s[r0] * s0 + s[r1] * s1 + s[r2]]
            if d > h:
                if d == INF:
                    return INF
                h = d
        for r0, r1, s0, dist in pdbs_2:
            d = dist[s[r0] * s0 + s[r1]]
            if d > h:
                if d == INF:
                    return INF
                h = d
        for r0, dist in pdbs_1:
            d = dist[s[r0]]
            if d > h:
                if d == INF:
                    return INF
                h = d
        return h

    start_state = tuple(c["start"] for c in camaras)
    goal_state = tuple(c["goal"] for c in camaras)
    if start_state == goal_state:
        return 0

    h_inicio = heuristica(start_state)
    if h_inicio == INF:
        raise ValueError("Nenhuma solução encontrada para a região.")

    # Pré-organiza transições por ação para aplicar map(getitem, ...) em C
    nxt_por_acao = [tuple(c["nxt"][a] for c in camaras) for a in range(4)]

    best_g = {start_state: 0}
    buckets = {h_inicio: [(start_state, 0)]}
    cur_f = h_inicio

    while buckets:
        bucket = buckets.get(cur_f)
        if not bucket:
            buckets.pop(cur_f, None)
            cur_f += 1
            continue

        estado, g = bucket.pop()
        if g != best_g[estado]:
            continue
        if estado == goal_state:
            return g

        ng = g + 1
        for nxt_a in nxt_por_acao:
            ns = tuple(map(getitem, nxt_a, estado))
            if ng < best_g.get(ns, INF):
                h = heuristica(ns)
                if h < INF:
                    best_g[ns] = ng
                    buckets.setdefault(ng + h, []).append((ns, ng))

    raise ValueError("Nenhuma solução encontrada para a região.")


if __name__ == "__main__":
    regioes = ler_regioes("input10")
    custos_p1 = []
    custos_p2 = []

    for i, regiao in enumerate(regioes, 1):
        camaras = extrair_camaras(regiao)
        dists_1d = [bfs_1d(c) for c in camaras]

        p1 = sum(d[c["start"]] for c, d in zip(camaras, dists_1d))
        p2 = resolver_broadcast(camaras, dists_1d)
        custos_p1.append(p1)
        custos_p2.append(p2)
        print(f"Região {i} ({len(camaras)} robôs): Parte 1 = {p1} | Parte 2 = {p2}")

    print("Parte 1:", math.prod(custos_p1))
    print("Parte 2:", math.prod(custos_p2))