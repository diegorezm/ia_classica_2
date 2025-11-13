import math
import random as rd

Linha = list[int]
Matrix = list[Linha]


def avalia(n: int, s: Linha, m: Matrix):
    v = 0
    for i in range(n - 1):
        v += m[s[i]][s[i + 1]]
    v += m[s[n - 1]][s[0]]
    return v
