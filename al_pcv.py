import math
import random as rd
import numpy as np

Linha = list[int]
Matrix = list[Linha]


def gerar_caixeiro_viajante(n: int):
    m: Matrix = []
    for i in range(n):
        linha: Linha = []
        for j in range(n):
            if i == j:
                linha.append(0)
            else:
                linha.append(rd.randint(1, 100))
        m.append(linha)
    return m


def gerar_caixeiro_viajante_2(n: int) -> Matrix:
    mat = np.random.randint(0, n - 1, (n, n))
    np.fill_diagonal(mat, 0)
    return mat.tolist()


def gerar_problema(n: int, min: int, max: int) -> Matrix:
    mat = np.random.randint(min, max, (n, n))
    np.fill_diagonal(mat, 0)
    return mat.tolist()


def gerar_solucao_inicial(n: int) -> Linha:
    s = np.random.permutation(n)
    return s.tolist()


def avalia(n: int, s: Linha, m: Matrix):
    v = 0
    for i in range(n - 1):
        v += m[s[i]][s[i + 1]]
    v += m[s[n - 1]][s[0]]
    return v


def sucessores(atual: Linha, va: int, n: int, m: Matrix):
    melhor: Linha = atual.copy()
    vm: int = va

    pos: int = rd.randint(0, n - 1)

    for i in range(n):
        aux: Linha = atual.copy()
        x = aux[i]
        aux[i] = aux[pos]
        aux[pos] = x

        v_aux = avalia(n, aux, m)
        if v_aux < vm:
            melhor = aux
            vm = v_aux

    return melhor, vm


def sucessores_T(atual: Linha) -> Linha:
    novo = atual.copy()
    i, j = rd.sample(range(len(novo)), 2)
    novo[i], novo[j] = novo[j], novo[i]
    return novo


def encosta(si: Linha, vi: int, n: int, m: Matrix):
    atual: Linha = si.copy()
    va: int = vi

    while True:
        novo, vn = sucessores(atual, va, n, m)
        if vn < va:
            atual = novo
            va = vn
        else:
            break

    return atual, va


def encosta_iterativa(si: Linha, vi: int, n: int, m: Matrix, tentativas: int):
    atual: Linha = si.copy()
    va: int = vi

    for _ in range(tentativas):
        novo, vn = sucessores(atual, va, n, m)
        if vn < va:
            atual = novo
            va = vn

    return atual, va


def tempera_simulada(
    ti: float, tf: float, fr: float, si: Linha, vi: int, n: int, m: Matrix
):
    resp = atual = si.copy()
    vr = va = vi
    t = ti

    while t >= tf:
        novo = sucessores_T(atual)
        vn = avalia(n, novo, m)
        dE = vn - va

        if dE < 0:
            resp = atual = novo
            vr = va = vn
        else:
            ale = rd.random()
            aux = math.exp(-dE / t)
            if ale <= aux:
                atual = novo
                va = vn

        t *= fr

    return resp, vr
