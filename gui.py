import PySimpleGUI as sg
from parool.hindaja import hindaja
from tuum.võti import loo_võti, tähestik
from tuum.krüpteeri import krüpteeri
from tuum.dekrüpteeri import dekrüpteeri
from tuum.kirjuta_faili import parooli_fail, võtme_fail
from tuum.eemalda_failist import kustuta_parool
from tuum.loe_failist import loe_paroolid

sg.theme("DarkBlue3")

try:
    # Proovib lugeda salevstatud paroolid failidest
    salvestatud_paroolid = loe_paroolid()
# lugemisvea korral veateade ja väljumine
except (OSError, ValueError):
    sg.popup("Paroolifailide lugemine ebaõnnestus!")
    raise SystemExit

# krüpteerimise vahekaardi paigutus
krüpteerimise_layout = [
    [sg.Text("Sisesta oma parool:")],
    [sg.Input(key="-PAROOL-", password_char="*")],
    [sg.Text("Sisesta keskkond, kus parooli kasutad:")],
    [sg.Input(key="-KESKKOND-")],
    [sg.Button("Hinda parooli"), sg.Button("Krüpteeri")],
    [sg.Text("Parooli hinnang:")],
    [sg.Text("", key="-HINNANG-", size=(60, 6))],
    [sg.Text("Krüpteeritud parool:")],
    [
        sg.Input(key="-KRÜPTEERING-", readonly=True),
        sg.Button("Kopeeri", key="-KOPEERI-PAROOL-"),
    ],
    [sg.Text("Genereeritud võti:")],
    [sg.Input(key="-VÕTI-", readonly=True), sg.Button("Kopeeri", key="-KOPEERI-VÕTI-")],
]

# dekrüpteerimise vahekaardi paigutus
dekrüpteerimise_layout = [
    [sg.Text("Sisesta krüpteeritud parool:")],
    [sg.Input(key="-DEKRÜPTEERI-")],
    [sg.Text("Sisesta võti:")],
    [sg.Input(key="-SISENDVÕTI-")],
    [sg.Button("Dekrüpteeri")],
    [sg.Text("Dekrüpteeritud parool:")],
    [sg.Input(key="-TULEMUS-", readonly=True)],
]

# paroolihalduri vahekaardi paigutus
paroolihalduri_layout = [
    [sg.Text("Saa ülevaade oma paroolidest")],
    [
        sg.Listbox(
            values=[f"{i[0]} — {i[1]}" for i in salvestatud_paroolid],
            size=(60, 5),
            key="-SALVESTATUD-",
            select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
        )
    ],
    [
        sg.Button("Võti"),
        sg.Button("Kopeeri parool", key="-KOPEERI-SALVESTATUD-"),
        sg.Button("Kustuta"),
    ],
]

# layout on põhiakna paigutus, koondab 3 vahekaarti + väljumisnupp
layout = [
    [
        sg.TabGroup(
            [
                [
                    sg.Tab("KRÜPTEERIMINE", krüpteerimise_layout),
                    sg.Tab("DEKRÜPTEERIMINE", dekrüpteerimise_layout),
                    sg.Tab("PAROOLIHALDUR", paroolihalduri_layout),
                ]
            ]
        )
    ],
    [sg.Button("Välju")],
]

# sg.window loob akna
window = sg.Window("Paroolide krüpteerija", layout)


