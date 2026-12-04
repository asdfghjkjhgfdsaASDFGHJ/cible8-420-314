# Livrable 2 — Prototype du comptoir de prêt

**Adam Khalfane · 420-314 · Projet individuel**

Les essais du prototype couvrent la lecture d’un badge, l’affichage OLED, le capteur de pression et le réglage de la DEL avec une molette. L’emprunt et le retour seront enchaînés à l’étape d’intégration. [Plan du projet](../livrable-1/README.md) · [Consignes du cours](https://cegepmv.github.io/420-314/10-projet/index.html)

## Câblage prévu pour le casier A

Débrancher l’USB pour câbler. Relier le rail `+` du breadboard au **3V3** du Nano et le rail `−` à **GND**. Utiliser les inscriptions sur les modules. Les numéros entre parenthèses sont les GPIO utilisés dans MicroPython. [Brochage du Nano ESP32](https://docs.arduino.cc/resources/pinouts/ABX00083-full-pinout.pdf)

| Module | Alimentation | Signal |
| --- | --- | --- |
| Capteur de pression KS0309 | `V → 3V3`, `G → GND` | `S → A0` (GPIO 1) |
| Potentiomètre Keyestudio | `V → 3V3`, `G → GND` | `S → A1` (GPIO 2) |
| OLED I²C 128 × 32 | `VCC → 3V3`, `GND → GND` | `SDA → A4` (GPIO 11), `SCK/SCL → A5` (GPIO 12) |
| Lecteur RFID RC522 | `3.3V → 3V3`, `GND → GND` | `SDA/CS → D10`, `SCK → D13`, `MOSI → D11`, `MISO → D12`, `RST → D9`. Laisser `IRQ` libre. |
| DEL intégrée au Nano ESP32 | Alimentée par le Nano | GPIO 45, câblé sur la carte |

Pour le potentiomètre sur breadboard, utiliser deux fils femelle-mâle pour l’alimentation et un fil femelle-femelle de `S` vers `A1`. [Fiche du potentiomètre](https://docs.keyestudio.com/projects/KS0014/en/latest/docs/KS0014.html)

Poser la pastille de pression sur une surface rigide et plane. Pour tester l’objet, mettre un petit patin de mousse ferme au centre du rond et faire reposer le poids de l’objet sur ce patin. Respecter la plage de 0 à 500 g du capteur. [Fiche KS0309](https://docs.keyestudio.com/projects/KS0309/en/latest/docs/KS0309.html)

### Câblage de l’éclairage pour le tournage

Avec les fils disponibles, filmer l’éclairage et les autres composants en deux prises. Débrancher l’USB entre les branchements.

| Prise | Branchement | Essais |
| --- | --- | --- |
| Éclairage externe | Libérer `A0` en retirant le signal du capteur de pression et libérer `D9` en retirant `RST` du RFID. Raccorder le signal de la molette à `A0` et celui de la DEL à `D9`. | `7` |
| Pression, RFID et OLED | Raccorder le capteur de pression à `A0` et `RST` du RFID à `D9`. Retirer les signaux de la molette et de la DEL externe de ces broches. | `2`, `5` et `4` |

Pour le module DEL avec `S/V/G`, raccorder `S → D9`, `V → 3V3` et `G → GND`. Pour une DEL à deux pattes, raccorder `D9` à l’anode à travers une résistance série de 330 Ω et la cathode à `GND`. La molette est alimentée entre `3V3` et `GND`. [Fiche du module DEL](https://docs.keyestudio.com/projects/KS0016/en/latest/docs/KS0016.html)

## Lancer le menu dans VS Code

1. Copier [essais_comptoir.py](essais_comptoir.py) sur le Nano avec Pymakr.
2. Ouvrir le terminal série du Nano. Si nécessaire, utiliser `Ctrl+C` pour revenir à `>>>`.
3. Entrer les deux lignes ci-dessous. À l’invite `Essai >`, entrer le numéro du test et appuyer sur **Entrée**. Utiliser `0` pour quitter.

```python
import essais_comptoir
essais_comptoir.menu()
```

## Essais et résultats sur le montage

| Option | Manipulation | Résultat |
| --- | --- | --- |
| **1 · Détection de la boîte** | Mesurer à vide, puis avec la boîte posée. | Un seuil de présence est calculé seulement si les deux plages ADC se distinguent. La détection par le seul poids de la boîte reste à confirmer. |
| **2 · Pression en direct** | Faire la référence à vide, appuyer au centre de la pastille, puis relâcher. | La console affiche la lecture analogique et son écart par rapport au repos. Une réponse à l’appui au doigt a été observée. |
| **4 · Sortie numérique OLED** | Envoyer l’écran d’accueil. | L’I²C répond à `0x3C` et accuse réception des octets. Lors du dernier contrôle visuel, la dalle restait noire. |
| **5 · Entrée numérique RFID** | Approcher le badge bleu pendant que le lecteur attend. | Le Nano a lu un badge sur le lecteur de version `0x92` et lui a associé le DA fictif `0000001`. |
| **6 · Molette et sortie PWM** | Tourner d’une butée à l’autre en regardant la DEL intégrée. | Le programme lit `A1` et ajuste le temps d’allumage de la DEL à 1 kHz. L’intensité sur le montage est à confirmer avant de filmer. |
| **7 · Molette et DEL externe** | Tourner d’une butée à l’autre avec le câblage d’éclairage du tournage. | Le programme lit `A0` et commande la DEL externe en PWM sur `D9`. |

La pression et la molette utilisent l’ADC. Le programme moyenne 16 lectures et convertit la valeur de la molette en un rapport cyclique d’allumage de 0 à 100 %. Cette variation est la sortie analogique simulée par PWM. [Référence MicroPython pour l’ESP32](https://docs.micropython.org/en/latest/esp32/quickref.html) · [Chapitre PWM du cours](https://cegepmv.github.io/420-314/6-analogout/index.html)

## Vidéo de démonstration

Filmer les composants en gros plan et cadrer la console lorsqu’elle affiche le résultat. Une vidéo d’environ 1 min 15 suffit pour les montrer.

1. **0:00 à 0:10 · Présentation.** « Voici mon prototype de comptoir de prêt pour un casier. » Montrer le Nano, le lecteur, le capteur, l’OLED et la molette.
2. **0:10 à 0:30 · Molette.** Tourner lentement d’une butée à l’autre et filmer la DEL et le pourcentage qui varie. Avec la DEL externe sur `D9` et la molette sur `A0`, utiliser l’option 7. Avec la molette sur `A1` et la DEL intégrée, utiliser l’option 6.
3. **0:30 à 0:45 · RFID, option 5.** En deux prises, remettre le câblage RFID et pression avant de poursuivre. Présenter le badge et filmer **Badge de démonstration | DA 0000001** dans le terminal.
4. **0:45 à 1:00 · Pression, option 2.** Montrer la référence à vide, appuyer au centre du rond, relâcher et cadrer les valeurs. Utiliser l’option 1 seulement si le poids de la boîte produit un signal distinct à l’essai.
5. **1:00 à 1:15 · OLED, option 4.** Filmer le texte sur l’écran si les pixels s’allument. Si la dalle reste noire, montrer le message de transmission dans le terminal et expliquer que le bus I²C répond et que l’affichage reste à corriger.

## Composant nouveau et aide utilisée

Le RC522 lit l’UID du badge via SPI. Le programme associe le premier badge lu pendant la session à un DA fictif. Cette lecture servira à associer l’emprunt à l’identifiant lors de l’intégration. [Fiche NXP du MFRC522](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)

ChatGPT a aidé à rédiger le programme d’essais, à diagnostiquer l’OLED et à structurer cette fiche. Adam réalise les essais et la vidéo du montage.
