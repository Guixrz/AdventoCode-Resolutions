with open("input5") as f:
    botoes = f.read().split()

# Parte 1

def aplicar_operacao1(valor,botao):
    b = botao[1:-1] # tira os colchetes
    if b.isdigit():
        return int(str(valor) + b)
    elif b.startswith("*"):
        return valor * int(b[1:])
    elif b.startswith("/"):
        return valor // int(b[1:])
    elif "->" in b:
        a,c = b.split("->")
        return int(str(valor).replace(a,c))
    elif b == "oct":
        return int(oct(valor)[2:])
    elif b == "bksp":
        return valor // 10
    


alcancados = {0}
atuais = {0}

for _ in range(3):
    novos = set()
    for valor in atuais:
        for botao in botoes:
            novos.add(aplicar_operacao1(valor,botao))
    alcancados|= novos # guarda tudo que apareceu
    atuais = novos

print(sum(alcancados))


# Parte 2

def aplicar_operacao2(valor,botao):
    b = botao[1:-1] # tira os colchetes
    if b.isdigit():
        r = int(str(valor) + b)
    elif b.startswith("*"):
        r = valor * int(b[1:])
    elif b.startswith("/"):
        r = valor // int(b[1:])
    elif "->" in b:
        a,c = b.split("->")
        r = int(str(valor).replace(a,c))
    elif b == "oct":
        r = int(oct(valor)[2:])
    elif b == "bksp":
        r = valor // 10

    return r if r<=9999 else valor

alcancados = {0}
atuais = {0}

while atuais:
    novos = set()
    for valor in atuais:
        for botao in botoes:
            novos.add(aplicar_operacao2(valor,botao))

    novos -= alcancados
    alcancados |= novos
    atuais = novos

print(sum(alcancados))