while True:
    # event on sündmus nt nupu vajatus, values sõnastik kus sisestusväljade väärtused võtme järgi
    event, values = window.read()

    if event == sg.WIN_CLOSED or event == "Välju":
        break

    # PAROOLI HINDAMINE
    if event == "Hinda parooli":
        parool = values["-PAROOL-"]
        keskkond = values["-KESKKOND-"]
        # tühi väli = hoiatus
        if keskkond == "":
            sg.popup("Sisesta keskkond!")
        if parool == "":
            sg.popup("Sisesta parool!")
        else:
            # hindaja funist skoor ja hoiatused
            skoor, hoiatused = hindaja(parool)
            if skoor == 0:
                window["-HINNANG-"].update(
                    "Parool vastab kõigile tingimustele!", text_color="lightgreen"
                )
            else:
                window["-HINNANG-"].update("\n".join(hoiatused),
                                           text_color="orange")

    # PAROOLI KRÜPTEERIMINE
    if event == "Krüpteeri":
        parool = values["-PAROOL-"]
        keskkond = values["-KESKKOND-"]

        if parool == "":
            sg.popup("Sisesta parool!")
        # kuna võti 64 tähemärki, siis piirab parooli pikkuse
        elif len(parool) > 64:
            sg.popup("Parooli maksimaalne pikkus võib olla 64 tähemärki!")
        # kontrollib kas paroolis lubamatud tähemärgid
        elif any(märk not in tähestik for märk in parool):
            sg.popup("Parool sisaldab lubamatuid tähemärke!")
        else:
            skoor, hoiatused = hindaja(parool)

            # kui on hoiatused, siis popup kus pakub kas parooli muuta või jätkata krüpteerimisega
            if skoor > 0:
                popup_layout = [
                    [sg.Text("\n".join(hoiatused), text_color="orange")],
                    [sg.Text("Kas soovid oma parooli muuta?",
                             text_color="white")],
                    [sg.Button("Muuda parooli"), sg.Button(
                        "Jätka krüpteerimisega")],
                ]

                popup_window = sg.Window(
                    "Parooli muutmine", popup_layout, modal=True)

                # salvestab valiku
                vastus, values = popup_window.read()

                popup_window.close()

                if vastus != "Jätka krüpteerimisega":
                    continue
            # geneb võtme loo_võti funiga
            võti = loo_võti()
            krüpteeritud_parool = krüpteeri(parool, võti)
            # salvestab genereeritud väärtused failidesse
            parooli_fail(krüpteeritud_parool, keskkond)
            võtme_fail(võti)
            salvestatud_paroolid = loe_paroolid()
            # uuendab salvestatud paroolide järjendit aknas
            window["-SALVESTATUD-"].update(
                values=[f"{i[0]} — {i[1]}" for i in salvestatud_paroolid]
            )
            # põhiaknasse genetud parool ja võti
            window["-KRÜPTEERING-"].update(krüpteeritud_parool)
            window["-VÕTI-"].update(võti)

    # KRÜTEERITUD PAROOLI KOPEERIMINE
    if event == "-KOPEERI-PAROOL-":
        if values["-KRÜPTEERING-"] != "":
            sg.clipboard_set(values["-KRÜPTEERING-"])
            sg.popup_quick_message(
                "Parool kopeeritud!",
                auto_close_duration=1,
                background_color="darkgreen",
                text_color="white",
            )
        else:
            sg.popup("Krüpteeri esmalt parool!")

    # VÕTME KOPEERIMINE
    if event == "-KOPEERI-VÕTI-":
        if values["-VÕTI-"] != "":
            sg.clipboard_set(values["-VÕTI-"])
            sg.popup_quick_message(
                "Võti kopeeritud!",
                auto_close_duration=1,
                background_color="darkgreen",
                text_color="white",
            )
        else:
            sg.popup("Genereeri esmalt võti!")

    # PAROOLI DEKRÜPTEERIMINE
    if event == "Dekrüpteeri":
        krüpteeritud_parool = values["-DEKRÜPTEERI-"]
        võti = values["-SISENDVÕTI-"]

        # tühi väli = hoiatus
        if krüpteeritud_parool == "" or võti == "":
            sg.popup("Täida mõlemad väljad!")

        # kui kõik korras, siis dekrüpteerib ja kuvab tulemuse
        else:
            tulemus = dekrüpteeri(krüpteeritud_parool, võti)
            window["-TULEMUS-"].update(tulemus)

    # PAROOLIHALDUR
    # SALVESTATUD KRÜPTEERITUD PAROOLI KOPEERIMINE
    if event == "-KOPEERI-SALVESTATUD-":
        indeksid = window["-SALVESTATUD-"].get_indexes()

        if not indeksid:
            sg.popup("Vali parool!")
        else:
            indeks = indeksid[0]
            keskkond, krüpteeritud, võti = salvestatud_paroolid[indeks]

            sg.clipboard_set(krüpteeritud)
            sg.popup_quick_message(
                "Parool kopeeritud!",
                auto_close_duration=1,
                background_color="darkgreen",
                text_color="white",
            )

    # SALVESTATUD VÕTME KOPEERIMINE
    if event == "Võti":
        indeksid = window["-SALVESTATUD-"].get_indexes()

        if not indeksid:
            sg.popup("Vali parool!")
        else:
            indeks = indeksid[0]
            keskkond, krüpteeritud, võti = salvestatud_paroolid[indeks]

            # Võtme hüpikakna paigutus
            võtme_layout = [
                [sg.Text(f"Keskkond: {keskkond}")],
                [sg.Text("Krüpteerimisvõti:")],
                [sg.Input(võti, readonly=True, size=(65, 1))],
                [sg.Button("Kopeeri võti"), sg.Button("Sulge")],
            ]

            popup_window = sg.Window("Krüpteerimisvõti", võtme_layout, modal=True)

            # Hüpikakna sündmuste tsükkel
            while True:
                vastus, _ = popup_window.read()

                if vastus == sg.WIN_CLOSED or vastus == "Sulge":
                    break

                if vastus == "Kopeeri võti":
                    sg.clipboard_set(võti)
                    sg.popup_quick_message(
                        "Võti kopeeritud!",
                        auto_close_duration=1,
                        background_color="darkgreen",
                        text_color="white",
                    )

            popup_window.close()

    if event == "Kustuta":
        indeksid = window["-SALVESTATUD-"].get_indexes()

        if not indeksid:
            sg.popup("Vali parool!")
        else:
            indeks = indeksid[0]
            keskkond, krüpteeritud, võti = salvestatud_paroolid[indeks]

            vastus = sg.popup(
                f"Kas soovid kustutada keskkonna {keskkond} parooli?",
                title="Parooli kustutamine",
                custom_text=("Kustuta", "Loobu"),
            )

            if vastus == "Kustuta":
                kustuta_parool(indeks)

                salvestatud_paroolid = loe_paroolid()

                window["-SALVESTATUD-"].update(
                    values=[f"{i[0]} — {i[1]}" for i in salvestatud_paroolid]
                )


window.close()
