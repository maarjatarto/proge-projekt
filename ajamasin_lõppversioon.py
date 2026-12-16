# Tehisaru kasutus:
# Kasutasime tehisaru abi ideede läbiarutamisel, ka tsükli lõpetamise parandamiseks ja vigade silumiseks.
# Paari ajavahemiku ja ostujõu valemi täpsustamisel. 
# eesti_ajastud.csv on loodud tehisaruga, andes talle ette Eesti Entsüklopeedia lehelt Eesti ajaloo kronoloogia.

# Mida pidime parandama või muutma:
# Tegime rahaühikud täpsemaks (sendid, pennid)
# Tõstsime vajalikud varafailid (fondi, pildid ja CSV-faili) õigesse kausta, et vältida FileNotFoundError-it, 
# Sidusime rahaühikute ja ostujõu arvutused GUI vaadetega.
# Lisasime ostujõu osa, mis annaks näiteid palju asju (piim, leib) sisestatud raha eest saaks osta.
# Kasutajaliides

# Mida õppisime:
# Allikate usaldusväärsusest
# Õppisime graafilise liidese tööpõhimõtteid Pygame'is, failiteede ja sõltuvuste haldamist eri keskkondades, koostööd
# ühise koodibaasi kallal ning koodi testimist ja silumist enne esitamist.


# AJAREIS EESTI RAHAS
# Vajalik: pip install pygame-ce
#
# Hoia see fail samas kaustas järgmiste failidega:
# ParkLaneNF.ttf, lill.png, lilleke3.png, raam-1000.png,
# põõsad-1000marka.png, ikoon_100marka.png, eestiajastud1.csv.



import os
import random
import sys

import pygame


# -------------------------------------------------
# SEADISTUSED
# -------------------------------------------------

LAIUS = 1000
KORGUS = 700
FPS = 60

KAUST = os.path.dirname(os.path.abspath(__file__))

# Värvid
MUST = (0, 0, 0)
VALGE = (255, 249, 225)
KULD = (140, 116, 20)
HELE_KULD = (210, 180, 70)
HALL = (90, 90, 90)
PUNANE = (145, 12, 12)

# Fondid
FONDI_FAIL = os.path.join(KAUST, "ParkLaneNF.ttf")


# Eesti ajaloo perioodid
EESTI_AJASTUD = {
    "Eesti jääaega": (float("-inf"), -9000),
    "Eesti muinasaega": (-8999, 1200),
    "Eesti keskaega": (1201, 1558),
    "Eesti varauusaega": (1559, 1782),
    "Eesti uusaega": (1783, 1917),
    "esimesse Eesti Vabariigi aega": (1918, 1939),
    "I NK okupatsiooni aega": (1940, 1941),
    "Saksa okupatsiooni aega": (1942, 1944),
    "Nõukogude aega": (1945, 1990),
    "taasiseseisvunud Eesti vabariiki": (1991, 2026),
    "tulevikku": (2027, float("inf")),
}


