"""Essais du casier A du Comptoir de prêt intelligent sur Nano ESP32."""

from machine import ADC, Pin, PWM, SoftI2C, SoftSPI
from time import sleep_ms, ticks_diff, ticks_ms

GPIO_PRESSION = 1        # A0
GPIO_POTENTIOMETRE = 2   # A1
GPIO_OLED_SDA = 11       # A4
GPIO_OLED_SCL = 12       # A5
GPIO_VOYANT = 45         # Canal du voyant intégré, actif à l’état bas
GPIO_D9 = 18             # RST du RFID ou DEL externe selon le branchement

DUREE_PRESSION_MS = 15000
DUREE_RFID_MS = 15000
DUREE_ECLAIRAGE_MS = 20000
MAX_PWM = 65535
DA_DEMO = "0000001"


def _moyenne_adc(adc):
    total = 0
    for _ in range(16):
        total += adc.read_u16()
        sleep_ms(5)
    return total // 16


def _plage_pression(adc, nom):
    lectures = [_moyenne_adc(adc) for _ in range(10)]
    debut, fin = min(lectures), max(lectures)
    print("{} | ADC entre {} et {}".format(nom, debut, fin))
    return debut, fin


def test_pression():
    """Vérifie que le poids réel de l'objet se distingue de la mesure à vide."""
    adc = ADC(Pin(GPIO_PRESSION), atten=ADC.ATTN_0DB)
    input("Laisse le support vide, puis appuie sur Entrée. ")
    vide_min, vide_max = _plage_pression(adc, "À vide")
    input("Pose l’objet sur le centre de la pastille, lâche-le et appuie sur Entrée. ")
    charge_min, charge_max = _plage_pression(adc, "Objet posé")

    if charge_min > vide_max:
        sens, borne_vide, borne_charge = 1, vide_max, charge_min
    else:
        sens, borne_vide, borne_charge = -1, -vide_min, -charge_max
    separation = borne_charge - borne_vide
    if separation < 4:
        print("Signal trop faible ou instable. Mets un petit patin au centre de la pastille et réessaie.")
        afficher_oled(("Casier A", "Signal trop", "faible"), signaler=False)
        return

    seuil = (borne_vide + borne_charge) // 2
    marge = separation // 4
    present = True
    afficher_oled(("Casier A", "Objet present"), signaler=False)
    print("Objet présent. Retire et repose l’objet pendant 15 secondes.")
    debut = ticks_ms()
    while ticks_diff(ticks_ms(), debut) < DUREE_PRESSION_MS:
        valeur = _moyenne_adc(adc)
        seuil_actif = seuil - marge if present else seuil + marge
        nouvel_etat = valeur * sens >= seuil_actif
        if nouvel_etat != present:
            present = nouvel_etat
            message = "Objet present" if present else "Casier vide"
            afficher_oled(("Casier A", message), signaler=False)
            print("{} | ADC {}".format(message, valeur))
        sleep_ms(80)


def test_pression_directe():
    """Montre la réponse analogique quand on appuie, puis qu’on relâche."""
    adc = ADC(Pin(GPIO_PRESSION), atten=ADC.ATTN_0DB)
    input("Laisse la pastille libre, puis appuie sur Entrée. ")
    reference = _moyenne_adc(adc)
    print("Pendant 15 secondes, appuie doucement au centre du rond, puis relâche.")
    debut = ticks_ms()
    while ticks_diff(ticks_ms(), debut) < DUREE_PRESSION_MS:
        valeur = _moyenne_adc(adc)
        print("Pression | ADC : {} | Écart : {:+d}".format(valeur, valeur - reference))
        sleep_ms(300)


