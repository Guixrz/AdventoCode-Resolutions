from collections import defaultdict
from fractions import Fraction

instrucoes = []  # é uma lista porque se fosse dicionario , apagaria
# instruções de uma localização , ja que pode ter mais de 1

with open("input7") as f:
    for linha in f:
        linha = linha.strip()
        if not linha:
            continue
        p = linha.split()
        alvo = p[0]
        if p[2] == "at":
            x, y = p[3].split(",")
            instrucoes.append((alvo, "at", (int(x), int(y))))
        elif p[2] == "between":
            # Y é dx,dy de x
            instrucoes.append((alvo, "between", (p[3], p[5])))
        else:
            dx, dy = p[2].split(",")
            instrucoes.append((alvo, "from", (int(dx), int(dy), p[4])))

# Parte 1

composicoes = defaultdict(list)
for alvo, tipo, dados in instrucoes:
    composicoes[alvo].append((tipo, dados))

conhecidos = {}
andamento = set()


def resolucao(nome):
    if nome in conhecidos:
        return conhecidos[nome]
    if nome in andamento:
        return None
    andamento.add(nome)

    resultado = None
    for tipo, dados in composicoes.get(nome, []):  # cada definicao
        if tipo == "at":
            resultado = dados
        elif tipo == "from":
            dx, dy, origem = dados
            base = resolucao(origem)
            if base:
                resultado = (base[0] + dx, base[1] + dy)
        else:
            a, b = resolucao(dados[0]), resolucao(dados[1])
            if a and b:
                resultado = ((a[0] + b[0]) // 2, (a[1] + b[1])//2)

        if resultado:
            break  # apenas uma definição ja funciona
    andamento.discard(nome)
    if resultado:
        conhecidos[nome] = resultado
    return resultado


x, y = resolucao("SHOVEL")

print(f"localização: {x},{y}")

# Parte 2


def equacao(*termos):
    """Monta {nome: coeficiente}, somando nomes repetidos."""
    coefs = {}
    for nome, k in termos:
        coefs[nome] = coefs.get(nome, 0) + k
    return {n: Fraction(k) for n, k in coefs.items() if k != 0}


def montar_equacoes(instrucoes, eixo):          # eixo 0 = x, eixo 1 = y
    # cada uma: ({nome: coef}, constante)
    equacoes = []
    for alvo, tipo, dados in instrucoes:
        if tipo == "at":
            equacoes.append((equacao((alvo, 1)), Fraction(dados[eixo])))
        elif tipo == "from":
            dx, dy, origem = dados
            equacoes.append((equacao((alvo, 1), (origem, -1)),
                            Fraction((dx, dy)[eixo])))
        else:                                    # between: 2*alvo - a - b = 0
            a, b = dados
            equacoes.append(
                (equacao((alvo, 2), (a, -1), (b, -1)), Fraction(0)))
    return equacoes


def resolver(equacoes, procurado):
    isoladas = {}                                # variável → equação em que foi isolada
    for coefs, const in equacoes:
        # 1) substitui as variáveis que já foram isoladas
        while True:
            v = next((n for n in coefs if n in isoladas), None)
            if v is None:
                break
            c = coefs[v]
            p_coefs, p_const = isoladas[v]
            for n, k in p_coefs.items():
                coefs[n] = coefs.get(n, 0) - c * k
                if coefs[n] == 0:
                    del coefs[n]
            const -= c * p_const

        if not coefs:                            # equação redundante (0 = 0)
            assert const == 0, "instruções contraditórias"
            continue

        # 2) isola uma variável (deixando o procurado por último)
        v = min(coefs, key=lambda n: (n == procurado, n))
        c = coefs[v]
        coefs = {n: k / c for n, k in coefs.items()}
        const = const / c

        # 3) substitui v nas equações antigas
        for pv, (pc, pk) in list(isoladas.items()):
            if v in pc:
                f = pc[v]
                for n, k in coefs.items():
                    pc[n] = pc.get(n, 0) - f * k
                    if pc[n] == 0:
                        del pc[n]
                isoladas[pv] = (pc, pk - f * const)
        isoladas[v] = (coefs, const)

    # determinado só se a equação de 'procurado' ficou "procurado = número"
    coefs, const = isoladas.get(procurado, ({}, None))
    return const if coefs == {procurado: 1} else None


x = resolver(montar_equacoes(instrucoes, 0), "X")
y = resolver(montar_equacoes(instrucoes, 1), "X")
print(f"{x},{y}")
