# Comptoir de prêt intelligent

**420-314 · Livrable 1 · Choix et plan de projet · Automne 2026**

[Plan en PDF](Livrable_1_Comptoir_de_pret.pdf) · [Dépôt GitHub de l’équipe](https://github.com/asdfghjkjhgfdsaASDFGHJ/cible8-420-314)

## Problème et fonction

Dans une armoire de prêt, on veut savoir quels kits sont disponibles et si une boîte rapportée correspond au casier et au contenu attendus. Une personne doit normalement vérifier le retour avant d’indiquer que le kit est de nouveau disponible. Le projet est une station autonome à deux casiers qui associe chaque prêt à un badge et vérifie le retour à l’aide de la position et de la charge de la boîte.

Un casier peut contenir un kit de DEL et l’autre un kit de capteurs. Un lecteur RFID identifie le badge de démonstration. Dans chaque casier, une fourche optique détecte que la boîte est insérée jusqu’au fond et un capteur de pression vérifie que sa charge correspond à la référence enregistrée pour ce kit. Les casiers restent fixes. L’écran et les DEL guident la personne pendant le prêt et le retour. La station consigne les transactions validées dans un journal local.

## Scénario de démonstration

Pour cette démo, préparer un kit complet dans le casier A et laisser le casier B vide.

1. L’étudiant choisit le casier A avec le bouton, présente son badge et retire le kit. L’écran affiche **A EMPRUNTÉ** lorsque le retrait est détecté.
2. Il présente de nouveau son badge et place la boîte dans le casier B. L’écran affiche **MAUVAIS CASIER** et conserve le prêt en cours.
3. Il place la boîte presque vide dans le casier A. L’écran affiche **KIT À VÉRIFIER** et la DEL de confirmation reste éteinte.
4. Il remet le kit complet dans le casier A. L’écran affiche **RETOUR CONFIRMÉ**, la DEL simple s’allume et le journal enregistre le retour. Le kit redevient disponible.

## Diagramme fonctionnel

```mermaid
flowchart LR
    A["Charge analogique · capteurs A0 et A1"] --> N["Nano ESP32 · états, seuils et journal local"]
    B["Position numérique · fourches optiques D2 et D6"] --> N
    R["Badge de démo en SPI · choix par bouton D4"] --> N
    N --> O["OLED I²C · casier, état et instructions"]
    N --> P["DEL RGB PWM D5 · proximité de la charge attendue"]
    N --> D["DEL simple D3 · transaction validée"]
```

## Fonctionnement prévu

| Mode | Décision du programme |
| --- | --- |
| **Inventaire** | Affiche les casiers disponibles et les prêts actifs. Le bouton permet de sélectionner un casier. |
| **Emprunt** | Le badge ouvre une fenêtre de 15 secondes. Le retrait est confirmé lorsque la boîte quitte la fourche et que la charge revient près de la valeur à vide. Le journal associe le casier au badge. |
| **Retour** | Le badge retrouve le casier du prêt. La boîte doit être détectée dans ce casier et sa charge doit rester dans la plage attendue pendant 500 ms. Une erreur affiche la correction à apporter. |

Pour chaque casier, on étalonne la valeur ADC à vide et celle du kit complet. Le seuil initial est une tolérance de **±20 %** sur l’écart par rapport à la tare. La valeur est lue toutes les **20 ms** et filtrée avec une moyenne glissante. La DEL rouge en PWM devient plus lumineuse quand la charge se rapproche de la référence. La DEL simple est déclenchée par la validation d’une transaction. L’écran donne à la fois des instructions et l’état du casier.

Le code utilise `ticks_ms()` et `ticks_diff()` pour la stabilisation et le délai de session. Si le délai expire ou si les capteurs se contredisent, la demande se ferme et le prêt reste dans son état précédent. Le journal local conserve le badge de démo, le casier et l’opération. Il sert à reconstruire les prêts actifs au démarrage. La présentation utilisera des identifiants fictifs de badges.

## Matériel et attribution préliminaire des broches

Arduino Nano ESP32 (ABX00083) alimenté par USB. Les modules partagent la masse et le **3V3** du Nano. Les noms de broches sont ceux imprimés sur la carte et les GPIO sont ceux à utiliser dans MicroPython.

| Composant | Quantité et rôle | Broches du Nano | Catalogue |
| --- | --- | --- | --- |
| Lecteur RFID **MFRC522** et badge(s) de démo | 1 lecteur pour reconnaître l’UID d’un badge | `SCK → D13` (48), `MOSI → D11` (38), `MISO → D12` (47), `SDA/CS → D10` (21), `RST → D9` (18), `3.3V → 3V3`, `GND → GND` | [5 lecteurs affichés](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn/viwyyfIQ7yNphuPKA/recNuE2Jmxw9EH6eI) |
| Capteur de pression **KS0309** | 2, un par plateau pour lire la charge analogique | `S A → A0` (1), `S B → A1` (2), `V → 3V3`, `G → GND` | [28 affichés](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn/viwyyfIQ7yNphuPKA/recXQxCsug2dQOhQH) |
| Fourche optique **KS0009** | 2, une par casier pour détecter la languette de la boîte | `S A → D2` (5), `S B → D6` (9), `V → 3V3`, `G → GND` | [63 affichées](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn/viwyyfIQ7yNphuPKA/recST6hw674en9USx) |
| Écran **OLED SSD1306**, 128 × 32 | 1 afficheur pour les instructions et la disponibilité | `SDA → A4` (11), `SCK/SCL → A5` (12), `VCC → 3V3`, `GND → GND` | [25 affichés](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn/viwyyfIQ7yNphuPKA/recP4oKu47ppvbxEO) |
| DEL RGB, canal rouge | 1, rétroaction graduelle en PWM | `R → D5` (8), `V → 3V3`, `G` et `B` libres | Déjà disponible |
| DEL simple | 1, confirmation numérique ON/OFF | `S → D3` (6), `V → 3V3`, `G → GND` | Déjà disponible |
| Bouton jaune | 1, choix du casier | `S → D4` (7), `V → 3V3`, `G → GND` | Déjà disponible |

La maquette comporte deux casiers étiquetés A et B, deux petites boîtes de kits, un plateau d’appui sous chaque boîte et une languette qui entre dans la fourche optique à l’insertion complète. Les fils sont fixés derrière la façade. Le lecteur de badge, l’écran, le bouton et les DEL restent accessibles. Chaque kit de démonstration restera dans la plage de charge du module KS0309.

### Composant nouveau

Le lecteur **MFRC522** est le composant nouveau principal. Son intégration demande de configurer le bus SPI, lire l’UID d’un badge, l’associer à un identifiant de démo et éviter les lectures répétées d’un badge tenu devant le lecteur. L’afficheur utilise le bus I²C sur d’autres broches. [Fiche NXP du MFRC522](https://www.nxp.com/docs/en/data-sheet/MFRC522.pdf) · [Chapitre I²C du cours](https://cegepmv.github.io/420-314/9-i2c/index.html) · [Fiche de l’OLED](https://www.pcboard.ca/bw/oled-128x32)

## Répartition initiale et essais

| Membre | Travail initial | Validation |
| --- | --- | --- |
| Adam Khalfane | Construire les casiers, brancher les capteurs et les DEL, étalonner la charge à vide et avec les kits. | Montrer que l’ADC varie, que la position donne deux états, que la PWM varie et que la DEL numérique s’allume et s’éteint. |
| Membre 2 de l’équipe | Brancher le lecteur RFID et l’écran, programmer les modes et le journal. | Lire un badge de démo, afficher l’inventaire et vérifier le journal d’emprunt et de retour. |
| Ensemble | Intégrer le matériel et tester le scénario de bout en bout. | Démontrer un prêt et trois retours successifs, dans le mauvais casier, avec une boîte incomplète et avec le kit complet. |

Chaque membre fait un commit de sa contribution et le pousse dans le dépôt GitHub de l’équipe. Après les essais séparés du matériel, l’équipe intègre un casier puis le second, et termine par la validation de la démo et du journal.

## Sources et aide utilisée

[Catalogue du cours](https://airtable.com/app1DhJbke7rmcxYz/shrb71ct8A6K8DiNG/tblfFzkF6xNzl8Wbn) · [Brochage Arduino](https://docs.arduino.cc/resources/pinouts/ABX00083-full-pinout.pdf) · [Pression KS0309](https://docs.keyestudio.com/projects/KS0309/en/latest/docs/KS0309.html) · [Fourche optique KS0009](https://docs.keyestudio.com/projects/KS0009/en/latest/docs/KS0009.html)

ChatGPT a aidé à structurer le plan et à vérifier les fiches. Les seuils et la reconnaissance des badges seront testés sur le montage par l’équipe.
