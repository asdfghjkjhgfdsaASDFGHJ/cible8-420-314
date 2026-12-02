# Projet final 420-314

Le [livrable 1 · Comptoir de prêt intelligent](livrable-1/README.md) présente le projet proposé, le schéma de fonctionnement, les composants et la répartition du travail. [Version PDF](livrable-1/Livrable_1_Comptoir_de_pret.pdf)

## Cible 8

**420-314 · Livrable 2 · Prototype des entrées et sorties**

Cible 8 est un jeu d’adresse sur une matrice de 8 × 8 DEL. La molette déplace le viseur d’une colonne à l’autre et le bouton valide le tir. En mode entraînement, la cible reste fixe. En mode chrono, elle descend et le joueur dispose d’un temps limité. Le capteur d’inclinaison, lorsqu’il est disponible, détecte si la console a basculé au moment du tir. La DEL RGB indique la proximité et la DEL simple confirme une réussite.

## Montage des essais

Les photos montrent un potentiomètre Keyestudio « VR Sensor », un bouton jaune « Button Switch », un module RGB à quatre broches, un module DEL translucide à trois broches et une matrice 8 × 8. Il faut aussi l’Arduino Nano ESP32 (ABX00083), un câble USB de données et des fils Dupont.

Débrancher l’USB avant de câbler. Utiliser les marques sur chaque module et le **3V3** du Nano pour les modules du tableau. Relier toutes les masses **G** au **GND** du Nano. Dans le code MicroPython, les numéros correspondent aux **GPIO**, indiqués dans la dernière colonne. [Brochage Arduino Nano ESP32](https://docs.arduino.cc/resources/pinouts/ABX00083-full-pinout.pdf)

| Module | Broche `G` | Broche `V` | Signal vers le Nano |
| --- | --- | --- | --- |
| Potentiomètre | GND | 3V3 | `S → A0` (GPIO 1) |
| Bouton jaune | GND | 3V3 | `S → D4` (GPIO 7) |
| DEL RGB, canal rouge | Vert laissé libre | 3V3 | `R → D5` (GPIO 8). `B` laissé libre. |
| DEL simple | GND | 3V3 | `S → D3` (GPIO 6) |
| Capteur d’inclinaison, si disponible | GND | 3V3 | `S → D2` (GPIO 5) |

La lettre `G` sur le **module RGB à broche commune `V`** correspond au canal vert. Confirmer que le module porte `V`, `R`, `G` et `B` avant de câbler cette ligne. Le rouge s’allume quand `R` est tirée à 0 V. Le fabricant illustre le module avec une carte Uno à 5 V. Ici, le rouge est essayé sous 3,3 V avec l’ESP32. [Documentation Keyestudio du module RGB](https://docs.keyestudio.com/projects/KS0349/en/latest/KS0349.html#project-2-rgb-led)

Si l’armoire est ouverte, demander le [Digital Tilt Sensor](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn/viwyyfIQ7yNphuPKA/recmE0GRUN5QLecr6), indiqué à 63 exemplaires le 2 décembre. Il constitue l’entrée numérique du jeu et le bouton reste la commande de tir. En version avec le matériel des photos, le bouton détecte appuyé/relâché et sert d’entrée numérique de secours. Faire valider ce choix par la personne enseignante.

## Lancer le programme

Avec le micrologiciel MicroPython déjà installé, copier `livrable2.py` sur la carte à l’aide de Pymakr. Ouvrir le terminal du périphérique. Si un ancien programme tourne, appuyer sur `Ctrl+C` jusqu’à retrouver `>>>`, puis entrer ces deux lignes.

```python
import livrable2
livrable2.menu()
```

Avec Thonny configuré sur **MicroPython (ESP32)**, ouvrir `livrable2.py` et utiliser **Exécuter**. Avec `mpremote` installé sur le Mac, ouvrir un terminal dans le dossier et utiliser les commandes suivantes. Remplacer `PORT` par le port USB affiché, par exemple `/dev/cu.usbmodem1101`. Libérer ce port dans Pymakr ou Thonny avant de l’ouvrir avec `mpremote`.

```sh
mpremote connect list
mpremote connect PORT fs cp livrable2.py :livrable2.py
mpremote connect PORT repl
```

Dans le REPL, lancer les deux lignes Python ci-dessus. Les essais se sélectionnent par numéro avec **Entrée**.

## Démonstration au prof

| Essai | Action | Résultat attendu |
| --- | --- | --- |
| `1` · Entrée analogique | Tourner la molette d’une butée à l’autre | La valeur ADC sur A0 varie. Elle est affichée sur une échelle de 0 à 65 535. |
| `5` · Entrée numérique avec le capteur | Basculer le capteur puis le remettre dans sa position de départ | La console affiche les états `0` et `1`. L’orientation du module détermine lequel est à `0`. |
| `2` · Entrée numérique de secours | Presser puis relâcher le bouton jaune | La console affiche les deux états. Sur le KS0029, `0` correspond à l’appui. |
| `3` · Sortie PWM | Observer la DEL RGB | Le canal rouge s’allume graduellement par paliers, puis s’éteint. |
| `4` · Sortie numérique | Observer la DEL simple | Elle fait deux cycles allumé/éteint. |

Les lectures durent huit secondes et les sorties sont commandées par le programme. Si la DEL externe est trop faible, `livrable2.test_del_numerique(48)` commande le témoin intégré D13 depuis le REPL. Pour un potentiomètre figé, vérifier l’alimentation, la masse et le signal `S → A0` avant de relancer l’essai. Le pourcentage présenté est une fraction de l’échelle ADC et peut plafonner près de la butée haute.

Pendant la démo, expliquer que l’ADC convertit une tension variable en valeur numérique. L’entrée du bouton ou du capteur d’inclinaison donne deux états. Le programme attend 30 ms de stabilité pour filtrer les rebonds du contact. La PWM répète des impulsions à 1 kHz et varie le temps d’allumage du rouge. La DEL simple reçoit seulement `0` ou `1`.

## Composant nouveau · matrice 8 × 8

Les broches `G`, `V`, `SDA`, `SCL` et les trois commutateurs correspondent à la matrice Keyestudio **KS0396**, pilotée par le circuit **HT16K33**. Elle donne un affichage indépendant pour la cible et le viseur. L’intégration prévue comprend la détection de son adresse, l’initialisation du circuit et l’envoi de motifs de pixels par I²C. Les commutateurs sélectionnent l’adresse parmi `0x70` à `0x77`.

- [Fiche Keyestudio KS0396](https://docs.keyestudio.com/projects/KS0396/en/latest/docs/KS0396.html). Broches, alimentation de 4,5 à 5,5 V, choix d’adresse et exemple de motif.
- [Fiche technique Holtek HT16K33](https://cdn.sparkfun.com/assets/3/f/8/6/2/HT16K33v120.pdf). Niveaux électriques I²C, commandes et mémoire d’affichage.

Pour l’intégration, intercaler un **convertisseur de niveau I²C bidirectionnel 3,3 V ↔ 5 V**. Côté basse tension `LV` sur `3V3`, SDA du Nano sur `A4` (GPIO 11), SCL sur `A5` (GPIO 12). Côté haute tension `HV` à `5 V`, avec `SDA` et `SCL` de la matrice sur ce côté. Alimenter `V` de la matrice à `5 V` et relier les masses. Le `VBUS` fournit le 5 V du câble lorsque le Nano est alimenté par USB. Garder la matrice débranchée pendant les quatre essais si le convertisseur est indisponible. Les lignes I²C côté matrice peuvent remonter à 5 V, au-dessus du niveau des GPIO du Nano. [Guide Arduino Nano ESP32](https://docs.arduino.cc/tutorials/nano-esp32/cheat-sheet/) · [Application NXP sur la conversion I²C](https://www.nxp.com/docs/en/application-note/AN10441.pdf)

## Dépôt et validation

Les quatre essais avec le montage de base ont été confirmés sur l’Arduino Nano ESP32 le 2 décembre 2026. La valeur ADC varie avec la molette, l’appui et le relâchement changent l’état numérique, l’intensité du rouge varie par paliers et la DEL simple alterne entre allumé et éteint. La matrice 8 × 8 est le composant nouveau documenté pour l’intégration.

Ajouter le fichier `livrable2.py` et cette documentation au dépôt GitHub de l’équipe. Garder les fichiers et l’historique du livrable 1. Chaque membre valide et pousse ses propres contributions selon la consigne.

## Utilisation de l’IA

ChatGPT a aidé à identifier les composants à partir des photos, à consulter les fiches techniques, à proposer le scénario Cible 8 et à préparer le code MicroPython, les essais et la documentation. [Référence MicroPython pour l’ESP32](https://docs.micropython.org/en/latest/esp32/quickref.html)
