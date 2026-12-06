with open("input4") as f:
    codigos = [linha.strip() for linha in f if linha.strip()]


# parte 1

soma = 0

for codigo in codigos:
    for p in range(1,len(codigo) + 1):
        slots = {}
        conflito = False

        for i,cor in enumerate(codigo):
            if cor == "?":
                continue
            slot = i % p
            if slot in slots and slots[slot] != cor:
                conflito = True
                break
            slots[slot] = cor
        if not conflito:
            soma += p
            break

print(soma) 


# Parte 2

def menor_custo(c):
    for p in range(1,len(c) + 1):
        slots = {}
        conflito = False
        for i,cor in enumerate(c):
            if cor == "?":
                continue
            slot = i % p
            if slot in slots and slots[slot] != cor:
                conflito = True
                break
            slots[slot] = cor
        if not conflito:
            return p

print(menor_custo("".join(codigos)))