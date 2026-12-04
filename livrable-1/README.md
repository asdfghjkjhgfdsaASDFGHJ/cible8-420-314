# Comptoir de prêt intelligent

**420-314 · Livrable 1 · Choix et plan de projet · Automne 2026**

**Projet individuel réalisé par Adam Khalfane**

[Plan en PDF](Livrable_1_Comptoir_de_pret.pdf) · [Prototype et essais du livrable 2](../livrable-2/README.md)

## Problème et solution

Dans un atelier scolaire, une boîte de matériel peut être retirée ou remise dans l’armoire sans que son état soit clair. Le comptoir de prêt utilise un seul casier pour associer un prêt à un badge et indiquer si un kit est disponible ou emprunté. Le capteur de pression sous le plateau sert à observer le retrait et le retour de la boîte. Une molette règle la luminosité de la DEL pour éclairer le comptoir selon le besoin.

## Scénario prévu

1. La boîte est dans le casier A. L’OLED affiche **Casier A disponible**. La molette permet de régler la luminosité.
2. L’étudiant présente son badge et retire la boîte. Lorsque la charge retombe près de la valeur mesurée à vide, le programme associe le prêt au badge de démonstration et affiche **Kit emprunté**.
3. Au retour, l’étudiant présente le même badge et dépose la boîte sur le plateau. Une charge stable, distincte du niveau à vide, permet de détecter le dépôt et de remettre le casier à l’état **Disponible**.
4. Si le signal de pression est ambigu, le programme conserve l’état du prêt et demande de repositionner la boîte sur le plateau.

L’intégration du scénario complet et la tenue du journal local sont prévues après les essais des composants. Le capteur indique la présence de la boîte lorsque les mesures sont suffisamment distinctes.

## Diagramme fonctionnel

```mermaid
flowchart LR
    R["Badge RFID · SPI"] --> N["Nano ESP32 · état du prêt"]
    P["Pression du plateau · A0"] --> N
    M["Molette de luminosité · A1"] --> N
    N --> O["OLED · instructions et état"]
    N --> L["DEL intégrée · luminosité PWM"]
```

## Matériel et câblage prévu

Arduino Nano ESP32 alimenté par USB, plaque d’essai, fils Dupont, un casier et un plateau rigide. Les modules partagent le **3V3** et la masse.

| Composant | Fonction | Broches du Nano |
| --- | --- | --- |
| RC522 et badge de démo | Entrée numérique SPI. Lit l’identifiant du badge. | `SDA/CS → D10`, `SCK → D13`, `MOSI → D11`, `MISO → D12`, `RST → D9`, `3.3V → 3V3`, `GND → GND` |
| Capteur de pression KS0309 | Entrée analogique. Mesure la pression appliquée sous la boîte. | `S → A0` (GPIO 1), `V → 3V3`, `G → GND` |
| Potentiomètre rotatif Keyestudio | Entrée analogique. Règle la luminosité. | `S → A1` (GPIO 2), `V → 3V3`, `G → GND` |
| Écran OLED I²C 128 × 32 | Sortie numérique. Affiche les instructions, le badge de démo et l’état du casier. | `SDA → A4`, `SCK/SCL → A5`, `VCC → 3V3`, `GND → GND` |
| DEL intégrée au Nano | Sortie analogique simulée par PWM. La durée d’allumage varie avec la molette. | GPIO 45, déjà câblé sur la carte |

La surface d’appui doit transmettre le poids au centre de la pastille du capteur. Le lecteur RFID, l’écran et la molette restent accessibles depuis la façade. Le RC522 est le **composant nouveau**. Il utilise le bus SPI et permet de lire l’UID d’un badge de démonstration.

## Plan de travail

| Étape | Résultat attendu |
| --- | --- |
| Prototype des entrées et sorties | Lire un badge, observer la variation ADC quand on appuie sur le capteur, envoyer un message à l’OLED et faire varier la luminosité avec la molette. |
| Montage et étalonnage | Mesurer le plateau à vide et avec la boîte posée. Confirmer que la différence est reproductible avant d’établir le seuil. |
| Intégration et démonstration | Enchaîner emprunt et retour dans un seul casier, afficher les états et consigner les opérations validées. |

## Sources et aide utilisée

[Catalogue du cours](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn) · [Brochage du Nano ESP32](https://docs.arduino.cc/resources/pinouts/ABX00083-full-pinout.pdf) · [Pression KS0309](https://docs.keyestudio.com/projects/KS0309/en/latest/docs/KS0309.html) · [Potentiomètre Keyestudio](https://docs.keyestudio.com/projects/KS0014/en/latest/docs/KS0014.html) · [Fiche NXP du MFRC522](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf) · [Chapitre sur la PWM](https://cegepmv.github.io/420-314/6-analogout/index.html)

ChatGPT a aidé à structurer le plan, à vérifier les fiches techniques et à adapter le code. Adam réalise les branchements, les essais et la démonstration.
