# Livrable 2 — Prototype du comptoir de prêt

**Adam Khalfane · 420-314**

Le prototype vérifie si un objet posé est détecté, lit un badge RFID, affiche l’état du casier et règle l’éclairage par bouton. Le journal sera ajouté à l’étape d’intégration. [Plan du projet](../livrable-1/README.md) · [Consignes du cours](https://cegepmv.github.io/420-314/10-projet/index.html)

## Câblage du casier A

Le montage utilise un Arduino Nano ESP32 avec MicroPython, un capteur de pression KS0309, un écran OLED I²C de type SSD1306 de 128 × 32, un lecteur RC522 avec un badge et un bouton jaune. Le bouton règle le voyant intégré au Nano. Préparer aussi un câble USB de données, des fils Dupont et un petit support pour l’objet.

Débrancher l’USB pour câbler. Utiliser les noms imprimés sur les modules. Le code utilise les numéros GPIO entre parenthèses. [Brochage Arduino Nano ESP32](https://docs.arduino.cc/resources/pinouts/ABX00083-full-pinout.pdf)

| Module | Alimentation | Signal |
| --- | --- | --- |
| Capteur de pression KS0309 | `V → 3V3`, `G → GND` | `S → A0` (GPIO 1) |
| OLED SSD1306 128 × 32 | `VCC → rail + (3V3)`, `GND → rail − (GND)` | `SDA → A4` (GPIO 11), `SCK → A5` (GPIO 12). La broche `SCK` de cet écran sert d’horloge I²C. |
| Lecteur RFID RC522 | `3.3V → 3V3`, `GND → GND` | `SDA/CS → D10`, `SCK → D13`, `MOSI → D11`, `MISO → D12`, `RST → D9`, laisser `IRQ` libre |
| Bouton jaune Keyestudio KS0029 | `V → rail + (3V3)`, `G → rail − (GND)` | `S → D4` (GPIO 7) |
| Voyant intégré au Nano ESP32 | Alimenté par le Nano | Canal GPIO 45, déjà câblé sur la carte |

Poser la pastille du KS0309 sur un fond rigide et plat. Mettre un petit patin de caoutchouc ou de mousse ferme au centre du rond sensible, puis poser l’objet sur ce patin pour lui transmettre le poids. Le patin doit tenir dans le rond. Si le plateau touche le fond ou les côtés du casier, il peut détourner une partie de la charge. Respecter la plage de 0 à 500 g. [Fiche KS0309](https://docs.keyestudio.com/projects/KS0309/en/latest/docs/KS0309.html)

## Lancer les essais dans VS Code

1. Copier seulement [essais_comptoir.py](essais_comptoir.py) sur la carte avec Pymakr.
2. Ouvrir le terminal MicroPython de la carte. Faire `Ctrl+C` si un programme tourne et que l’invite `>>>` n’est pas visible.
3. Entrer les deux lignes ci-dessous. Choisir un essai avec son numéro et appuyer sur **Entrée**. Choisir `0` pour quitter.

```python
import essais_comptoir
essais_comptoir.menu()
```

## Fiche de démonstration

| Essai | Action pendant la démo | Résultat attendu | Observation sur le montage |
| --- | --- | --- | --- |
| **1 · Pression, entrée analogique** | Lancer un relevé à vide et un relevé avec l’objet posé sans appuyer. Retirer et reposer l’objet pendant les 15 secondes suivantes. | Les plages ADC se distinguent. L’OLED affiche « Objet présent » ou « Casier vide ». | Réponse à l’appui observée. Détection par le seul poids à confirmer. |
| **4 · OLED, sortie numérique I²C** | Lancer l’essai et observer l’écran. | L’écran affiche le comptoir et, après la lecture du badge, le DA fictif. | À confirmer sur le montage. |
| **5 · RFID, entrée numérique SPI** | Approcher un seul badge du lecteur. | La console affiche la version et l’UID du badge compatible. Le premier badge lu pendant la session reçoit le DA de démo `0000001`. | Fonctionnement du lecteur confirmé pendant le montage. |
| **6 · Bouton et sortie PWM** | Appuyer trois fois sur le bouton en observant le voyant du Nano pendant l’essai de 20 secondes. | Le voyant s’allume doucement, devient plus brillant, puis s’éteint. | À confirmer sur le montage. |

L’essai 1 utilise la plage ADC à 0 dB. Il moyenne 16 lectures par mesure et compare 10 mesures à vide à 10 mesures avec l’objet. Si les plages sont suffisamment séparées, le seuil est calculé entre les deux. Sinon, la console signale que le poids appliqué n’est pas détectable de façon fiable dans cette configuration. [Référence MicroPython pour l’ESP32](https://docs.micropython.org/en/latest/esp32/quickref.html)

L’essai 6 commande un seul canal du voyant à 1 kHz. Les appuis font passer le temps d’allumage par cycle de 0 % à 35 %, puis à 80 % et de nouveau à 0 %. Cette variation d’intensité illustre la sortie analogique simulée par PWM. L’essai filtre les rebonds du bouton pendant 30 ms et éteint le voyant quand il se termine. [Fiche du bouton KS0029](https://docs.keyestudio.com/projects/KS0029/en/latest/docs/KS0029.html) · [Sortie analogique du cours](https://cegepmv.github.io/420-314/6-analogout/index.html)

## Composant nouveau · Lecteur RFID MFRC522

Le lecteur permettra d’associer un prêt au badge de démonstration. L’essai 5 vérifie la communication **SPI** et cherche un badge pendant 15 secondes. Après une lecture réussie, le menu réapparaît. Le journal des emprunts sera ajouté à l’intégration. [Fiche technique NXP](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)

## Utilisation de l’IA

ChatGPT a aidé à adapter le programme d’essais au matériel du comptoir et à structurer la fiche de démonstration. Les observations sont à relever sur le montage lors des essais.
