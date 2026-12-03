from collections import Counter

with open("input2") as f:
    programa = f.read().strip()

cores = "roygbv"


# parte 1

posicao = 0
total = 0

for cor in programa:
    destino = cores.index(cor) # indexa cores como se fosse um array
    distancia = (destino - posicao) % 6 # passos para frente
    if distancia == 0 :
        distancia = 6
    total += distancia
    posicao = destino

print(total)

# parte 2

bag = Counter(programa) # cores a serem usadas
posicao = 0
total = 0

# olhar para frente a fim de encontrar a maior distancia enquanto caminha no input
for _ in range(len(programa)):
    melhorDistancia = False
    for distancia in range(6,0,-1): # as maiores distancias primeiro
        cor = cores[(posicao+distancia)%6] # descobre a cor que fica a distancia fornecida
        if bag[cor] > 0 and not melhorDistancia:
            bag[cor] -= 1
            total += distancia
            posicao = (posicao+distancia) % 6
            melhorDistancia = True

print(total)