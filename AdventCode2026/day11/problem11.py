import re
from collections import defaultdict

NEG_INF = float("-inf")
POS_INF = float("inf")

padrao = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def carregar_programa(caminho):
    instrucoes = []
    with open(caminho, encoding="utf-8") as f:
        for num_linha, linha in enumerate(f, 1):
            linha = linha.strip()
            if not linha:
                continue
            m = padrao.match(linha)
            if not m:
                raise ValueError(f"Linha {num_linha} fora do padrão: {linha}")

            soma_x, sub_x, cond_op, cond_y = m.groups()
            if soma_x is not None:
                op, x = "add", int(soma_x)
            else:
                op, x = "sub", int(sub_x)

            y = int(cond_y) if cond_y is not None else None
            instrucoes.append((op, x, cond_op, y))
    return instrucoes


def executar(instrucoes, acc_inicial):
    acc = acc_inicial
    for op, x, cond_op, y in instrucoes:
        if cond_op == "<" and not (acc < y):
            continue
        if cond_op == ">" and not (acc > y):
            continue

        if op == "add":
            acc = acc + x
        else:
            acc = x - acc
    return acc


# Parte 2 com multiplicidade por intervalos semiabertos [lo, hi)

def dividir(intervalos, corte):
    """Separa intervalos em x < corte e x >= corte"""
    esq, dir_ = [], []
    for lo, hi, val in intervalos:
        if hi <= corte:
            esq.append((lo, hi, val))
        elif lo >= corte:
            dir_.append((lo, hi, val))
        else:
            esq.append((lo, corte, val))
            dir_.append((corte, hi, val))
    return esq, dir_


def transformar(intervalos, op, x):
    """Aplica acc + x ou x - acc a cada intervalo inteiro [lo, hi)"""
    if op == "add":
        return [(lo + x, hi + x, val) for lo, hi, val in intervalos]
    # Para inteiros em [lo, hi - 1], x - acc gera [x - hi + 1, x - lo + 1)
    return [(x - hi + 1, x - lo + 1, val) for lo, hi, val in intervalos]


def combinar(intervalos):
    """Soma sobreposições e funde intervalos adjacentes com o mesmo valor"""
    base = 0
    eventos = defaultdict(int)

    for lo, hi, val in intervalos:
        if val == 0 or lo >= hi:
            continue
        if lo == NEG_INF:
            base += val
        else:
            eventos[lo] += val
        if hi != POS_INF:
            eventos[hi] -= val

    resultado = []
    atual = base
    prev = NEG_INF

    for ponto in sorted(eventos):
        delta = eventos[ponto]
        if delta == 0:
            continue
        if atual != 0:
            resultado.append((prev, ponto, atual))
        atual += delta
        prev = ponto

    if atual != 0:
        resultado.append((prev, POS_INF, atual))
    return resultado


def contar_origens(instrucoes, alvo):
    # Todo inteiro começa com multiplicidade 1
    dist = [(NEG_INF, POS_INF, 1)]

    for op, x, cond_op, y in instrucoes:
        if cond_op is None:
            dist = transformar(dist, op, x)
            if op == "sub":
                dist.reverse()
        elif cond_op == "<":
            verd, falso = dividir(dist, y)
            dist = combinar(transformar(verd, op, x) + falso)
        else:  # cond_op == ">" -> equivalente a >= y + 1
            falso, verd = dividir(dist, y + 1)
            dist = combinar(transformar(verd, op, x) + falso)

    for lo, hi, val in dist:
        if lo <= alvo < hi:
            return val
    return 0


if __name__ == "__main__":
    programa = carregar_programa("input11.txt")
    print("Parte 1:", executar(programa, 2026))
    print("Parte 2:", contar_origens(programa, 2026))