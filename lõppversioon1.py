# Pealkiri: 
# Ajareis Eesti rahas: mäng, mis viib kasutaja ja tema valitud aastasse


# Autorid: Maarja Tarto ja Huko Orro
# Inspiratsiooni saime siit https://www.nationalarchives.gov.uk/currency-converter/
# Allikad ajaloolste materjalide jaoks: Eesti Entsüklopeeida, Wikipeedia, Eesti Pank, Tapa Muuseum

# Kirjeldus:
# Mängija sisestab summa eurodes ja aasta. Programm kirjeldab selle aja
# Eestit ning näitab, kui palju raha, leiba ja piima summa eest saaks.

# Paigaldamine: pip install pygame-ce
# Programmiga samas kaustas peavad olema:
#    eestiajastud1.csv, ParkLaneNF.ttf, lill.png, lilleke3.png,
#    raam-1000.png, põõsad-1000marka.png, deko-1000marka.png,
#    ikoon_100marka.png, eesti_kaart.png, leib2.webp, piim.webp


# Tehisaru kasutus:
# Kasutasime tehisaru abi ideede läbiarutamisel, koodi parandamiseks ja vigade silumiseks
# Paari ajavahemiku ja ostujõu valemi täpsustamisel. 
# eesti_ajastud.csv on loodud tehisaruga, andes talle ette Eesti Entsüklopeedia lehelt Eesti ajaloo kronoloogia.
# Pygame'i funktsioonid, tehnilised ülesanded ja objektide liigutamine on loodud tehisaru abiga
# Lühendasime tehisaru abil ka programmi pikkust, et see oleks optimaalsem 


# Mida pidime parandama või muutma:
# Tegime rahaühikud täpsemaks (sendid, pennid)
# Lõime ka oletusliku tulevikuperspektiivi
# Lisasime ostujõu osa, mis annaks näiteid palju asju (piim, leib) sisestatud raha eest saaks osta.
# Kasutajaliides oli tervikuna puudu

# Mida õppisime:
# Õppisime graafilise liidese tööpõhimõtteid Pygame'is, failiteede ja kogu kujunduste ja muu loomise kohta palju
# Õppisime ka koostööd ja tööd ühise koodi kallal ning koodi väga palju testimist ja silumist 
# Palju Eesti ajaloost ja allikate usaldusväärsusest


import random
import pygame

LAIUS = 1000
KORGUS = 700
KESK = LAIUS // 2
FPS = 60

MUST = (0, 0, 0)
VALGE = (255, 249, 225)
KULD = (140, 116, 20)
HELE_KULD = (210, 180, 70)
HALL = (90, 90, 90)
PUNANE = (232, 75, 75)

# aastad, mille kohta on failis kirjeldused
ESIMENE_AASTA = -13000
VIIMANE_AASTA = 1000000

# ajastu viimane aasta ja nimi
AJASTUD = [
    (-9000, "Eesti jääaega"),
    (1200, "Eesti muinasaega"),
    (1558, "Eesti keskaega"),
    (1782, "Eesti varauusaega"),
    (1917, "Eesti uusaega"),
    (1939, "esimesse Eesti Vabariigi aega"),
    (1941, "I NK okupatsiooni aega"),
    (1944, "Saksa okupatsiooni aega"),
    (1990, "Nõukogude aega"),
    (2026, "taasiseseisvunud Eesti Vabariiki"),
    (VIIMANE_AASTA, "tulevikku"),
]


# viimane kasutusaasta, rahaühik, ühikuid ühe euro eest,
# leivapätsi hind, piimaliitri hind ja selgitus (hinnad on ligikaudsed)
RAHAD = [
    (1917, "hõberubla või münti", 15, 0.4, 0.3,
     "Kasutusel olid eri piirkondade ja aegade mündid."),
    (1927, "Eesti marka", 350, 25.0, 20.0,
     "Eesti Vabariigi algusaastatel oli kasutusel Eesti mark."),
    (1940, "Eesti krooni (EEK I)", 3.5, 0.2, 0.16,
     "1928. aastal tuli kasutusele Eesti kroon."),
    (1991, "rubla", 2.5, 0.22, 0.28,
     "Sel raskel ajal oli kasutusel rubla ning okupatsiooni vältel "
     "muutus rubla väärtus mitu korda."),
    (2010, "Eesti krooni (EEK II)", 15.6466, 8.0, 6.5,
     "Taasiseseisvunud Eesti krooni ametlik kurss oli "
     "1 euro = 15,6466 krooni."),
    (2026, "eurot", 1, 1.3, 1.0, "Eestis on kasutusel euro."),
    (VIIMANE_AASTA, "tänast eurot (või krüptokrediiti)", 0.4, 2.2, 1.7,
     "Tulevikus on inflatsioon oma töö teinud."),
]


