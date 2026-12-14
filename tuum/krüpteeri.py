from tuum.võti import tähestik
from time import sleep


def krüpteeri(password, key):
    """Seob parooli ja võtme iga tähe indexid ning leiab tähestikust uue vastava tähe sellele"""

    krüpteeritud_parool = ""

    for i in range(len(password)):

        # tähestik: abcdefg12345ABCDEFG
        # parool: faad3
        # 5ba4a.......


        password_index_tähestikus = tähestik.index(password[i])  # 5
        key_index_tähestikus = tähestik.index(key[i]) # 11

        uue_tähe_index = (password_index_tähestikus +
                          key_index_tähestikus) % len(tähestik) # 16 "E"

        krüpteeritud_parool += tähestik[uue_tähe_index]

    return krüpteeritud_parool