def test_eclairage(gpio_potentiometre, gpio_del, actif_bas):
    """Le potentiomètre règle le temps d’allumage de la DEL en PWM."""
    adc = ADC(Pin(gpio_potentiometre), atten=ADC.ATTN_11DB)
    niveau_eteint = int(actif_bas)
    voyant = Pin(gpio_del, Pin.OUT, value=niveau_eteint)
    pwm = PWM(voyant, freq=1000, duty_u16=MAX_PWM * niveau_eteint)
    precedent = None
    debut = ticks_ms()
    try:
        print("Pendant 20 secondes, tourne la molette d’une butée à l’autre.")
        while ticks_diff(ticks_ms(), debut) < DUREE_ECLAIRAGE_MS:
            valeur = _moyenne_adc(adc)
            intensite = (valeur * 100 + MAX_PWM // 2) // MAX_PWM
            if intensite != precedent:
                precedent = intensite
                rapport_haut = 100 - intensite if actif_bas else intensite
                pwm.duty_u16(MAX_PWM * rapport_haut // 100)
                print("Molette | ADC : {} | DEL : {} %".format(valeur, intensite))
            sleep_ms(80)
    finally:
        pwm.deinit()
        voyant.init(Pin.OUT, value=niveau_eteint)


def afficher_oled(lignes, signaler=True):
    """Affiche jusqu’à quatre lignes sur un SSD1306 I²C de 128 × 32 pixels."""
    largeur, hauteur = 128, 32
    try:
        import framebuf
        bus = SoftI2C(scl=Pin(GPIO_OLED_SCL), sda=Pin(GPIO_OLED_SDA), freq=100_000)
        adresses = bus.scan()
        adresse = next((a for a in (0x3C, 0x3D) if a in adresses), None)
        if adresse is None:
            if signaler:
                print("OLED absent sur I2C. Vérifie 3V3, GND, SDA sur A4 et SCL sur A5.")
            return

        # Initialisation SSD1306 en adressage horizontal, 128 colonnes et quatre pages.
        initialisation = bytes((
            0x00, 0xAE, 0xD5, 0x80, 0xA8, 31, 0xD3, 0, 0x40, 0x8D, 0x14,
            0x20, 0x00, 0xA1, 0xC8, 0xDA, 0x02, 0x81, 0x8F, 0xD9, 0xF1,
            0xDB, 0x30, 0xA4, 0xA6, 0x21, 0, 127, 0x22, 0, 3,
        ))
        if bus.writeto(adresse, initialisation) != len(initialisation):
            raise OSError("Initialisation OLED incomplète")
        donnees = bytearray(1 + largeur * hauteur // 8)
        donnees[0] = 0x40  # Octet de contrôle I²C pour les données d’image.
        ecran = framebuf.FrameBuffer(memoryview(donnees)[1:], largeur, hauteur, framebuf.MONO_VLSB)
        for numero, ligne in enumerate(lignes[:4]):
            ecran.text(ligne[:16], 0, 8 * numero)
        if bus.writeto(adresse, donnees) != len(donnees) or bus.writeto(adresse, b"\x00\xAF") != 2:
            raise OSError("Transfert OLED incomplet")
        if signaler:
            print("OLED | {} octets transmis à 0x{:02X}.".format(len(donnees), adresse))
    except OSError:
        if signaler:
            print("Erreur de communication OLED. Vérifie l’alimentation et les fils I2C.")
    except ImportError:
        if signaler:
            print("Ce micrologiciel MicroPython doit fournir le module framebuf pour l’OLED.")


def _crc_a(data):
    """Calcule le CRC des trames de sélection ISO 14443-A."""
    crc = 0x6363
    for octet in data:
        crc ^= octet
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return bytes((crc & 0xFF, crc >> 8))


def _lire_uid(transmettre):
    """Assemble l’UID d’un seul badge à partir de ses niveaux de sélection."""
    uid = bytearray()
    for selection in (0x93, 0x95, 0x97):
        bloc = transmettre(bytes((selection, 0x20)))
        if len(bloc) != 5 or bloc[0] ^ bloc[1] ^ bloc[2] ^ bloc[3] != bloc[4]:
            return b""

        trame = bytes((selection, 0x70)) + bloc
        sak = transmettre(trame + _crc_a(trame))
        if len(sak) != 3 or _crc_a(sak[:1]) != sak[1:]:
            return b""

        if not sak[0] & 0x04:
            uid.extend(bloc[:4])
            return bytes(uid)
        if bloc[0] != 0x88:
            return b""
        uid.extend(bloc[1:4])
    return b""


def test_rfid():
    """Vérifie le bus SPI et lit l’identifiant d’un badge de démonstration."""
    cs = Pin(21, Pin.OUT, value=1)     # D10, marqué SDA sur le RC522
    reset = Pin(GPIO_D9, Pin.OUT, value=0)
    spi = SoftSPI(
        baudrate=500_000, polarity=0, phase=0,
        sck=Pin(48), mosi=Pin(38), miso=Pin(47),  # D13, D11, D12
    )

    def ecrire(registre, valeur):
        cs.off()
        try:
            spi.write(bytes((registre << 1, valeur)))
        finally:
            cs.on()

    def lire(registre):
        reponse = bytearray(2)
        cs.off()
        try:
            spi.write_readinto(bytes((0x80 | (registre << 1), 0)), reponse)
        finally:
            cs.on()
        return reponse[1]

    def transmettre(trame, derniers_bits=0):
        ecrire(0x01, 0x00)  # CommandReg, attente
        ecrire(0x04, 0x7F)  # ComIrqReg, efface les interruptions
        ecrire(0x0A, 0x80)  # FIFOLevelReg, vide le tampon d’échange
        for octet in trame:
            ecrire(0x09, octet)  # FIFODataReg
        ecrire(0x01, 0x0C)  # CommandReg, émission puis réception
        ecrire(0x0D, 0x80 | derniers_bits)  # BitFramingReg, démarre l’émission

        debut = ticks_ms()
        try:
            while ticks_diff(ticks_ms(), debut) < 35:
                interruption = lire(0x04)
                if interruption & 0x02 or lire(0x06) & 0x1F:
                    return b""
                if interruption & 0x20:
                    if lire(0x0C) & 7:
                        return b""
                    return bytes(lire(0x09) for _ in range(lire(0x0A)))
            return b""
        finally:
            ecrire(0x01, 0x00)
            ecrire(0x0D, 0x00)

    sleep_ms(15)
    reset.on()
    sleep_ms(60)
    version = lire(0x37)  # VersionReg
    if version in (0, 0xFF):
        sleep_ms(60)
        version = lire(0x37)
    if version in (0, 0xFF):
        print("Lecteur absent sur SPI (version 0x{:02X}).".format(version))
        print("Vérifie 3V3 et GND, puis SDA D10, SCK D13, MOSI D11, MISO D12 et RST D9.")
        return

    print("Lecteur RFID | Version 0x{:02X}".format(version))
    ecrire(0x15, 0x40)  # TxASKReg, modulation à 100 %
    ecrire(0x11, 0x3D)  # ModeReg, préréglage pour les trames ISO 14443-A
    antenne = lire(0x14)
    ecrire(0x14, antenne | 3)  # TxControlReg, active les deux sorties RF
    sleep_ms(10)
    print("Approche un seul badge bleu du lecteur pendant deux secondes.")
    debut = ticks_ms()
    badge_detecte = False
    try:
        while ticks_diff(ticks_ms(), debut) < DUREE_RFID_MS:
            if len(transmettre(b"\x52", 7)) == 2:  # WUPA, réveille aussi un badge en veille
                badge_detecte = True
                uid = _lire_uid(transmettre)
                if uid:
                    print("Badge détecté | UID {}".format(uid.hex().upper()))
                    return uid
            sleep_ms(150)
        if badge_detecte:
            print("Badge détecté. Rapproche-le du lecteur et relance pour lire son UID.")
        else:
            print("Aucun badge détecté pendant les 15 secondes.")
    finally:
        ecrire(0x14, antenne & ~3)


def menu():
    badge_demo = None

    def afficher_test():
        if badge_demo:
            afficher_oled(("Badge reconnu", "DA " + DA_DEMO, "Casier A"))
        else:
            afficher_oled(("Comptoir de pret", "Casier A", "Passe ton badge"))

    def tester_badge():
        nonlocal badge_demo
        uid = test_rfid()
        if not uid:
            return
        if badge_demo is None:
            badge_demo = uid
        if uid == badge_demo:
            print("Badge de démonstration | DA {}".format(DA_DEMO))
            afficher_oled(("Badge reconnu", "DA " + DA_DEMO, "Casier A"), signaler=False)
        else:
            print("Badge inconnu.")
            afficher_oled(("Badge inconnu",), signaler=False)

    essais = {
        "1": test_pression,
        "2": test_pression_directe,
        "4": afficher_test,
        "5": tester_badge,
        "6": lambda: test_eclairage(GPIO_POTENTIOMETRE, GPIO_VOYANT, actif_bas=True),
        "7": lambda: test_eclairage(GPIO_PRESSION, GPIO_D9, actif_bas=False),
    }

    while True:
        print("\nCOMPTOIR DE PRÊT | Essais du casier A")
        print("1  Détection de l’objet (pression A0)")
        print("2  Pression en direct   (appui et relâchement)")
        print("4  Afficheur OLED       (I2C, A4 et A5)")
        print("5  Lecteur RFID         (SPI, badge bleu)")
        print("6  Molette et éclairage (A1, PWM intégrée)")
        print("7  Molette et DEL externe (A0/D9, RFID RST débranché)")
        print("0  Quitter")
        choix = input("Essai > ").strip()

        if choix == "0":
            return
        essai = essais.get(choix)
        if essai is None:
            print("Choisis un numéro du menu.")
            continue
        essai()


if __name__ == "__main__":
    menu()