def laadi_pilt(failinimi, suurus=None):
    # laadib pildi programmi kaustast ja muudab soovi korral suurus
    pilt = pygame.image.load(failinimi).convert_alpha()
    if suurus:
        return pygame.transform.smoothscale(pilt, suurus) 
    else:
        return pilt


def leia_periood(tabel, aasta):
    # tagastab tabeli esimese rea, mille lõppaasta pole veel möödas
    for rida in tabel:
        if aasta <= rida[0]:
            return rida


def kirjelda_ajastut(aasta):
    # loeb CSV-failist aastale vastava ajastu kirjelduse
    with open("eestiajastud1.csv", encoding="utf-8") as fail:
        for rida in fail:
            # rea kuju: algus, lõpp;, ajastu, mure1, mure2, hea uudis
            vahemik, kirjeldus = rida.strip().split(";,")
            algus, lopp = map(int, vahemik.split(","))
            if algus <= aasta <= lopp:
                ajastu, mure1, mure2, hea = kirjeldus.split(",")
                return [
                    f"Eestis valitseb {ajastu}.",
                    f"Eestlasi kimbutavad {mure1} ja {mure2}.",
                    f"Hea on aga see, et {hea}.",
                ]


def arvuta_ostujoud(summa, aasta):
    
    # koostab teksti summa väärtusest ja ostujõust valitud aastal
    
    if aasta < 800:
        return [
            f"Aastal {aasta} rahatähti veel ei tuntud.",
            f"Sinu {summa:.2f} € asemel kaupleksid sa hoopis hõbevalge, "
            "karusnahkade või viljaga!",
        ], 0, 0

    _, yhik, kurss, leiva_hind, piima_hind, selgitus = leia_periood(
        RAHAD, aasta)
    raha = summa * kurss
    leibu = raha/ leiva_hind
    liitreid = raha / piima_hind
    return [
        selgitus,
        f"{summa:.2f} eurot oleks väärt ligikaudu {raha:.2f} {yhik}.",
        f"Selle eest saaks umbes {raha / leiva_hind:.1f} pätsi leiba "
        f"või {raha / piima_hind:.1f} liitrit piima.",
    ], leibu, liitreid


