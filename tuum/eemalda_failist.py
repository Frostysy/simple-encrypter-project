from pathlib import Path

parooli_kaust = Path.home() / "Documents" / "Krüpteeria" / \
    "Programmi Failid" / "krüpteeringud.txt"

võtme_kaust = Path.home() / "Documents" / "Krüpteeria" / \
    "Programmi Failid" / "võtmed.txt"


def kustuta_parool(indeks):
    with open(parooli_kaust, "r", encoding="utf-8") as fail:
        paroolid = fail.readlines()

    with open(võtme_kaust, "r", encoding="utf-8") as fail:
        võtmed = fail.readlines()

    if len(paroolid) != len(võtmed):
        raise ValueError("Failides olevate kirjete arv ei ühti!")

    if not 0 <= indeks < len(paroolid):
        raise IndexError("Vigane indeks!")

    del paroolid[indeks]
    del võtmed[indeks]

    with open(parooli_kaust, "w", encoding="utf-8") as fail:
        fail.writelines(paroolid)

    with open(võtme_kaust, "w", encoding="utf-8") as fail:
        fail.writelines(võtmed)


