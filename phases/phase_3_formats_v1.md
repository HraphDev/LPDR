# Formats et classes — V1 et extension V2 approuvée

Décision de l'équipe consignée le 17 décembre 2026 : V1 limitée au format civil courant à une ligne. La confirmation donnée pour l'exemple canonique `27483أ49` et le mapping candidat est appliquée aux configs et au notebook d'annotation.

## Ajout de la lettre ط (2026-12-21)

Décision de l’équipe du 21 décembre 2026 : ajout d’**une seule classe** `t`, affichée `ط`. Sa forme latine `T` (plaques bilingues) en est un alias de saisie, comme `W`/`w`. Le format civil V2 accepte désormais `t` comme lettre : motif `^[0-9]{2,5}(?:a|b|j|d|h|waw|w|t)[0-9]{1,2}$`. Le label rectangle `t` est ajouté aux tâches CVAT 1, 2, 3, 5, 6, 7 et 8 par le [notebook 171](../notebooks/171_add_ta_label.ipynb), sans aucune modification des annotations. Le SVM actuel n’a encore aucun exemple de `ط` : cette lettre ne sera reconnue qu’après annotation (9 plaques train repérées dans la tâche 5) et réentraînement. Le même jour, les majuscules latines `A`, `B`, `J`, `D` et `H` sont ajoutées comme alias de saisie des classes existantes `أ`, `ب`, `ج`, `د`, `ه`, sans nouvelle classe ni nouveau label CVAT. `و` n’a pas d’alias latin, car `W` désigne déjà une autre classe. La convention pour les autres lettres bilingues empilées et les plaques à deux lignes reste à décider.

## Extension V2 en vigueur

Accord explicite de l’équipe pendant la revue des crops : accepter **2 à 5 chiffres** avant la lettre déjà approuvée, puis **1–2 chiffres** de province, sur **une ligne**, en ordre spatial gauche→droite. Le total est de 4 à 8 caractères. Aucun numéro à un chiffre ni à six chiffres, format ancien, carré, WW ou M n’est ajouté. Cette extension provient des exemples observés et de la décision de l’équipe; elle ne constitue pas une description exhaustive des immatriculations marocaines.

Le fichier `configs/plate_formats.yaml` version 2 fait foi. Le mapping des glyphes reste identique. La section suivante conserve la décision V1 antérieure comme historique. Les métriques et limites actuelles sont dans `phase_status.md`; les chiffres anciens ci-dessous ne décrivent pas le dernier candidat.

## Format V1 historique

- Structure visuelle : cinq chiffres, une lettre, puis un ou deux chiffres de province.
- Lettre acceptée : `أ`, `ب`, `ج`, `د`, `ه`, `و` ou le `W` latin.
- Nombre de caractères : 7 ou 8.
- Nombre de lignes : 1.
- Ordre canonique : de gauche à droite dans l'image, comme l'exemple approuvé `27483أ49`.
- Formats anciens, plaques carrées/multilignes, `WW`, `M`, `p`, `fx` et `far` sont hors périmètre V1.

La structure des cinq chiffres, de la lettre et du code de province de longueur 1–2 est décrite dans l'article MoroccoAI. La table de translittération de la compétition documente les correspondances `a↔أ`, `b↔ب`, `j↔ج`, `d↔د`, `h↔ه`, `waw↔و` et `w↔W`. L'équipe a explicitement approuvé ces glyphes pour ce périmètre. Les cas que la compétition mentionne en plus restent exclus de la V1.

## Codes internes de classes

| Code SVM | Glyphe affiché | Alias acceptés dans les annotations |
|---|---|---|
| `0`–`9` | `0`–`9` | Identiques au code |
| `a` | `أ` | `a` |
| `b` | `ب` | `b` |
| `j` | `ج` | `j` |
| `d` | `د` | `d` |
| `h` | `ه` | `h` |
| `waw` | `و` | `waw` |
| `w` | `W` | `w`, `W` |

Le fichier [`../configs/character_classes.yaml`](../configs/character_classes.yaml) fait foi pour la conversion des transcriptions visibles vers les labels internes du SVM. Le fichier [`../configs/plate_formats.yaml`](../configs/plate_formats.yaml) fait foi pour la validation de séquence.

Le notebook `08_data_gap_resolution.ipynb` enregistre les glyphes visibles et leur rangée. `01_dataset_exploration.ipynb` convertit ensuite ces tokens en codes internes; il ne produit un label caractère que si le nombre de segments correspond, chaque glyphe est connu et la séquence satisfait le format V1. Les crops sont exclus du split test pendant la préparation.

## Limite des données

Cette validation règle la convention V1, mais aucune archive OCR officielle UM6P/MoroccoAI n'a pu être installée. Une première annotation visuelle locale porte sur 26 plaques train et 27 validation; après alignement strict, le manifeste contient 152 caractères train (20 plaques) et 146 caractères val (19 plaques), sans aucun exemple test ouvert. Les annotations restent dans les fichiers locaux ignorés par Git. Plusieurs transcriptions validées ne s'alignent pas au nombre de segments et restent en revue.

Le SVM HOG issu de ces plaques reste un **candidat expérimental**. La validation par plaque mesure 50,4 % d'accuracy caractère et 1/17 exact match; le seuil demandé à 95 % de précision n'est pas atteint. Le modèle n'est donc pas chargé par l'API. Les classes `ج` et `و` sont présentes en validation, mais absentes du train; les autres lettres rares et le mapping graphique méritent une revue supplémentaire.

Sources consultées : [article MoroccoAI, arXiv:2207.10777](https://arxiv.org/abs/2207.10777) et [page officielle du challenge MoroccoAI](https://www.kaggle.com/competitions/moroccoai-data-challenge-edition-001/data). L'article UM6P confirme l'existence de 17 classes OCR et de plaques rectangulaires et carrées, mais ne suffit pas à établir tous les glyphes ou leurs variantes : [Alahyane et al., arXiv:2104.08244](https://arxiv.org/abs/2104.08244).
