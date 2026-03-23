from collections import deque
from dataclasses import dataclass


@dataclass
class Krawedz:
    do: int
    rev: int
    cap: int


@dataclass
class KrawedzWarstwowa:
    z: int
    do: int
    edge: Krawedz


class Graf:
    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]
        self.oryginalne = []

    def dodaj_krawedz(self, u, v, c):
        a = Krawedz(v, len(self.g[v]), c)
        b = Krawedz(u, len(self.g[u]), 0)
        self.g[u].append(a)
        self.g[v].append(b)
        self.oryginalne.append((u, v, c, a))


def bfs_poziomy(graf, s, t):
    poziom = [-1] * graf.n
    q = deque([s])
    poziom[s] = 0

    while q:
        v = q.popleft()
        for e in graf.g[v]:
            if e.cap > 0 and poziom[e.do] == -1:
                poziom[e.do] = poziom[v] + 1
                q.append(e.do)

    return poziom


def faza_mkm(graf, s, t, poziom):
    n = graf.n

    wyj = [[] for _ in range(n)]
    wej = [[] for _ in range(n)]

    pin = [0] * n
    pout = [0] * n
    aktywny = [False] * n

    for v in range(n):
        if poziom[v] != -1 and poziom[v] <= poziom[t]:
            aktywny[v] = True

    for v in range(n):
        if not aktywny[v]:
            continue

        for e in graf.g[v]:
            if e.cap > 0 and aktywny[e.do] and poziom[e.do] == poziom[v] + 1:
                le = KrawedzWarstwowa(v, e.do, e)
                wyj[v].append(le)
                wej[e.do].append(le)
                pout[v] += e.cap
                pin[e.do] += e.cap

    kolejka = deque()

    def dodaj_do_usuniecia(v):
        if v != s and v != t and aktywny[v] and (pin[v] == 0 or pout[v] == 0):
            kolejka.append(v)

    for v in range(n):
        dodaj_do_usuniecia(v)

    def usun_martwe():
        while kolejka:
            v = kolejka.popleft()

            if v == s or v == t:
                continue
            if not aktywny[v]:
                continue
            if pin[v] > 0 and pout[v] > 0:
                continue

            aktywny[v] = False

            for le in wyj[v]:
                if le.edge.cap > 0 and aktywny[le.do]:
                    pin[le.do] -= le.edge.cap
                    dodaj_do_usuniecia(le.do)

            for le in wej[v]:
                if le.edge.cap > 0 and aktywny[le.z]:
                    pout[le.z] -= le.edge.cap
                    dodaj_do_usuniecia(le.z)

    def pchaj_do_t(v, ile):
        if v == t:
            return ile

        wyslane = 0

        for le in wyj[v]:
            if wyslane == ile:
                break

            if not aktywny[v] or not aktywny[le.do]:
                continue
            if le.edge.cap == 0:
                continue

            mozna = min(ile - wyslane, le.edge.cap)
            poszlo = pchaj_do_t(le.do, mozna)

            if poszlo > 0:
                le.edge.cap -= poszlo
                graf.g[le.do][le.edge.rev].cap += poszlo
                pout[v] -= poszlo
                pin[le.do] -= poszlo
                wyslane += poszlo

        return wyslane

    def pchaj_do_s(v, ile):
        if v == s:
            return ile

        wyslane = 0

        for le in wej[v]:
            if wyslane == ile:
                break

            if not aktywny[v] or not aktywny[le.z]:
                continue
            if le.edge.cap == 0:
                continue

            mozna = min(ile - wyslane, le.edge.cap)
            poszlo = pchaj_do_s(le.z, mozna)

            if poszlo > 0:
                le.edge.cap -= poszlo
                graf.g[le.do][le.edge.rev].cap += poszlo
                pout[le.z] -= poszlo
                pin[v] -= poszlo
                wyslane += poszlo

        return wyslane

    usun_martwe()
    suma_fazy = 0

    while True:
        usun_martwe()

        najlepszy = -1
        potencjal = None

        for v in range(n):
            if v != s and v != t and aktywny[v]:
                p = min(pin[v], pout[v])
                if p > 0 and (potencjal is None or p < potencjal):
                    potencjal = p
                    najlepszy = v

        if najlepszy == -1:
            break

        f = potencjal

        doszlo_do_s = pchaj_do_s(najlepszy, f)
        doszlo_do_t = pchaj_do_t(najlepszy, doszlo_do_s)

        suma_fazy += doszlo_do_t

        for v in range(n):
            dodaj_do_usuniecia(v)

        usun_martwe()

    return suma_fazy


def mkm(graf, s, t):
    wynik = 0

    while True:
        poziom = bfs_poziomy(graf, s, t)
        if poziom[t] == -1:
            break

        dodane = faza_mkm(graf, s, t, poziom)
        if dodane == 0:
            break

        wynik += dodane

    return wynik


nazwy = {
    "s": 0,
    "x": 1,
    "y": 2,
    "u": 3,
    "t": 4
}

odwrotne = {v: k for k, v in nazwy.items()}

graf = Graf(5)
graf.dodaj_krawedz(nazwy["s"], nazwy["x"], 18)
graf.dodaj_krawedz(nazwy["s"], nazwy["y"], 20)
graf.dodaj_krawedz(nazwy["x"], nazwy["y"], 15)
graf.dodaj_krawedz(nazwy["x"], nazwy["u"], 20)
graf.dodaj_krawedz(nazwy["y"], nazwy["u"], 12)
graf.dodaj_krawedz(nazwy["u"], nazwy["t"], 14)
graf.dodaj_krawedz(nazwy["y"], nazwy["t"], 17)

maks_przeplyw = mkm(graf, nazwy["s"], nazwy["t"])

print("Maksymalny przepływ:", maks_przeplyw)
print("\nPrzepływy na krawędziach:")

for u, v, c, e in graf.oryginalne:
    przeplyw = c - e.cap
    print(f"{odwrotne[u]} -> {odwrotne[v]} : {przeplyw} / {c}")