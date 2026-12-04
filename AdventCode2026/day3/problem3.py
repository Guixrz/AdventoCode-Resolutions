with open("input3.txt") as f:
    mapa = [linha.rstrip("\n") for linha in f if linha.strip()]


# parte 1

linhas = len(mapa)
colunas = len(mapa[0])
total = 0

for linha in range(linhas):
    for coluna in range(colunas):
        if mapa[linha][coluna] != "#":
            continue

        for k in range(1, min(linhas-linha,colunas-coluna)):
            if (mapa[linha][coluna+k] == "#"
                and mapa[linha+k][coluna] == "#"
                and mapa[linha+k][coluna+k] == "#"):
                total += 1

print(total)

# a forma pensada inicialmente

n = len(mapa)
total = 0

for r in range(n):
    colunas = [c for c , ch in enumerate(mapa[r]) if ch == "#"]
    for i in range(len(colunas)):
        for j in range(i+1,len(colunas)):
            c1,c2 = colunas[i],colunas[j]
            k = c2 - c1
            if r+k < n and mapa[r+k][c1] == "#" and mapa[r+k][c2] == "#":
                total += 1

print(total)


# parte 2

arvores = {(r,c) for r,linha in enumerate(mapa)
                 for c,ch in enumerate(linha) if ch=="#"}

total = 0

for (r1,c1) in arvores: # primeiro canto
    for (r2,c2) in arvores: # segundo canto
        a = r2 - r1
        b = c2 - c1
        if a>0 and b>=0: # considerando so uma rotação
            if (r2 - b, c2 + a) in arvores and (r1 - b,c1 + a) in arvores: # somar os outros dois cantos girados (-b,a)
                total += 1

print(total)
