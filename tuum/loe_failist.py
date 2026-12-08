from tuum.eemalda_failist import parooli_kaust, võtme_kaust


def loe_paroolid():
    paroolid = []

    # Kui kumbagi faili pole veel loodud, tagastab tühja järjendi
    if not parooli_kaust.exists() and not võtme_kaust.exists():
        return paroolid

    with open(parooli_kaust, "r", encoding="utf-8") as fail:
        krüpteeringud = fail.read().splitlines()

    with open(võtme_kaust, "r", encoding="utf-8") as fail:
        võtmed = fail.read().splitlines()

    if len(krüpteeringud) != len(võtmed):
        raise ValueError("Paroolide ja võtmete arv ei ühti!")

    for i in range(len(krüpteeringud)):
        krüpteeritud, keskkond = krüpteeringud[i].split(" - ", 1)
        võti = võtmed[i]

        paroolid.append((keskkond, krüpteeritud, võti))

    return paroolid