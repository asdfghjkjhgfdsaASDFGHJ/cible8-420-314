# Livrable 2 — Prototype du comptoir de prêt

**Adam Khalfane · 420-314**

Le prototype vérifie les deux capteurs et les deux sorties prévus pour le casier A. Le deuxième casier, l’écran et le journal seront ajoutés à l’étape d’intégration. [Plan du projet](../livrable-1/README.md) · [Consignes du cours](https://cegepmv.github.io/420-314/10-projet/index.html)

## Câblage du casier A

Préparer un Arduino Nano ESP32 avec MicroPython, un capteur de pression KS0309, une fourche optique KS0009, le module DEL RGB, le module DEL simple, un câble USB de données et des fils Dupont. Une petite boîte, un plateau et une languette en carton suffisent pour les essais.

Débrancher l’USB pour câbler. Utiliser les noms imprimés sur les modules. Le code utilise les numéros GPIO entre parenthèses. [Brochage Arduino Nano ESP32](https://docs.arduino.cc/resources/pinouts/ABX00083-full-pinout.pdf)

| Module | Alimentation | Signal |
| --- | --- | --- |
| Capteur de pression KS0309 | `V → 3V3`, `G → GND` | `S → A0` (GPIO 1) |
| Fourche optique KS0009 | `V → 3V3`, `G → GND` | `S → D2` (GPIO 5) |
| DEL RGB à anode commune | `V → 3V3` | `R → D5` (GPIO 8), laisser les canaux `G` et `B` libres |
| DEL simple sur module | `V → 3V3`, `G → GND` | `S → D3` (GPIO 6) |

Poser le plateau sur la zone sensible du KS0309 pour que la boîte y transmette sa charge. Utiliser une boîte légère et respecter la plage du capteur de 0 à 500 g. Fixer la languette afin qu’elle coupe le faisceau de la fourche quand la boîte atteint le fond du casier. [Fiche KS0309](https://docs.keyestudio.com/projects/KS0309/en/latest/docs/KS0309.html) · [Fiche KS0009](https://docs.keyestudio.com/projects/KS0009/en/latest/docs/KS0009.html)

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
| **1 · Entrée analogique** | Laisser le plateau à vide, poser la boîte, puis l’enlever pendant les huit secondes. | La valeur ADC varie. La console indique les valeurs minimale et maximale. | À relever · vide et boîte posée |
| **2 · Entrée numérique** | Insérer et retirer la languette de la fourche. | La console passe d’un état `0` ou `1` à l’autre, puis revient à l’état initial. | À relever · faisceau libre et coupé |
| **3 · Sortie PWM** | Observer le canal rouge de la DEL RGB. | L’intensité monte par paliers de 0 à 100 %, puis la DEL s’éteint. | À confirmer sur le montage |
| **4 · Sortie numérique** | Observer la DEL simple. | Elle alterne deux fois entre allumée et éteinte. | À confirmer sur le montage |

La valeur ADC représente le signal électrique du capteur. Pour le projet, les références à vide et avec le kit complet serviront à étalonner chaque casier. Le programme affiche les changements numériques qui restent stables pendant au moins 30 ms. Sur la DEL RGB à anode commune, le canal rouge s’allume pendant le niveau bas de la PWM, d’où l’inversion du rapport cyclique dans le code. [Référence MicroPython pour l’ESP32](https://docs.micropython.org/en/latest/esp32/quickref.html)

## Composant nouveau · Lecteur RFID MFRC522

Le lecteur permettra d’associer un prêt au badge de démonstration. Le Nano communiquera avec lui en **SPI**. Le premier essai d’intégration consistera à lire l’UID d’un badge compatible, à l’associer à un identifiant de démo et à éviter les lectures répétées tant que le badge reste devant le lecteur. Le câblage SPI prévu figure dans le [plan du projet](../livrable-1/README.md#matériel-et-attribution-préliminaire-des-broches). [Fiche technique NXP](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf)

## Utilisation de l’IA

ChatGPT a aidé à adapter le programme d’essais au matériel du comptoir et à structurer la fiche de démonstration. Les observations sont à relever sur le montage lors des essais.