class Ajareis:
    def __init__(self):
        pygame.init()

        
        self.ekraan = pygame.display.set_mode((LAIUS, KORGUS))
        pygame.display.set_caption("Ajareis Eesti rahas")
        self.kell = pygame.time.Clock()

        # Fondid
        self.font_pealkiri = pygame.font.Font(FONDI_FAIL, 52)
        self.font_tekst = pygame.font.Font(FONDI_FAIL, 32)
        self.font_viga = pygame.font.Font(FONDI_FAIL, 22)
        self.font_sisestus = pygame.font.Font(FONDI_FAIL, 30)
        self.font_nupp = pygame.font.Font(FONDI_FAIL, 28)

        # Pildid
        self.lilled = self.laadi_lilled()
        self.ajamasina_lill = self.laadi_pilt("lilleke3.png", (130, 120))
        self.lille_nurk = 0.0
        self.lille_kiirus = 45.0
        self.raam = self.laadi_pilt("raam-1000.png", (1000, 700))
        self.poosas = self.laadi_pilt("põõsad-1000marka.png", (900, 500))
        self.leib = self.laadi_pilt("leib2.webp", (100, 100))
        self.piim = self.laadi_pilt("piim.webp", (100, 100))
        self.eesti = self.laadi_pilt("eesti_kaart.png", (230, 150))
        self.ikoon = self.laadi_pilt("ikoon_100marka.png", None)

        uus_suurus = (
            int(self.ikoon.get_width() * 0.5),
            int(self.ikoon.get_height() * 0.5),
        )
        self.ikoon = pygame.transform.scale(self.ikoon, uus_suurus)

        # Taustal liikuvad lilled
        self.tahed = []
        for _ in range(55):
            self.tahed.append([
                random.uniform(0, LAIUS),
                random.uniform(0, KORGUS),
                random.uniform(0.3, 1.0),
                random.randrange(len(self.lilled)),
            ])

        self.tahtede_kiirus = 20.0
        self.tahtede_siht = 20.0

        # Mängu andmed
        self.olek = "sisestus"
        self.viga = ""
        self.raha = 0.0
        self.aasta = 0
        self.ajastu = ""

        # Sisestuskastide sisu ja aktiivne kast
        self.summa_tekst = ""
        self.aasta_tekst = ""
        self.aktiivne_kast = "summa"

        # Tekstiekraani andmed
        self.read = []
        self.rea_nr = 0
        self.tahti_naha = 0.0
        self.kiirendus_alates = None
        self.kui_valmis = None
        self.tulemuse_read = []
        self.ajaloo_read = []

        # Nuppude asukohad
        kesk = LAIUS // 2
        self.summa_kast = pygame.Rect(kesk - 150, 230, 300, 44)
        self.aasta_kast = pygame.Rect(kesk - 150, 330, 300, 44)
        self.start_nupp = pygame.Rect(kesk - 130, 440, 260, 56)
        self.edasi_nupp = pygame.Rect(kesk - 100, 590, 200, 54)
        self.uus_reis_nupp = pygame.Rect(kesk - 100, 500, 200, 54)
        self.sulge_nupp = pygame.Rect(kesk - 100, 570, 200, 54)

        self.naita_sisestus()

    # -------------------------------------------------
    # PILTIDE LAADIMINE
    # -------------------------------------------------

    def laadi_pilt(self, failinimi, suurus):
        # laeb kaustast pildi
        tee = os.path.join(KAUST, failinimi)

        pilt = pygame.image.load(tee).convert_alpha()
        if suurus:
            pilt = pygame.transform.smoothscale(pilt, suurus)
        return pilt

    def laadi_lilled(self):
        lill = self.laadi_pilt("lill.png", None)

        lilled = []
        for laius in (55, 44, 64):
            korgus = int(lill.get_height() * laius / lill.get_width())
            lilled.append(
                pygame.transform.smoothscale(lill, (laius, korgus))
            )

        return lilled

   
    # -------------------------------------------------
    # JOONISTAMISE ABIFUNKTSIOONID
    # -------------------------------------------------

    def kirjuta(self, tekst, font, varv, keskkoht):
        # joonistab teksti nii, et keskkoht määrab teksti asukoha
        pilt = font.render(tekst, True, varv)
        ristkylik = pilt.get_rect(center=keskkoht)
        self.ekraan.blit(pilt, ristkylik)


    def joonista_nupp(self, ristkylik, tekst, aktiivne=True):
        # joonistab kuldse raamiga nupu 
        taust = KULD if aktiivne else HALL

        pygame.draw.rect(self.ekraan, taust, ristkylik, border_radius=8)
        pygame.draw.rect(self.ekraan, KULD, ristkylik, 3, border_radius=8)

        self.kirjuta(
            tekst,
            self.font_nupp,
            VALGE,
            ristkylik.center,
        )

    def joonista_sisestuskast(self, ristkylik, tekst, aktiivne):
        # joonistab musta sisestuskasti valge teksti ja kuldse raamiga
        
        raamivarv = HELE_KULD if aktiivne else KULD

        pygame.draw.rect(self.ekraan, MUST, ristkylik)
        pygame.draw.rect(self.ekraan, raamivarv, ristkylik, 2)

        tekstipilt = self.font_sisestus.render(tekst, True, VALGE)
        self.ekraan.blit(
            tekstipilt,
            (ristkylik.x + 10, ristkylik.y + 5),
        )

        # Vilkuv kursor aktiivses kastis
        if aktiivne and pygame.time.get_ticks() % 1000 < 500:
            kursori_x = ristkylik.x + 12 + tekstipilt.get_width()
            pygame.draw.line(self.ekraan, VALGE, (kursori_x, ristkylik.y + 8), (kursori_x, ristkylik.bottom - 8), 2,)

    # -------------------------------------------------
    # EKRAAN 1: SUMMA JA AASTA SISESTAMINE
    # -------------------------------------------------

    def naita_sisestus(self):
        self.olek = "sisestus"
        self.viga = ""
        self.summa_tekst = ""
        self.aasta_tekst = ""
        self.aktiivne_kast = "summa"
        self.tahtede_siht = 20.0

    def alusta_reisi(self):
        # kontrollib sisestatud andmeid ja alustab ajareisi
        
        try:
            raha = float(self.summa_tekst.replace(",", "."))
            aasta = int(self.aasta_tekst)
        except ValueError:
            self.viga = "Sisesta summa ja aasta numbritena, nt 50 ja 1925."
            return

        if raha <= 0:
            self.viga = "Summa peab olema suurem kui 0."
            return

        self.raha = raha
        self.aasta = aasta
        self.ajastu = "tundmatusse ajastusse"

        for nimi, (algus, lopp) in EESTI_AJASTUD.items():
            if algus <= aasta <= lopp:
                self.ajastu = nimi
                break

        sissejuhatus = [
            f"Ahhaa, sa soovid reisida {self.ajastu}...",
            "Kui nii, siis nii...",
            "...Käivitame ajamasina...",
            "...Hakkame startima...",
            "3 ... 2 ... 1 ...",
            f"Reis õnnestus!! Sa oled aastas {self.aasta}.",
        ]

        self.naita_teksti(
            sissejuhatus,
            self.parast_sissejuhatust,
            kiirendus_alates=3,
        )
        

    # -------------------------------------------------
    # EKRAAN 2: AJAREISI TEKST
    # -------------------------------------------------

    def naita_teksti(self, read, kui_valmis, kiirendus_alates=None):
        self.olek = "tekst"
        self.read = read
        self.kui_valmis = kui_valmis
        self.kiirendus_alates = kiirendus_alates
        self.rea_nr = 0
        self.tahti_naha = 0.0
        self.uus_rida()

    def uus_rida(self):
        self.tahti_naha = 0.0

        if (self.kiirendus_alates is not None and self.rea_nr >= self.kiirendus_alates):
            self.tahtede_siht = 700.0
        else:
            self.tahtede_siht = 40.0

        # hakkame startima ja loendus: lill pöörleb kiiresti
        self.lille_kiirus = 360.0 if 3 <= self.rea_nr < 5 else 45.0

    def edasi(self):
        # liigub järgmise tekstirea juurde
        if self.tahti_naha < len(self.read[self.rea_nr]):
            return

        self.rea_nr += 1

        if self.rea_nr < len(self.read):
            self.uus_rida()
        else:
            self.kui_valmis()

    def parast_sissejuhatust(self):
        # ärast ajareisi näitame ajastu kirjeldust.
        self.ajaloo_read = self.otsi_ajastu_kirjeldus()
        self.olek = "ajalugu"
        self.tahtede_siht = 20.0

    def otsi_ajastu_kirjeldus(self):
        # loeb ajastu kirjelduse CSV-failist
        failitee = os.path.join(KAUST, "eestiajastud1.csv")
        with open(failitee, encoding="utf-8") as fail:
            for rida in fail:
                osad = rida.strip().split(";,")
                if len(osad) != 2:
                    continue
                vahemik, kirjeldus = osad
                algus, lopp = map(int, vahemik.split(","))
                if algus <= self.aasta <= lopp:
                    osad = kirjeldus.split(",")
                    if len(osad) >= 4:
                        return [
                            f"Eestis valitseb {osad[0].strip()}.",
                            f"Eestlasi kimbutavad {osad[1].strip()} ja {osad[2].strip()}.",
                            f"Hea on aga see, et {osad[3].strip()}.",
                        ]

        # raise ValueError(f"Aastale {self.aasta} ei leitud kirjeldust failist eestiajastud1.csv")

    def koosta_rahavahetuse_tulemused(self):
        
        # arvutab ligikaudse rahaühiku ja ostujõu võrdluse
        
        r = self.raha
        a = self.aasta

        if a < 800:
            return [
                f"Aastal {a} ei kasutatud Eesti aladel veel tavalisi rahatähti.",
                "Kauplemisel võidi kasutada hõbedat, karusnahku või vilja.",
                "Sinu eurodel poleks tolle aja jaoks otsest rahalist vastet.",
            ]

        if a <= 1917:
            raha_yhik, kurss = "hõberubla või münti", 15
            leiva_hind, piima_hind = 0.4, 0.3
            kontekst = "Kasutusel olid eri piirkondade ja aegade mündid."
        elif a <= 1927:
            raha_yhik, kurss = "Eesti mark", 350
            leiva_hind, piima_hind = 25.0, 20.0
            kontekst = "Eesti Vabariigi algusaastatel oli kasutusel Eesti mark."
        elif a <= 1940:
            raha_yhik, kurss = "Eesti kroon (EEK I)", 3.5
            leiva_hind, piima_hind = 0.2, 0.16
            kontekst = "1928. aastal tuli kasutusele Eesti kroon."
        elif a <= 1991:
            raha_yhik, kurss = "rubla", 2.5
            leiva_hind, piima_hind = 0.22, 0.28
            kontekst = "Sel perioodil oli kasutusel rubla; okupatsiooniaastatel muutus rahaolukord."
        elif a <= 2010:
            raha_yhik, kurss = "Eesti kroon (EEK II)", 15.6466
            leiva_hind, piima_hind = 8.0, 6.5
            kontekst = "Taasiseseisvunud Eesti krooni ametlik kurss oli 1 euro = 15,6466 krooni."
        elif a <= 2026:
            raha_yhik, kurss = "euro", 1
            leiva_hind, piima_hind = 1.3, 1.0
            kontekst = "Eestis on kasutusel euro."
        else:
            raha_yhik, kurss = "tuleviku arvestusühik", 0.4
            leiva_hind, piima_hind = 2.2, 1.7
            kontekst = "Tuleviku ostujõud on siin üksnes oletus."

        summa_yhikutes = r * kurss
        leiba = summa_yhikutes / leiva_hind
        piima = summa_yhikutes / piima_hind
        return [
            kontekst,
            f"{r:.2f} eurot oleks väärt ligikaudu {summa_yhikutes:.2f} {raha_yhik}.",
            f"Selle eest saaks umbes {leiba:.1f} pätsi leiba",
            f"või {piima:.1f} liitrit piima.",
        
        ]

    # -------------------------------------------------
    # MÄNGU UUENDAMINE
    # -------------------------------------------------

    def uuenda(self, dt):
        # Pöörame ajamasina lille ainult reisiteksti ajal.
        if self.olek == "tekst":
            self.lille_nurk = (self.lille_nurk + self.lille_kiirus * dt) % 360

        # Tähtede kiirus muutub sujuvalt.
        muutus = min(1.0, dt * 2)
        self.tahtede_kiirus += (
            self.tahtede_siht - self.tahtede_kiirus
        ) * muutus

        # Liigutame taustal olevaid lilli.
        for taht in self.tahed:
            taht[0] -= self.tahtede_kiirus * taht[2] * dt

            if taht[0] < -40:
                taht[0] = LAIUS
                taht[1] = random.uniform(0, KORGUS)

        # Näitame tekstirea tähti järk-järgult.
        if self.olek == "tekst":
            rida = self.read[self.rea_nr]
            self.tahti_naha = min(
                len(rida),
                self.tahti_naha + 35 * dt,
            )

    # -------------------------------------------------
    # EKRAANI JOONISTAMINE
    # -------------------------------------------------

    def joonista_taust(self):
        if self.olek in ("ajalugu", "rahavahetus", "lopp"):
            self.ekraan.fill(MUST)
        else:
            self.ekraan.fill(VALGE)
        for x, y, kiirus, lille_nr in self.tahed:
            self.ekraan.blit(self.lilled[lille_nr], (x, y))

    def joonista_sisestusekraan(self):
        self.kirjuta(
            "AJAREIS EESTI RAHAS",
            self.font_pealkiri,
            KULD,
            (LAIUS // 2, 90),
        )

        self.kirjuta(
            "Sisesta summa ja aasta ning käivita ajamasin",
            self.font_tekst,
            MUST,
            (LAIUS // 2, 150),
        )

        # Dekoratiivsed pildid
        self.ekraan.blit(self.raam, (0, 0))
        self.ekraan.blit(self.ikoon, (265, 380))
        self.ekraan.blit(self.poosas, (50, 180))

        # Sisestusväljade pealkirjad
        self.kirjuta("SUMMA EURODES:", self.font_tekst, MUST,(LAIUS // 2, 210),)
        self.kirjuta("AASTA, KUHU SOOVID REISIDA:", self.font_tekst, MUST, (LAIUS // 2, 310),)

        self.joonista_sisestuskast(
            self.summa_kast,
            self.summa_tekst,
            self.aktiivne_kast == "summa",
        )
        self.joonista_sisestuskast(
            self.aasta_kast,
            self.aasta_tekst,
            self.aktiivne_kast == "aasta",
        )

        self.joonista_nupp(self.start_nupp, "Alusta reisi")

        if self.viga:
            self.kirjuta(
                self.viga,
                self.font_viga,
                PUNANE,
                (LAIUS // 2, 405),
            )

    def joonista_tekstiekraan(self):
        tekst = self.read[self.rea_nr]
        nahtav_tekst = tekst[:int(self.tahti_naha)]
        read = [nahtav_tekst]
        

        for i, rida in enumerate(read):
            self.kirjuta(rida, self.font_tekst, MUST,(LAIUS // 2, 230 + i * 44),)

        # Ajamasina keskel pöörlev lill.
        pooratud_lill = pygame.transform.rotate(
            self.ajamasina_lill, self.lille_nurk
        )
        lille_ristkylik = pooratud_lill.get_rect(center=(LAIUS // 2, 390))
        self.ekraan.blit(pooratud_lill, lille_ristkylik)

        # Edasi-nupp muutub aktiivseks, kui kogu rida on nähtaval.
        nupp_aktiivne = self.tahti_naha >= len(tekst)
        self.joonista_nupp(
            self.edasi_nupp,
            "Edasi",
            nupp_aktiivne,
        )

    def joonista_infotekst(self, pealkiri, read, tekstivarv = MUST):
        self.kirjuta(pealkiri, self.font_pealkiri, KULD, (LAIUS // 2, 85))
        y = 190
        for tekst in read:
            
            sonad = tekst.split()
            rida = ""
            for sona in sonad:
                proov = (rida + " " + sona).strip()
                if self.font_tekst.size(proov)[0] <= 850:
                    rida = proov
                else:
                    self.kirjuta(rida, self.font_tekst, tekstivarv, (LAIUS // 2, y))
                    y += 42
                    rida = sona
            if rida:
                self.kirjuta(rida, self.font_tekst, tekstivarv, (LAIUS // 2, y))
                y += 48

        self.joonista_nupp(self.edasi_nupp, "Edasi")

    def joonista_ajaloekraan(self):
        self.joonista_infotekst("Ole ettevaatlik!", self.ajaloo_read, VALGE)

        self.ekraan.blit(self.eesti, (386, 420))
        
    def joonista_rahavahetusekraan(self):
        self.joonista_infotekst(
            "Rahavahetus ja ostujõud",
            self.tulemuse_read,
            VALGE
        )
        self.ekraan.blit(self.leib, (200, 450))
        self.ekraan.blit(self.piim, (700, 450))
        
    def joonista_lopuekraan(self):
        self.kirjuta("AJAREIS LÕPPES!", self.font_pealkiri, KULD, (LAIUS // 2, 180))
        self.kirjuta(
            f"Reisisid aastasse {self.aasta} ja võtsid kaasa {self.raha:.2f} €.",
            self.font_tekst, MUST, (LAIUS // 2, 280),
        )
        self.joonista_nupp(self.uus_reis_nupp, "Uus reis")
        self.joonista_nupp(self.sulge_nupp, "Sulge mäng")

    def joonista(self):
        self.joonista_taust()

        if self.olek == "sisestus":
            self.joonista_sisestusekraan()
        elif self.olek == "tekst":
            self.joonista_tekstiekraan()
        elif self.olek == "ajalugu":
            self.joonista_ajaloekraan()
        elif self.olek == "rahavahetus":
            self.joonista_rahavahetusekraan()
        elif self.olek == "lopp":
            self.joonista_lopuekraan()

        pygame.display.flip()

    # -------------------------------------------------
    # KASUTAJA SISESTUSE KÄSITLEMINE
    # -------------------------------------------------

    def lisa_taht(self, taht):
        
        #Lisab klaviatuurilt sisestatud märgi aktiivsesse kasti.
        
        if self.aktiivne_kast == "summa":
            lubatud = "0123456789.,"

            if taht in lubatud:
                self.summa_tekst += taht

        elif self.aktiivne_kast == "aasta":
            lubatud = "-0123456789"

            if taht in lubatud:
                self.aasta_tekst += taht

        self.viga = ""

    def kustuta_taht(self):
        if self.aktiivne_kast == "summa":
            self.summa_tekst = self.summa_tekst[:-1]
        elif self.aktiivne_kast == "aasta":
            self.aasta_tekst = self.aasta_tekst[:-1]

    def kasitle_sisestust(self, syndmus):
        if syndmus.key == pygame.K_BACKSPACE:
            self.kustuta_taht()

        elif syndmus.key == pygame.K_RETURN:
            if self.olek == "sisestus":
                self.alusta_reisi()
            elif self.olek == "tekst":
                self.edasi()

        elif syndmus.unicode:
            self.lisa_taht(syndmus.unicode)

    # -------------------------------------------------
    # HIIR JA NUPPUDE VAJUTAMINE
    # -------------------------------------------------

    def sulge(self):
        pygame.quit()
        sys.exit()

    def kasitle_hiirt(self, asukoht):
        if self.olek == "sisestus":
            if self.summa_kast.collidepoint(asukoht):
                self.aktiivne_kast = "summa"

            elif self.aasta_kast.collidepoint(asukoht):
                self.aktiivne_kast = "aasta"

            elif self.start_nupp.collidepoint(asukoht):
            
                self.alusta_reisi()

        elif self.olek == "tekst":
            if self.edasi_nupp.collidepoint(asukoht):
                if self.tahti_naha >= len(self.read[self.rea_nr]):
                    self.edasi()

        elif self.olek == "ajalugu":
            if self.edasi_nupp.collidepoint(asukoht):
                self.tulemuse_read = self.koosta_rahavahetuse_tulemused()
                self.olek = "rahavahetus"

        elif self.olek == "rahavahetus":
            if self.edasi_nupp.collidepoint(asukoht):
                self.olek = "lopp"

        elif self.olek == "lopp":
            if self.uus_reis_nupp.collidepoint(asukoht):
                self.naita_sisestus()

            elif self.sulge_nupp.collidepoint(asukoht):
                self.sulge()

    # -------------------------------------------------
    # MÄNGU PÕHITSÜKKEL
    # -------------------------------------------------

    def kaivita(self):
        while True:
            dt = self.kell.tick(FPS) / 1000

            for syndmus in pygame.event.get():
                if syndmus.type == pygame.QUIT:
                    self.sulge()

                if self.olek == "sisestus" and syndmus.type == pygame.KEYDOWN:
                    self.kasitle_sisestust(syndmus)

                elif self.olek in ("tekst", "ajalugu", "rahavahetus") and syndmus.type == pygame.KEYDOWN:
                    if syndmus.key == pygame.K_RETURN:
                        if self.olek == "tekst":
                            self.edasi()
                        elif self.olek == "ajalugu":
                            self.tulemuse_read = self.koosta_rahavahetuse_tulemused()
                            self.olek = "rahavahetus"
                        else:
                            self.olek = "lopp"

                if syndmus.type == pygame.MOUSEBUTTONDOWN:
                    if syndmus.button == 1:
                        self.kasitle_hiirt(syndmus.pos)

            self.uuenda(dt)
            self.joonista()


# Käivitame mängu.
if __name__ == "__main__":
    mang = Ajareis()
    mang.kaivita()
