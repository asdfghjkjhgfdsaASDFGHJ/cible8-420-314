"""Essais du casier A du Comptoir de prêt intelligent sur Nano ESP32."""

from machine import ADC, Pin, PWM
from time import sleep_ms, ticks_diff, ticks_ms

GPIO_PRESSION = 1        # A0
GPIO_FOURCHE_OPTIQUE = 5  # D2
GPIO_ROUGE_RGB = 8       # D5
GPIO_DEL = 6             # D3

MAX_PWM = 65535
DUREE_LECTURE_MS = 8000
STABILITE_MS = 30


def test_pression():
    """Affiche les valeurs ADC à vide puis avec une charge légère."""
    adc = ADC(Pin(GPIO_PRESSION), atten=ADC.ATTN_11DB)
    print("A0 : laisse le plateau vide, puis pose et retire la boîte.")
    minimum = maximum = adc.read_u16()
    debut = ticks_ms()

    while ticks_diff(ticks_ms(), debut) < DUREE_LECTURE_MS:
        valeur = adc.read_u16()
        minimum = min(minimum, valeur)
        maximum = max(maximum, valeur)
        print("ADC brut : {:5d}".format(valeur))
        sleep_ms(250)

    print("Minimum : {} | Maximum : {}".format(minimum, maximum))


def test_entree_numerique(gpio, nom):
    """Affiche l'état initial et les changements stables de l'entrée."""
    capteur = Pin(gpio, Pin.IN)
    debut = ticks_ms()
    etat_stable = capteur.value()
    etat_candidat = etat_stable
    depuis = debut
    print("{} : état initial = {}".format(nom, etat_stable))

    while ticks_diff(ticks_ms(), debut) < DUREE_LECTURE_MS:
        maintenant = ticks_ms()
        lecture = capteur.value()
        if lecture != etat_candidat:
            etat_candidat = lecture
            depuis = maintenant
        if etat_candidat != etat_stable and ticks_diff(maintenant, depuis) >= STABILITE_MS:
            etat_stable = etat_candidat
            print("{} : nouvel état = {}".format(nom, etat_stable))
        sleep_ms(10)


def test_pwm():
    """Fait varier le rouge du module RGB à anode commune."""
    rouge = Pin(GPIO_ROUGE_RGB, Pin.OUT, value=1)
    pwm = PWM(rouge, freq=1000, duty_u16=MAX_PWM)
    try:
        for intensite in (0, 25, 50, 75, 100, 0):
            # La DEL est allumée pendant la partie basse de chaque période.
            duty = MAX_PWM - intensite * MAX_PWM // 100
            pwm.duty_u16(duty)
            print("D5 : intensité commandée {} %".format(intensite))
            sleep_ms(650)
    finally:
        pwm.duty_u16(MAX_PWM)
        pwm.deinit()
        rouge.init(Pin.OUT, value=1)


def test_del_numerique(gpio=GPIO_DEL):
    """Commande une sortie tout-ou-rien pendant deux cycles."""
    del_simple = Pin(gpio, Pin.OUT, value=0)
    try:
        for etat in (1, 0, 1, 0):
            del_simple.value(etat)
            print("GPIO {} : {}".format(gpio, "ON" if etat else "OFF"))
            sleep_ms(750)
    finally:
        del_simple.off()


def menu():
    essais = {
        "1": test_pression,
        "2": lambda: test_entree_numerique(GPIO_FOURCHE_OPTIQUE, "Fourche D2"),
        "3": test_pwm,
        "4": test_del_numerique,
    }

    while True:
        print("\nCOMPTOIR DE PRÊT | Essais du casier A")
        print("1  Capteur de pression  (A0, ADC)")
        print("2  Fourche optique      (D2, entrée numérique)")
        print("3  Rouge RGB            (D5, PWM)")
        print("4  DEL simple           (D3, sortie numérique)")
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
