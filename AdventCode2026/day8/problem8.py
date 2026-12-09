# parte 1

dados = {}
with open("input8") as f:
    for linha in f:
        linha = linha.strip()
        if not linha:
            continue
        chave,valor = linha.split(": ")
        dados[chave] = valor

semente = dados["Seed"]
inicio = int(dados["Password start"]) + 100000000000000
tamanho = int(dados["Password length"])


s = semente
n = 1

while len(s) < inicio - 1 + tamanho:
    trecho = s[n-1 : 2*n-1] # n letras a partir da n-esima
    s += trecho[::-1]
    n += 1

print(s[inicio-1 : inicio - 1 + tamanho])

# parte 2

from math import isqrt

dados = {}
with open("input8") as f:
    for linha in f:
        linha = linha.strip()
        if not linha:
            continue
        chave, valor = linha.split(":", 1)
        dados[chave.strip()] = valor.strip()

semente = dados["Seed"]
inicio = int(dados["Password start"]) + 100000000000000
tamanho = int(dados["Password length"])

L0 = len(semente)

def letra(p):                         # letra no índice p (a partir de 0)
    while p >= L0:                    # enquanto ainda é uma letra copiada
        q = p - L0                    # posição dentro da parte acrescentada
        n = (1 + isqrt(1 + 8 * q)) // 2        # passo cujo bloco contém p
        j = q - n * (n - 1) // 2               # posição dentro do bloco
        p = 2 * n - 2 - j                      # de onde essa letra foi copiada
    return semente[p]

print("".join(letra(p) for p in range(inicio - 1, inicio - 1 + tamanho)))