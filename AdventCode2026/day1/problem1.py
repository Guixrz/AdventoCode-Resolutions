"""
Primeiro dia do adventCode, na qual pede-se as 3 maiores
ocorrências dentro do input1 como primeira parte e as 3
menores ocorrências dentro do input 1 como segunda parte
"""

with open("input1") as f:
    nums = [int(linha) for linha in f if linha.strip()]

count = dict()
for num in nums:
    if num not in count:count[num] = 0
    count[num] += 1

pairs = [(value,key) for key, value in count.items()]
pairs.sort()

#print(pairs)

print("PARTE 1")
print(pairs[-3][1] * pairs[-2][1] * pairs[-1][1])

print("PARTE 2")
print(pairs[0][1] * pairs[1][1] * pairs[2][1])