class Ajareis:
    
    # mängu aken, andmed ja ekraanid

    # olek näitab, milline ekraan on parajasti avatud:
    # sisestus -> tekst -> ajalugu -> rahavahetus -> lopp.
    

    def __init__(self):
        
        # ava aken, laadi fondid ja pildid ning näita avaekraani
        
        pygame.init()
        
        self.ekraan = pygame.display.set_mode((LAIUS, KORGUS))
        
        pygame.display.set_caption("Ajareis Eesti rahas")
        
        self.kell = pygame.time.Clock()
        self.tootab = True

        fondi_fail = "ParkLaneNF.ttf"
        
        self.font_pealkiri = pygame.font.Font(fondi_fail, 52)
        self.font_tekst = pygame.font.Font(fondi_fail, 32)
        self.font_sisestus = pygame.font.Font(fondi_fail, 30)
        self.font_nupp = pygame.font.Font(fondi_fail, 28)
        self.font_viga = pygame.font.Font(fondi_fail, 22)
        
        # pildid ja kujunduselemendid
        self.raam = laadi_pilt("raam-1000.png", (1000, 700))
        self.poosas = laadi_pilt("põõsad-1000marka.png", (900, 500))
        self.deko = laadi_pilt("deko-1000marka.png", (900, 500))
        self.leib = laadi_pilt("leib2.webp", (100, 100))
        self.piim = laadi_pilt("piim.webp", (100, 100))
        self.eesti = laadi_pilt("eesti_kaart.png", (230, 150))
        ikoon = laadi_pilt("ikoon_100marka.png")
        self.suur_ikoon = pygame.transform.scale_by(ikoon, 0.5)
        self.vaike_ikoon = pygame.transform.scale_by(ikoon, 0.3)

        # ajamasina keskel pöörlev lill
        self.ajamasina_lill = laadi_pilt("lilleke3.png", (130, 120))
        self.lille_nurk = 0.0
        self.lille_kiirus = 45.0

        # taustal liikuvad lilled: x, y, kiiruse kordaja ja pilt
        lill = laadi_pilt("lill.png")
        suhe = lill.get_height() / lill.get_width()
        lillepildid = [
            pygame.transform.smoothscale(lill, (laius, int(laius * suhe)))
            for laius in (55, 44, 64)
        ]
        
        self.taustalilled = [
            [random.uniform(0, LAIUS), random.uniform(0, KORGUS),
             random.uniform(0.3, 1.0), random.choice(lillepildid)]
            for _ in range(55)
        ]
        
        self.tausta_kiirus = 20.0
        self.tausta_siht = 20.0

        self.kastid = {
            "summa": pygame.Rect(KESK - 150, 230, 300, 44),
            "aasta": pygame.Rect(KESK - 150, 330, 300, 44),
        }
        
        self.start_nupp = pygame.Rect(KESK - 130, 440, 260, 56)
        self.edasi_nupp = pygame.Rect(KESK - 100, 590, 200, 54)
        self.uus_reis_nupp = pygame.Rect(KESK - 100, 500, 200, 54)
        self.sulge_nupp = pygame.Rect(KESK - 100, 570, 200, 54)

        self.ava_sisestus()

    # Mängu käik

    def ava_sisestus(self):
        # tühjendab väljad ja avab summa ning aasta sisestamise ekraani
        self.olek = "sisestus"
        self.sisestus = {"summa": "", "aasta": ""}
        self.aktiivne_kast = "summa"
        self.viga = ""
        self.tausta_siht = 20.0

    def alusta_reisi(self):
        
        # kontrollib sisestatud andmeid ja alustab ajareisi
        
        try:
            self.summa = float(self.sisestus["summa"].replace(",", "."))
            self.aasta = int(self.sisestus["aasta"])
        except ValueError:
            self.viga = "Sisesta summa ja aasta numbritena, nt 50 ja 1925."
            return

        if self.summa <= 0:
            self.viga = "Summa peab olema suurem kui 0."
            
        elif not ESIMENE_AASTA <= self.aasta <= VIIMANE_AASTA:
            self.viga = (f"Aasta peab olema vahemikus {ESIMENE_AASTA} "
                         f"kuni {VIIMANE_AASTA}.")
        
        else:
            ajastu = leia_periood(AJASTUD, self.aasta)[1]
            self.read = [
                f"Ahhaa, sa soovid reisida {ajastu}...",
                "Kui nii, siis nii...",
                "...Käivitame ajamasina...",
                "...Hakkame startima...",
                "3 ... 2 ... 1 ...",
                f"Reis õnnestus!! Sa oled aastas {self.aasta}.",
            ]
            self.olek = "tekst"
            self.alusta_rida(0)

    def alusta_rida(self, rea_nr):
        
        # hakkab näitama reisiteksti rida ja sea liikumise kiirust
        
        self.rea_nr = rea_nr
        self.tahti_naha = 0.0
        
        # alates stardist (rida 3) kihutab taust, loenduse ajal ka lill
        
        self.tausta_siht = 700.0 if rea_nr >= 3 else 40.0
        self.lille_kiirus = 360.0 if rea_nr in (3, 4) else 45.0

    def edasi(self):
        # liigub järgmise tekstirea või ekraani juurde
        
        if self.olek == "sisestus":
            self.alusta_reisi()
        elif self.olek == "tekst":
            if self.tahti_naha < len(self.read[self.rea_nr]):
                return
            if self.rea_nr + 1 < len(self.read):
                self.alusta_rida(self.rea_nr + 1)
            else:
                self.read = kirjelda_ajastut(self.aasta)
                self.tausta_siht = 20.0
                self.olek = "ajalugu"
        elif self.olek == "ajalugu":
            self.read = arvuta_ostujoud(self.summa, self.aasta)
            self.olek = "rahavahetus"
        elif self.olek == "rahavahetus":
            self.olek = "lopp"

    def uuenda(self, dt):
        # iigutab lilli ja toob teksti nähtavale; dt on aeg sekundites
        
        self.tausta_kiirus += (
            (self.tausta_siht - self.tausta_kiirus) * min(1.0, dt * 2))

        for lill in self.taustalilled:
            lill[0] -= self.tausta_kiirus * lill[2] * dt
            if lill[0] < -40:
                lill[0] = LAIUS
                lill[1] = random.uniform(0, KORGUS)

        if self.olek == "tekst":
            self.lille_nurk = (self.lille_nurk + self.lille_kiirus * dt) % 360
            self.tahti_naha = min(len(self.read[self.rea_nr]),
                                  self.tahti_naha + 35 * dt)

    # ekraanile kuvamise osa

    def kirjuta(self, tekst, font, varv, y):
        
        # kirjutab teksti akna keskele kõrgusele y
        
        pilt = font.render(tekst, True, varv)
        self.ekraan.blit(pilt, pilt.get_rect(center=(KESK, y)))

    def joonista_nupp(self, nupp, tekst, aktiivne=True):
        # joonistab kuldse raamiga nupu; mitteaktiivne nupp on hall
        taust = KULD if aktiivne else HALL
        pygame.draw.rect(self.ekraan, taust, nupp, border_radius=8)
        pygame.draw.rect(self.ekraan, KULD, nupp, 3, border_radius=8)
        self.kirjuta(tekst, self.font_nupp, VALGE, nupp.centery)

    def joonista_kast(self, nimi):
        # joonistab sisestuskast, aktiivsesse kasti ka vilkuv kursor
        kast = self.kastid[nimi]
        aktiivne = nimi == self.aktiivne_kast
        pygame.draw.rect(self.ekraan, MUST, kast)
        pygame.draw.rect(self.ekraan, HELE_KULD if aktiivne else KULD, kast, 2)

        tekst = self.font_sisestus.render(self.sisestus[nimi], True, VALGE)
        self.ekraan.blit(tekst, (kast.x + 10, kast.y + 5))

        if aktiivne and pygame.time.get_ticks() % 1000 < 500:
            x = kast.x + 12 + tekst.get_width()
            pygame.draw.line(self.ekraan, VALGE,
                             (x, kast.y + 8), (x, kast.bottom - 8), 2)

    def joonista_sisestusekraan(self):
        # kuvab summa ja aasta sisestamise ekraani
        
        self.kirjuta("AJAREIS EESTI RAHAS", self.font_pealkiri, KULD, 90)
        self.kirjuta("Sisesta summa ja aasta ning käivita ajamasin", self.font_tekst, MUST, 150)

        self.ekraan.blit(self.raam, (0, 0))
        self.ekraan.blit(self.suur_ikoon, (265, 380))
        self.ekraan.blit(self.poosas, (50, 180))

        self.kirjuta("SUMMA EURODES:", self.font_tekst, MUST, 210)
        self.joonista_kast("summa")
        self.kirjuta("AASTA, KUHU SOOVID REISIDA:", self.font_tekst, MUST, 310)
        self.joonista_kast("aasta")
        self.joonista_nupp(self.start_nupp, "Alusta reisi")
        self.kirjuta(self.viga, self.font_viga, PUNANE, 405)

    def joonista_tekstiekraan(self):
        
        # kuvab täht-tähelt ilmuva reisiteksti ja pöörleva lille
        
        rida = self.read[self.rea_nr]
        self.kirjuta(rida[:int(self.tahti_naha)], self.font_tekst, MUST, 230)

        lill = pygame.transform.rotate(self.ajamasina_lill, self.lille_nurk)
        self.ekraan.blit(lill, lill.get_rect(center=(KESK, 390)))
        self.joonista_nupp(self.edasi_nupp, "Edasi",
                           self.tahti_naha >= len(rida))

    def joonista_infoekraan(self, pealkiri):
        # kuvab pealkirja ja read
        
        self.kirjuta(pealkiri, self.font_pealkiri, KULD, 85)
        y = 190
        for tekst in self.read:
            rida = ""
            for sona in tekst.split():
                proov = f"{rida} {sona}".strip()
                if self.font_tekst.size(proov)[0] > 850:
                    self.kirjuta(rida, self.font_tekst, VALGE, y)
                    y += 42
                    proov = sona
                rida = proov
            self.kirjuta(rida, self.font_tekst, VALGE, y)
            y += 48
        self.joonista_nupp(self.edasi_nupp, "Edasi")

    def joonista_kogus(self, pilt, tekst, x):
        # joonistab pildi kohale x ja selle järele suurelt koguse
        self.ekraan.blit(pilt, (x, 450))
        kogus = self.font_pealkiri.render(tekst, True, HELE_KULD)
        self.ekraan.blit(kogus, kogus.get_rect(midleft=(x + 115, 500)))
    
    def joonista_lopuekraan(self):
        # kuvab reisi kokkuvõtte ning uue reisi ja sulgemise nupud
        self.kirjuta("AJAREIS LÕPPES!", self.font_pealkiri, KULD, 180)
        self.kirjuta(f"Reisisid aastasse {self.aasta} ja võtsid kaasa "
                     f"{self.summa:.2f} €.", self.font_tekst, MUST, 280)
        self.joonista_nupp(self.uus_reis_nupp, "Uus reis")
        self.joonista_nupp(self.sulge_nupp, "Sulge mäng")
        self.ekraan.blit(self.raam, (0, 0))
        self.ekraan.blit(self.vaike_ikoon, (357, 330))
        self.ekraan.blit(self.poosas, (50, 180))
        self.ekraan.blit(self.deko, (50, 10))

    def joonista(self):
        # joonistab tausta ja parajasti avatud ekraani
        tume = self.olek in ("ajalugu", "rahavahetus")
        self.ekraan.fill(MUST if tume else VALGE)
        for x, y, _, pilt in self.taustalilled:
            self.ekraan.blit(pilt, (x, y))

        if self.olek == "sisestus":
            self.joonista_sisestusekraan()
        elif self.olek == "tekst":
            self.joonista_tekstiekraan()
        elif self.olek == "ajalugu":
            self.joonista_infoekraan("Ole ettevaatlik!")
            self.ekraan.blit(self.eesti, (386, 420))
            self.ekraan.blit(self.raam, (0, 0))
        elif self.olek == "rahavahetus":
            self.joonista_infoekraan("Rahavahetus ja ostujõud")
            if self.leibu:
                self.joonista_kogus(self.leib, f"x {int(self.leibu)}", 130)
                self.joonista_kogus(self.piim, f"x {int(self.liitreid)} l",
                                    550)
            self.ekraan.blit(self.raam, (0, 0))
        else:
            self.joonista_lopuekraan()

        pygame.display.flip()

    # klaviatuur ja hiir

    def kasitle_klahvi(self, syndmus):
        # liigub edasi või muuda aktiivse kasti sisu 
        if syndmus.key == pygame.K_RETURN:
            self.edasi()
        elif self.olek == "sisestus":
            kast = self.aktiivne_kast
            tekst = self.sisestus[kast]
            lubatud = "0123456789.," if kast == "summa" else "-0123456789"
            if syndmus.key == pygame.K_BACKSPACE:
                self.sisestus[kast] = tekst[:-1]
            elif syndmus.unicode and syndmus.unicode in lubatud:
                # Üle 10 märgi ei mahu kasti ära
                self.sisestus[kast] = (tekst + syndmus.unicode)[:10]
                self.viga = ""

    def kasitle_hiirt(self, asukoht):
        # reageerib hiireklõpsule avatud ekraani kastidel ja nuppudel
        if self.olek == "sisestus":
            for nimi, kast in self.kastid.items():
                if kast.collidepoint(asukoht):
                    self.aktiivne_kast = nimi
            if self.start_nupp.collidepoint(asukoht):
                self.edasi()
        elif self.olek == "lopp":
            if self.uus_reis_nupp.collidepoint(asukoht):
                self.ava_sisestus()
            elif self.sulge_nupp.collidepoint(asukoht):
                self.tootab = False
        elif self.edasi_nupp.collidepoint(asukoht):
            self.edasi()

    def kaivita(self):
        # kordab mängu põhitsüklit, kuni mängija akna sulgeb
        while self.tootab:
            dt = self.kell.tick(FPS) / 1000
            for syndmus in pygame.event.get():
                if syndmus.type == pygame.QUIT:
                    self.tootab = False
                elif syndmus.type == pygame.KEYDOWN:
                    self.kasitle_klahvi(syndmus)
                elif (syndmus.type == pygame.MOUSEBUTTONDOWN
                      and syndmus.button == 1):
                    self.kasitle_hiirt(syndmus.pos)
            self.uuenda(dt)
            self.joonista()


def main():
    # Käivitab mängu
    Ajareis().kaivita()
    pygame.quit()


if __name__ == "__main__":
    main()
