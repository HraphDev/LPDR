# Bilan mesuré M-ALPR

## État courant — lot 15, treillis de candidats et causes des incertains restants (notebooks 157–167)

Relevé CVAT relu par le [notebook 167](notebooks/167_batch15_verified_summary.ipynb) : **149 `uncertain`, 1 094 `assistant_pending` et 5 `human_checked` préservés** sur les 1 248 crops train de la tâche 5. Le lot 15 publie **3 plaques / 22 rectangles** (f191, f378, f730 ; une transcription nouvelle, f730 `4|2|7|8|و|1`), dont 2 en quarantaine (autre vue train). **L’objectif de 50 incertains n’est pas atteint et ne peut pas l’être sans décision d’équipe ni relecture humaine** (voir le plancher ci-dessous). Aucun `human_checked` n’a été écrit, aucune image test n’a été ouverte, les CSV partagés et les splits gardent leurs empreintes.

Méthode du lot 15 : les 91 incertains lisibles en principe (152 − 53 hors V1 − 8 versions réparées) ont été relus sur des planches de lecture (164), puis les candidates ont été agrandies sur la capture source train (x1 à x21, bicubique + CLAHE). Règles appliquées sans exception : `أ` seulement si la hamza est visible, `ب` seulement si le point inférieur est visible, aucun chiffre masqué, fantôme ou délavé. Le texte lu est placé sur les candidats OpenCV par alignement forcé (`LatticeDecoder.align`, 165), chaque rectangle est contrôlé sur une planche de glyphes, puis les décisions sont figées par SHA-256 et publiées par la synchronisation gardée des lots précédents (166). f349 (`22759|أ|72` lisible) a été retirée : « 7 » et « 2 » restent fusionnés dans l’image préparée.

| Cas encore `uncertain` (tâche 5) | Nombre | Suite nécessaire |
|---|---:|---|
| Hors V1 : lettre bilingue empilée | 15 | Décision d’équipe sur le format |
| Hors V1 : lettre `ط` absente des classes | 9 | Décision d’équipe sur les classes |
| Hors V1 : deux lignes ou plaque carrée | 8 | Décision d’équipe sur le format |
| Hors V1 : glyphe de lettre non confirmé | 8 | Relecture humaine |
| Hors V1 : autre disposition ou marqueur | 5 | Décision d’équipe |
| Hors V1 : qualité illisible | 8 | Autre capture |
| Version réparée en attente (tâches 6/7, `import_allowed: false`) | 8 | Relecture puis import par le coordinateur |
| Flou ou résolution insuffisante | 52 | Autre capture ou abandon |
| Glyphe ou géométrie ambigus (point/hamza invisible, chiffre masqué, texte contradictoire…) | 36 | Relecture humaine |
| **Total** | **149** | |

Le **plancher sans décision d’équipe est de 61** (53 hors V1 + 8 originaux à version réparée), déjà au-dessus de 50. La cause de chaque frame, avec son lien CVAT, est dans `data/review/parallel_train_v1/batch15_v2/remaining_review.csv` et `round_summary.json` ; les causes de lecture sont figées dans `manual_decisions.json`.

**Relecture humaine préparée (notebooks 168–169).** [CVAT tâche 8](http://localhost:8082/tasks/8/jobs/27) contient les **44 cas à trancher par un humain** : 36 ambigus et 8 glyphes de lettre non confirmés. Ce sont les mêmes pixels que la tâche 5. Chaque frame porte le texte actuel, l’état `uncertain`, un attribut `review_note` avec la cause du doute et une image de contexte (capture source agrandie + CLAHE). Le relecteur corrige le texte et les rectangles, puis choisit lui-même `human_checked` ou laisse `uncertain`. Le notebook 169 reporte ensuite vers la tâche 5 **uniquement** les frames passées en `human_checked` par le relecteur, au format V1, avec un rectangle par caractère et une frame de la tâche 5 inchangée. Il tourne à blanc par défaut ; l’écriture exige `MALPR_HUMAN_REVIEW_APPLY=1`. Essai à blanc : 0 frame prête, 44 sans décision. Les 8 versions réparées se relisent dans les tâches 6 et 7. Les 60 cas flous sont proposés à l’exclusion, et 37 cas attendent une décision sur les règles. L’index complet est dans `data/review/parallel_train_v1/human_review_v1/review_index.csv`.

**Ordre de saisie droite-à-gauche (notebook 170).** Dans CVAT, une lettre arabe tapée dans le champ texte déplace la fin de la transcription (ex. `9|2|1|2|0|0|4|ب` au lieu de `9|2|1|2|0|ب|4|0`). Le relecteur a autorisé le 2026-12-21 une remise en ordre mécanique de ses propres saisies : le nouveau texte est la suite des classes de **ses** rectangles, de gauche à droite. Elle ne s’applique que si le texte actuel est hors V1 et contient exactement les mêmes caractères. L’état `human_checked` et les rectangles ne changent pas. Le notebook tourne à blanc par défaut ; l’écriture exige `MALPR_TEXT_ORDER_FIX_APPLY=1`. Tout autre écart est signalé au relecteur sans modification.

**Classe ط ajoutée (2026-12-21, décision d’équipe).** Il y a une seule classe `t` affichée `ط` ; `T` est accepté à la saisie. Elle est autorisée comme lettre du format V2 et le label `t` est ajouté dans les tâches CVAT 1–3 et 5–8. Les 9 plaques train « lettre ط » de l’inventaire hors V1 peuvent maintenant être annotées dans la tâche 5. Voir [la décision](phases/phase_3_formats_v1.md).

**Résultat de la relecture humaine (2026-12-21).** Le relecteur a validé 18 plaques dans la tâche 8 et 2 directement dans la tâche 5 (f24, f65). Avec son accord, le notebook 170 a remis dans l’ordre 7 textes saisis de droite à gauche. Le notebook 169 a ensuite reporté **12 décisions `human_checked`** vers la tâche 5 : f203, f229, f442, f651, f672, f692, f891 (ط), f1037, f1113, f1133, f1178, f1197. f672 et f1113 sont en quarantaine (autre vue train). La tâche 5 compte maintenant **135 `uncertain`, 1 094 `assistant_pending` et 19 `human_checked`**. Seules les 14 frames concernées ont changé. Restent à corriger par le relecteur : rectangles en double (f302, f349, f598), un rectangle pivoté (f130) et la classe du 2e rectangle de f24 (`0` au lieu de `2`). Après ces corrections, une nouvelle exécution des notebooks 170 et 169 ajoutera ces plaques.

**SVM en treillis — résultats mesurés (notebooks 160 et 172, 2026-12-21).** Modèle expérimental `models/recognition/svm_lattice_experimental.joblib` (sha `e441c82e…`), 16 classes (sans `ج`, `W`, `ط` faute d’exemples), C = 3, gamma = 0,01, 36 046 exemples dont 5 507 négatifs difficiles. Seuil **figé sur le train seul** par la règle déclarée à l’avance (borne de Wilson ≥ 0,95 en validation croisée par groupes) : bonus 2,5, confiance `min_character_odds`, **seuil 0,83** (`configs/recognition_lattice_frozen.yaml`, sha `6d4514ba…`). Aucun réglage sur val/calibration ; test non lu.

| Mesure | Train hors pli (1 066 plaques) | Val relue humainement (27) | Calibration assistant (21) |
|---|---:|---:|---:|
| Lecture exacte, sans seuil | 50,4 % | 63,0 % | 33,3 % |
| Nombre de caractères correct | — | 81,5 % | 42,9 % |
| Segmentation exacte (IoU ≥ 0,5) | 37,4 % | — | — |
| Exactitude caractère, longueur correcte | 93,1 % | 95,9 % | 97,1 % |
| Couverture au seuil 0,83 | 8,2 % | 18,5 % (5) | 9,5 % (2) |
| Précision au seuil | 100 % (87/87, Wilson 0,958) | 100 % (5/5, Wilson 0,57) | 100 % (2/2) |
| Temps médian par plaque | — | 0,75 s | 1,49 s |

**L’objectif 80 % de couverture à 95 % de précision n’est pas atteint.** Hors pli, la précision brute atteint 95,5 % à 14,7 % de couverture. Les erreurs viennent surtout de la **segmentation** : 85,7 % des plaques ont tous leurs caractères parmi les candidats, mais le treillis ajoute ou omet des caractères (hors pli : 181 erreurs à +1 caractère, 175 à −1 à −4, contre 157 erreurs à longueur correcte). Séparateurs, bord ou vis lus comme `1`, chiffre de province en trop. Les confusions de classe sont secondaires (4→1, 0→7, أ↔ب). Le modèle reste expérimental, non promu ; les 27 plaques val ont déjà servi à d’anciens modèles, et la calibration repose sur des lectures de l’assistant.

**Import (notebook 42, 2026-12-21).** 14 plaques `human_checked` ont été importées dans les CSV d’entraînement (+105 caractères ; sauvegarde `import_backups/22ce84be…`). 5 sont refusées : 2 en quarantaine, f24 (classe de rectangle), f1216 (rotation), f1230 (sans rectangles). Splits inchangés. Le jeu expérimental 157 (1 066 plaques) n’inclut pas encore ces 14 plaques ni la classe `ط`.

**Essai v2 — négatifs structurels (notebooks 174–175, 2026-12-21), abandonné.** Jeu v2 (notebook 174) : 1 082 plaques train dont les 14 plaques importées ; la plaque `ط` (1 exemple) est exclue de la validation croisée. Changement déclaré avant l’exécution : en plus des négatifs aléatoires, jusqu’à 25 candidats `reject` par plaque visant les erreurs de segmentation de v1 — traits fins et hauts hors caractère (séparateurs, bord, vis) et unions de deux chiffres (`structural_negatives` dans `ml/recognition/lattice_training.py`, test associé). C = 3 et gamma = 0,01 repris de v1. Les 5 plis ont demandé environ 4 h 50 de calcul chacun (≈ 49 650 exemples par pli, contre ≈ 29 000 en v1). Résultats hors pli sur train, même protocole et même règle de seuil : lecture exacte **49,4 %** (v1 : 50,4 %), segmentation exacte **37,1 %** (37,4 %), exactitude caractère à longueur correcte 92,0 % (93,1 %), couverture admissible **6,9 %** à 100 % de précision (75/75, Wilson 0,951 ; v1 : 8,2 %), retenue avec bonus 3,0, confiance `min_probability_and_unexplained`, seuil 0,72. Erreurs à +1 caractère : 191 (v1 : 181) ; à −4 : 11 (28). **Aucun gain : les négatifs structurels ne corrigent pas les insertions.** Observation : avec un bonus de 1,0 à 1,5, la lecture exacte hors pli monte à 54,3 %, mais sans couverture admissible ; le treillis favorise trop les caractères supplémentaires. Le modèle final v2 n’a pas été terminé (arrêt à la demande du relecteur) ; ni `configs/recognition_lattice_frozen_v2.yaml` ni les poids v2 n’existent, et v2 n’a pas été évalué sur val ni calibration. **Le modèle de référence reste v1** (`configs/recognition_lattice_frozen.yaml`). Pistes mesurables pour la suite : réglage du bonus de caractère dans le décodeur, segmenteur de candidats, et entraînement plus rapide (`cache_size` libsvm, première passe sans calibration de probabilité).

**Application basculée sur le SVM en treillis v1 (2026-12-21, à la demande du relecteur).** `configs/recognition.yaml` est désormais une copie à l’identique de `configs/recognition_lattice_frozen.yaml` (décodage `lattice`, confiance `min_character_odds`, seuil 0,83, bonus 2,5) et `configs/backend.yaml` charge `models/recognition/svm_lattice_experimental.joblib` (sha `e441c82e…`). L’ancienne configuration par segments est conservée dans `configs/recognition_segments_previous.yaml` (les tests du mode segments l’utilisent) ; ancien poids : `models/recognition/svm.joblib`. Vérification : `build_pipeline()` charge le treillis et redonne **les mêmes lectures que le notebook 172 sur les 27 plaques val** (statut et confiance) ; un test garantit que la configuration de l’application reste identique au gel v1. Le modèle reste **expérimental, non certifié** : environ 8 à 18 % des plaques sont lues avec confiance, les autres sortent en `low_confidence` pour relecture humaine.

**Segmentation PyTorch (MPS) + SVM v1 inchangé — notebooks 177–180 (2026-12-21).** Décision d’équipe du 2026-12-21 : PyTorch est autorisé **pour la segmentation seulement** ; le SVM HOG v1 reste le seul classifieur de caractères (test d’architecture : `torch` n’est importé que dans `ml/detection/`, `ml/segmentation/` et `src/pipeline/box_scorer.py`).

- *Diagnostic (177, hors pli train).* Les erreurs v1 sont surtout un **mauvais choix de boîte** : 1 328 boîtes ajoutées (lues `a` ou `1`, surtout entre deux caractères, 463 minces) et 1 535 caractères omis, dont 1 220 avaient pourtant un candidat. Borne « oracle » (ne garder que les candidats qui recouvrent un vrai caractère) : lecture exacte 63,2 % avec le même SVM.
- *Note de boîte (178).* Petit réseau convolutif (`ml/segmentation/box_scorer.py`) : fenêtre de contexte + masque de la boîte → « vrai caractère ou non », sans jamais dire lequel. Mêmes 5 plis par groupes que le notebook 160, sur MPS (≈ 8 min par pli). AUC hors pli 0,996. Les probabilités SVM hors pli sont pondérées par la note (caractères × s², `reject` complète à 1). Choix par la règle déclarée (grille de 60 combinaisons, hors pli) : puissance 2, bonus 3,0, confiance `min_probability_and_unexplained`, seuil 0,38.
- *Gel (179).* Réseau final sur tout train (`models/segmentation/box_scorer_v1.pt`, sha `051de8c0…`), configuration `configs/recognition_boxscore_frozen.yaml` (sha `51bb8241…`) figée avant toute lecture de val ou calibration.

| Mesure | v1 seul | v1 + note de boîte |
|---|---:|---:|
| Train hors pli (1 066) — lecture exacte | 50,4 % | **67,2 %** |
| Train hors pli — segmentation exacte | 37,4 % | **56,5 %** |
| Train hors pli — couverture (Wilson ≥ 0,95) | 8,2 % | **45,0 %** (466/480 justes, 97,1 %) |
| Val relue humainement (27) — lecture exacte | 63,0 % | 74,1 % |
| Val (27) — couverture / précision au seuil | 18,5 % / 100 % (5/5) | **66,7 % / 88,9 %** (16/18) |
| Calibration assistant (21) — lecture exacte | 33,3 % | 71,4 % |
| Calibration (21) — couverture / précision au seuil | 9,5 % / 100 % (2/2) | **52,4 % / 100 %** (11/11) |
| Union (48) — couverture / précision / Wilson | 14,6 % / 100 % / 0,65 | **60,4 % / 93,1 % / 0,78** |

Hors train, la précision au seuil (93,1 % sur 48 plaques, 27/29) reste **sous l’objectif de 95 %** et l’intervalle est large ; deux lectures fausses acceptées en val : un chiffre de tête omis (68418b1 lu 8418b1, confiance 0,68) et un 3 lu 5. **L’objectif 80 % / 95 % n’est pas atteint.** Limites mesurées : 151 plaques train sans lecture (pour 91 d’entre elles, un caractère n’a aucun candidat OpenCV) et un plafond d’environ 71 % de couverture (67 % exact / 0,95) tant que le SVM v1 est gardé. Le treillis v1 seul reste la configuration de l’application tant que l’équipe n’a pas choisi de l’activer. Temps médian 0,9 à 1,7 s par plaque. Test non lu.

**Application basculée sur SVM v1 + note de segmentation PyTorch (2026-12-21, à la demande du relecteur).** `configs/recognition.yaml` est maintenant une copie à l’identique de `configs/recognition_boxscore_frozen.yaml` ; le SVM chargé reste v1 (`configs/backend.yaml`). Vérification : `build_pipeline()` redonne **les mêmes lectures que le notebook 180 sur les 48 plaques val et calibration** (statut et confiance). Retour à v1 seul : recopier `configs/recognition_lattice_frozen.yaml`. Un test garantit que la configuration de l’application reste identique au gel et que le SVM reste v1. Expérimental, non certifié : précision mesurée hors train 93 % (27/29), sous l’objectif de 95 %.

**Décision du relecteur (2026-12-21) sur les lectures `assistant_pending`.** Après contrôle par sondage, le relecteur juge la plupart des annotations `assistant_pending` correctes et demande de les considérer comme justes pour l’entraînement et la calibration, sans relecture supplémentaire. Les états CVAT ne changent pas (aucun `human_checked` automatique) ; les cas `uncertain` restent exclus. Les mesures sur ces lots sont désormais rapportées comme « vérité acceptée par sondage du relecteur ».

**EasyOCR, sans entraînement, comme second lecteur — notebook 181 (2026-12-21).** Décision d’équipe : EasyOCR 1.7.2 (Apache License 2.0 d’après les métadonnées du paquet ; groupe uv `ocr`) testé comme **second lecteur seulement** ; modèles pré-entraînés `ar` + `en` téléchargés une fois dans `models/easyocr/` (hors Git, `arabic.pth` sha `2a9afd42…`, `craft_mlt_25k.pth` sha `4a5efbfb…`), téléchargement ensuite désactivé ; import confiné à `ml/ocr/` (test d’architecture). EasyOCR n’a jamais vu nos plaques : mesure sur les 1 066 plaques train, lecteur principal hors pli (SVM v1 + note de boîte). Deux usages : plaque entière (champs remis dans l’ordre gauche → droite, séparateurs lus `ا` retirés) et relecture par champ des régions du lecteur principal.

| EasyOCR seul (train, 1 066) | Plaque entière | Par champ |
|---|---:|---:|
| Lecture exacte | 9,6 % | 21,7 % |
| Série exacte / lettre / province | 18,7 % / 41,4 % / 16,8 % | 28,1 % / 55,6 % / 38,7 % |

| Règle d’acceptation (par champ) | Couverture | Précision | Wilson |
|---|---:|---:|---:|
| R0 lecteur principal seul (seuil 0,38) | 45,0 % | 97,1 % | 0,952 |
| R1 R0 et accord EasyOCR | 15,6 % | 100 % (166/166) | 0,977 |
| R2 R0 ou accord EasyOCR | **49,5 %** | 97,4 % (514/528) | 0,956 |
| R3 accord seul | 20,1 % | 100 % (214/214) | 0,982 |

**Résultat :** EasyOCR pré-entraîné lit mal les plaques marocaines (chiffres petits, lettre isolée, séparateurs) ; il n’est presque jamais d’accord à tort (aucun accord faux sur 214), mais il n’ajoute que **+4,5 points** de couverture (R2). Il n’est pas activé dans l’application (gain faible, environ 0,4 s de plus par plaque). L’accord parfait de deux lecteurs indépendants confirme en revanche l’intérêt d’un second lecteur **entraîné sur nos plaques** (CRNN), qui demanderait une nouvelle décision d’équipe.

**Second lecteur CRNN (PyTorch, MPS) — notebooks 182–189 (2026-12-21/22).** Décision d’équipe du 2026-12-21 : un CRNN (CNN + BiLSTM + CTC, `ml/ocr/crnn.py`) entraîné sur nos plaques train sert de **second lecteur** ; le lecteur principal reste SVM v1 + note de boîte. Le CRNN lit la plaque préparée entière, sans SVM ni boîtes. Mesures hors pli avec les mêmes 5 plis par groupes que les notebooks 160 et 178 ; ~10 à 16 min par pli sur MPS.

| Train hors pli (1 066 plaques) | CRNN v1 (56 colonnes, nb 182) | **CRNN v2 large (112 colonnes, nb 185)** |
|---|---:|---:|
| CRNN seul, lecture exacte (SVM + note : 67,2 %) | 66,0 % | **72,5 %** |
| Accord des deux lecteurs / accords faux | 56,0 % / 9 | 58,4 % / 5 |
| Au moins un des deux juste | 78,0 % | 81,8 % |
| R3 accord seul — couverture / précision / Wilson | 56,0 % / 98,5 % / 0,972 | 58,4 % / 99,2 % / 0,981 |
| **R2 lecteur principal ≥ 0,38 ou accord** | 62,7 % / 96,6 % / 0,949 | **64,3 % / 97,4 % / 0,959** |

La sortie élargie corrige surtout les chiffres répétés omis (`64777` lu `6477`). R2 est la règle déclarée avant l’exécution qui maximise la couverture avec Wilson ≥ 0,95.

*Ensemble et correction de méthode.* La configuration figée au notebook 186 (`configs/recognition_dual_v2_frozen.yaml`) moyennait les probabilités des 5 modèles de pli ; sur val/calibration (187) l’ensemble perdait la lettre. Confirmé **sur train seulement** : chaque modèle lit 81 à 94 % de 300 plaques train, la moyenne 43 % (lettre perdue sur 124), le vote majoritaire 95,7 % — les modèles CTC placent leurs caractères sur des colonnes différentes. Correction de méthode sans paramètre réglé (notebook 188, `configs/recognition_dual_v3_frozen.yaml`) : **vote majoritaire, au moins 3 modèles sur 5 identiques**. Val et calibration avaient déjà été lus une fois avec la configuration 186 : la mesure 189 n’est plus totalement indépendante.

| Hors train (48 plaques) | SVM + note (180) | 2 lecteurs, CRNN v1 accord (184) | **2 lecteurs, CRNN v2 vote, R2 (189)** |
|---|---:|---:|---:|
| CRNN seul, lecture exacte | — | 68,8 % | **81,3 %** (val 85,2 %, calibration 76,2 %) |
| Couverture / précision | 60,4 % / 93,1 % | 64,6 % / 90,3 % | **77,1 % / 91,9 %** (34/37, Wilson 0,79) |
| R3 accord seul (descriptif) | — | 64,6 % / 90,3 % | 72,9 % / 94,3 % (33/35) |
| Val relue (27) — couverture / précision | 66,7 % / 88,9 % | 74,1 % / 85,0 % | 85,2 % / 87,0 % (20/23) |
| Calibration (21) — couverture / précision | 52,4 % / 100 % | 52,4 % / 100 % | 66,7 % / 100 % (14/14) |

Les 3 lectures fausses acceptées en val : `34564ج26` lu `د` par les deux lecteurs (**aucune plaque `ج`, `W` ou `ط` dans train** : erreur corrélée qu’aucun accord ne peut détecter), `47395د26` lu `47595` par les deux, et `68418ب1` lu `8418ب1` par le lecteur principal seul (confiance 0,68) alors que le CRNN lisait juste. **L’objectif 80 % / 95 % n’est pas démontré** : sur 48 plaques, 77 % de couverture à 92 % de précision, intervalle large. Pistes : plaques `ج`, `W`, `ط` dans train ; un jeu hors train relu plus grand (150 à 200 plaques) pour mesurer 95 % ; CRNN comme lecteur principal (décision d’équipe nécessaire). L’application reste sur SVM v1 + note de boîte. Test jamais lu.

**Application basculée sur les deux lecteurs (2026-12-22, à la demande du relecteur).** `configs/recognition.yaml` est une copie à l’identique de `configs/recognition_dual_v4_frozen.yaml` : lecteur principal SVM v1 + note de boîte, second lecteur ensemble de 5 CRNN v2 par vote (≥ 3 sur 5), **plaque acceptée seulement si les deux lecteurs donnent la même lecture** (règle R3, déclarée au notebook 182). Le relecteur a choisi R3 plutôt que R2 pour la précision, après lecture de val (notebook 189) ; aucun paramètre n’a été réglé. Mesures de référence : hors pli train 58,4 % de couverture à 99,2 % (Wilson 0,981) ; 48 plaques hors train 72,9 % à 94,3 % (33/35). Vérification : `build_pipeline()` accepte exactement les mêmes plaques que la règle d’accord du notebook 189 (48/48), 1,6 s médiane par plaque. Retour arrière : recopier `configs/recognition_boxscore_frozen.yaml` (SVM + note) ou `configs/recognition_lattice_frozen.yaml` (v1). Expérimental, non certifié ; les plaques `ج`, `W`, `ط` restent mal lues faute d’exemples dans train.

**Projet arrêté sur la configuration v4 (2026-12-22, décision de l'utilisateur).** `configs/recognition.yaml` = `configs/recognition_dual_v4_frozen.yaml` : SVM v1 + note de boîte, 5 CRNN v2 par vote, plaque acceptée seulement si les deux lecteurs donnent la même lecture. Résultat retenu, sur les 48 plaques hors train (27 val relues + 21 calibration) : **72,9 % de couverture, 94,3 % de précision (33/35)**. Aucun nouvel entraînement ; test jamais lu.

**Plaques à deux lignes (2026-12-22, décision d'équipe).** Deuxième essai, sans entraînement, seulement pour une plaque non lue : elle est coupée à la barre du milieu puis recollée en [ligne du bas | ligne du haut], et relue. La lecture n'est gardée que si SVM et CRNN sont d'accord (`src/pipeline/two_line.py`, bloc `two_line` de `configs/recognition.yaml`). Un premier déclenchement sur la seule forme du recadrage a été abandonné : il coupait 238 recadrages train/val sur 1 693, presque tous à une ligne. [Notebook 194](notebooks/194_two_line_plates.ipynb) : les 48 plaques hors train sont identiques (72,9 % / 94,3 %, 33/35). Une photo à deux lignes envoyée dans l'interface est lue `1148أ33`. Ce n'est validé que sur cet exemple : il faut une dizaine de vraies plaques à deux lignes, avec leur texte, pour le confirmer. Les plaques au modèle 2026 avec `MA` restent non lues.

**Troisième lecteur pré-entraîné, activé à la demande de l'utilisateur (2026-12-22, [notebook 195](notebooks/195_nuqta_third_reader.ipynb)).** `Nuqta-Arabic-OCR-0.8B` (Hugging Face, 1,8 Go, local, sans entraînement) relit seulement les plaques où SVM et CRNN ne sont pas d'accord. Règle N2 : la lecture complète du SVM ou du CRNN est gardée si chaque partie (série, lettre, province) est confirmée par un deuxième lecteur.

| Règle | Train hors pli (1 066) | 48 plaques hors train |
|---|---|---|
| Aujourd'hui (accord SVM + CRNN) | 58,3 % lues, 99,2 % justes | 72,9 % lues, 94,3 % justes (33/35) |
| N1 : texte entier identique | 61,6 % lues, 99,2 % justes | 79,2 % lues, 94,7 % justes (36/38) |
| N2 : confirmation par partie | 68,6 % lues, 98,5 % justes | 81,2 % lues, 94,9 % justes (37/39) |

N2 ajoute 6 lectures fausses sur 109 dans train hors pli. Les 48 plaques ont déjà servi plusieurs fois : résultat descriptif. Test jamais lu. Contrôle de l'application complète ([notebook 196](notebooks/196_nuqta_application_check.ipynb)) : 39/48 lues, 37 justes. Clip vidéo de 3 s : 107 s de traitement, contre 76 s sans Nuqta. La confiance affichée est celle du lecteur gardé (SVM ou CRNN), non recalibrée. Retour arrière : `third_reader.enabled: false` dans `configs/recognition.yaml`.

Travaux associés de cette reprise :

- **Coordinateur (notebook 42)** : prise en charge des versions de crops (`versioned_crop_sources`), une seule version importée par plaque, géométrie validée dans le repère du crop choisi, reçus portant `crop_version`, mode `MALPR_COORDINATOR_DRY_RUN=1` sans écriture. Essai à blanc sur CVAT : 5 frames approuvées, 3 prêtes, 2 refusées (rotation, compte boîtes/texte). L’import réel n’a pas été lancé.
- **Jeu expérimental (157)** : `data/processed/recognition_experimental_v1/plates.json`, 1 066 plaques train / 8 026 caractères / 754 groupes CV, annotations `assistant_pending` admises **à titre expérimental seulement** (décision d’équipe du 2026-12-20), quarantaines `heldout_text` exclues. Classes `ج` et `W` absentes.
- **Segmentation (158)** : la segmentation actuelle est exacte sur 10,6 % des plaques train ; le nouveau sur-segmenteur `CandidateSegmenter` contient la bonne boîte pour 95,7 % des caractères (82,9 % des plaques complètes).
- **Treillis (`src/pipeline/candidate_segmenter.py`, `src/pipeline/lattice_decoder.py`, `CandidateFeatureExtractor`)** : HOG + géométrie + SVM avec classe `reject`, décodage contraint par le format V2. Mode optionnel `recognition.decoding: lattice` ; le comportement par défaut est inchangé. Prototype sur une partie train tenue à l’écart (209 plaques, **pas une mesure de validation**) : 65,6 à 68,9 % de plaques exactes, environ 48 % de couverture à 95 % de précision, 1 à 2 s par plaque. **L’objectif 80 % / 95 % n’est pas atteint.** L’entraînement en CV groupée et le gel du seuil (160) puis l’évaluation sur un lot de validation figé avant exécution (161–163) restent à terminer ; aucun modèle n’est promu.
- **Inventaire hors V1 (159)** : 53 frames classées par cause, sans modifier aucune règle.

Vérifications : notebooks 164–167 exécutés ; `uv run pytest -q` → **`202 passed, 4 warnings`** (avertissements : dépréciation de `SVC(probability=True)`) ; ruff sans erreur sur les fichiers modifiés.

**Plaques 2026 avec « MA », à l'essai et activées (2026-12-22, [notebook 197](notebooks/197_ma_plate_bar_cut.ipynb)).** Sans entraînement. Une plaque refusée est coupée à la première barre verticale seulement si Nuqta lit « MA » suivi de la série ; le reste est relu, « MA » n'est pas affiché. La série doit être celle de Nuqta et chaque partie confirmée par deux lecteurs. Seule photo réelle : `80171أ13`, juste ; mêmes pixels avec 12 cadrages décalés de 1 à 3 pixels : 6 justes, 0 faux, 6 refusés. La coupe a été mise au point sur cette même photo : **aucune précision n'est mesurée**, il faut une dizaine de photos avec le vrai texte. Les 48 plaques hors train sont inchangées (39 lues, 37 justes) et 0 des 492 lectures Nuqta de plaques normales ne commence par « MA ». Retour arrière : `ma_plate.enabled: false`.

**Photos prises de très près : deuxième cadrage (2026-12-22, [notebook 198](notebooks/198_close_up_framing.ipynb)).** Quand la plaque remplit la photo, le détecteur coupe la boîte. Si une boîte occupe au moins 40 % de la largeur, la photo est entourée d'une marge grise et détectée une deuxième fois ; ce résultat n'est gardé que si la plaque est lue et, pour une plaque déjà lue, si la nouvelle boîte est au moins 1,15 fois plus large. Aucun entraînement. Photo signalée : `65528أ8`, juste. Les 48 recadrages hors train utilisés comme photos entières : 32 lues / 26 justes avant, 39 lues / 38 justes après. Règle mise au point sur ces mêmes 48 recadrages : mesure descriptive, à ne pas confondre avec le score de lecture 39/37. Sur 298 photos val, 111 ont une boîte large (comparées sans Nuqta) : aucune lecture existante ne change, 3 plaques de plus sont lues. Retour arrière : `close_up.enabled: false` dans `configs/detection.yaml`.

## Historique — reprise des captures et rectification (notebooks 114–156)

Les vérifications CVAT donnent **152 `uncertain`, 1 091 `assistant_pending` et 5 `human_checked` préservés** sur les 1 248 crops train de la tâche 5. Cette reprise passe de 206 à 152 incertains grâce à **54 plaques candidates / 405 rectangles / 21 transcriptions nouvelles ou corrigées**. Depuis 331 incertains, le cumul est de **179 plaques / 1 345 rectangles / 41 transcriptions** (26 nouvelles, 15 corrigées). L’objectif de 50–100 incertains reste à atteindre.

| Lot | Plaques candidates | Rectangles | Incertains après publication |
|---|---:|---:|---:|
| 8 | 12 | 92 | 194 |
| 9 | 10 | 76 | 184 |
| 10 | 13 | 99 | 171 |
| 11 | 3 | 22 | 168 |
| 12 | 6 | 41 | 162 |
| 13 | 3 | 23 | 159 |
| 14 | 7 | 52 | 152 |


Les 206 crops encore incertains au début de la reprise ont été comparés aux captures train source (115). Les recalages en tenant compte du contexte de la capture complète (114, 143), les lectures sur d’autres vues (126, 131, 132), le réexamen des glyphes hors périmètre (137, 138) et la compensation locale d’éclairage par canal couleur sur 104 crops (149) ont complété la revue des caractères individuels. La dernière recherche de recalage n’a proposé aucun alignement supplémentaire. La comparaison des noms de captures vidéo et des variantes dédoublonnées (148) a confirmé que des images issues d’une même vidéo peuvent montrer des véhicules différents.

| Cas encore incertains dans la tâche 5 | Nombre |
|---|---:|
| Transcription absente après revue | 73 |
| Transcription ou géométrie non confirmée | 18 |
| Disposition ou glyphe observé hors V1 approuvée | 53 |
| Version rectifiée proposée dans une tâche distincte | 8 |
| **Total** | **152** |

Les huit versions candidates de crops réparés appartiennent aux mêmes plaques et groupes train. Elles sont disponibles dans [CVAT tâche 6](http://localhost:8082/tasks/6) (4 plaques, 28 rectangles) et [CVAT tâche 7](http://localhost:8082/tasks/7) (4 plaques, 31 rectangles). Les originaux restent incertains dans la tâche 5. Il reste **144 plaques distinctes sans version candidate corrigée**. Le coordinateur doit prendre en charge ces versions avant leur import. Aucune plaque supplémentaire n’a été comptée dans le dataset.

Les 97 candidats en quarantaine parmi les 179 corrections et les huit versions rectifiées restent explicitement exclus de l’import. Les protections sont déclarées dans `configs/parallel_annotation.yaml`. Les cinq validations humaines sont inchangées. Aucune validation humaine automatique, aucun entraînement SVM, aucune promotion API et aucun gain de précision ou couverture SVM ne sont revendiqués. Les empreintes des CSV partagés et des fichiers de splits restent identiques. Aucune image OCR test n’a été consultée.

Le notebook de synthèse [153](notebooks/153_batch14_verified_summary.ipynb) relit les trois tâches CVAT et vérifie les annotations, les signatures hors sélection et les fichiers protégés. Le bilan et la liste des cas restants sont disponibles dans `data/review/parallel_train_v1/batch14_v2/round_summary.json` et `remaining_review.csv`, avec les chemins locaux et liens CVAT. Les 43 notebooks de cette reprise ont été exécutés (les synthèses 142 et 147 vérifient les snapshots historiques). Ruff et la validation JSON/syntaxe des 43 notebooks passent. La suite complète a été exécutée avec `uv run --all-groups pytest -q` → **`181 passed, 4 warnings in 12.02s`**, architecture incluse. Les avertissements concernent la dépréciation de `SVC(probability=True)`.

Les sections suivantes sont historiques.

## Historique — sept lots de revue source (notebooks 74–113)

CVAT compte **206 `uncertain`, 1 037 `assistant_pending` et 5 `human_checked` préservés**, sur 1 248 crops train. Depuis le point de départ à 331 incertains, **125 plaques candidates / 940 rectangles** ont été corrigés et relus après synchronisation. **12 transcriptions nouvelles et 8 transcriptions existantes corrigées** restent des propositions de l’assistant. **L’objectif de 50–100 incertains n’est pas atteint.** Aucune validation humaine automatique, aucun import d’entraînement ni promotion de modèle n’a été effectué.

| Lot | Plaques corrigées | Rectangles | Incertains après publication |
|---|---:|---:|---:|
| 1 | 39 | 291 | 292 |
| 2 | 20 | 149 | 272 |
| 3 | 20 | 151 | 252 |
| 4 | 19 | 143 | 233 |
| 5 | 19 | 145 | 214 |
| 6 | 7 | 53 | 207 |
| 7 | 1 | 8 | 206 |

Les essais combinent les projections, les fragments de contours, des unions de marques, les coordonnées manuelles et le recalage SIFT sur d’autres captures train. Chaque lot retenu a fait l’objet d’une comparaison source/préparation et d’une revue des glyphes découpés. Les essais dont les points, hamzas, chiffres ou limites de boîtes restent ambigus ne sont pas publiés. Le lot 6 conserve notamment six essais rejetés après agrandissement. Les deux dernières passes de recalage proposent respectivement un puis zéro alignement supplémentaire; aucune baisse de seuil ne sert à atteindre le compteur demandé.

| Cas encore `uncertain` | Nombre | Interprétation |
|---|---:|---|
| Transcription absente, hors cas déjà classés hors V1 | 88 | Pas de texte complet confirmé; conserver les sources pour une autre lecture ou une meilleure capture |
| Texte candidat ou géométrie non confirmé | 65 | Comprend des confusions de chiffres/lettres et des préparations qui ont perdu du contenu |
| Disposition ou glyphe observé hors V1 approuvée | 53 | Aucun nouveau format ni nouvelle classe activés automatiquement |

**69 des 125 candidats** restent en quarantaine d’import pour correspondance avec validation/calibration, doublon train ou autre vue. Les sept manifestes de quarantaine sont déclarés dans `configs/parallel_annotation.yaml` et restent contrôlés par le notebook 42. Un statut `assistant_pending` ne rend pas une plaque éligible au SVM.

Le [notebook 112](notebooks/112_batch07_verified_summary.ipynb) vérifie les textes, classes et coordonnées publiés, les signatures des frames hors sélection et les cinq validations humaines. Le [notebook 113](notebooks/113_source_registration_final_pass.ipynb) archive la dernière passe de recherche. Les sauvegardes et décisions figées par empreinte restent sous `data/review/parallel_train_v1/batch01_v2/` à `batch07_v2/`. Le bilan courant est `batch07_v2/round_summary.json`; `remaining_review.csv` contient les 206 liens CVAT, chemins source et notes de reprise. Les bilans intermédiaires conservent leurs compteurs historiques; utiliser 112 pour vérifier l’état courant.

Les CSV partagés et les splits sont inchangés par SHA-256. Aucune image test n’est consultée; aucun SVM n’est entraîné, aucun gain de précision ou de couverture n’est mesuré ici. Les 40 nouveaux notebooks sont valides en JSON/syntaxe et Ruff passe sur ces notebooks et le fichier de tests modifié. Vérification exécutée : `uv run --all-groups pytest -q` → **`179 passed, 4 warnings in 7.12s`**, architecture incluse. Les avertissements concernent la dépréciation de `SVC(probability=True)`.

Les sections suivantes conservent l’historique et ne décrivent pas le compteur courant.

## Historique — retour aux captures source (notebooks 61–73)

CVAT contient **331 `uncertain`, 912 `assistant_pending` et 5 `human_checked` préservés**, sur 1 248 crops train. Cette reprise a corrigé **96 plaques candidates / 730 rectangles / une transcription**, en partant de 427 incertains. **L’objectif de 100 incertains restants n’est pas atteint.** Ces propositions ne constituent pas une validation humaine et ne sont pas importées dans le jeu d’entraînement.

Le notebook 61 vérifie les empreintes du crop source et reproduit exactement les pixels CVAT pour les 427 cas initiaux. Il cherche les contours avant l’amélioration et le débruitage, ou dans une autre rectification du même crop, puis reporte les rectangles dans le repère CVAT. Les planches source/préparation et les glyphes sont examinés dans 62. Les variantes qui coupent un point, une hamza, un chiffre, ou encadrent un séparateur sont écartées. Les essais de déplacement manuel non retenus restent archivés, sans publication.

Les notebooks 65–68 reprennent les marques des lettres; leurs marges sont configurées dans `configs/annotation_source_review.yaml`. Les notebooks 69–72 corrigent des fragments sur des plaques complètes. Une transcription qui comptait un séparateur parmi les chiffres a été raccourcie après revue de la capture, et les deux morceaux d’un même chiffre ont été réunis. Une autre hypothèse de correction de texte reste non publiée parce que l’alignement de la lettre demeure incertain.

| Cas encore `uncertain` | Nombre | Suite nécessaire |
|---|---:|---|
| Transcription absente, hors cas déjà classés hors V1 | 100 | Lire la capture source; conserver l’incertitude si elle ne permet pas une lecture fiable |
| Hypothèse de transcription ou géométrie non confirmée | 178 | Vérifier les caractères, réparer les boîtes ou reprendre le crop quand la préparation a coupé du contenu |
| Disposition ou glyphe observé hors V1 approuvée | 53 | Maintenir l’exclusion; aucune extension de classes ou de format activée automatiquement |

**51 des 96 candidats** conservent une quarantaine pour correspondance avec la validation/calibration ou autre vue train. Le notebook 42 lit les trois nouveaux manifestes de quarantaine via `configs/parallel_annotation.yaml`. Les imports humains restent soumis à la résolution des groupes et aux vérifications d’intégrité.

Le [notebook 73](notebooks/73_source_review_summary.ipynb) relit CVAT et vérifie les 730 rectangles, les textes retenus, l’absence de changement sur les frames hors sélection et les cinq validations humaines. Les CSV partagés et les fichiers de splits ont les mêmes empreintes; aucune image test n’a été consultée, aucun réglage ou entraînement SVM du projet n’a été effectué. Aucun gain de précision ou de couverture n’est mesuré par cette reprise.

Validation exécutée : les 13 nouveaux notebooks ont été exécutés; les trois synchronisations ont été réexécutées sans dupliquer les formes. `uv run pytest -q` : **`175 passed, 4 warnings in 6.77s`**, architecture incluse. Les avertissements concernent la dépréciation de `SVC(probability=True)`. Ruff passe sur les nouveaux notebooks et le fichier de tests modifié; le contrôle global signale encore **524 erreurs dans des fichiers antérieurs à cette reprise**, à traiter séparément. Le rapport local est `data/review/parallel_train_v1/source_geometry_manual_v1/round_summary.json`; la liste restante est `remaining_review.json`.

Les sections suivantes sont historiques; leurs compteurs ne décrivent pas l’état courant.


## Historique — revue des 556 incertains (notebooks 52–60)

Ce relevé remplace les compteurs précédents : **427 `uncertain`, 816 `assistant_pending`, 5 `human_checked` préservés**, sur 1 248 crops train. **129 corrections candidates / 967 rectangles / 3 transcriptions modifiées** ont été synchronisées dans CVAT. Aucun statut `human_checked` n’est écrit par l’assistant. L’objectif demandé de **50–100 incertains n’est pas atteint**.

Les 556 images initiales ont été affichées pour revue par l’assistant, sans validation humaine simulée. Les notebooks comparent les corps de lettres et hamzas (52), trois recalages avec références train étendues (53), les cellules de chiffres fragmentés (54), les séparateurs et comptes (57), et les quadrilatères redressés puis boîtes reportées dans l’image source (58). La revue directe (56) est complétée par des rectangles tracés explicitement sur les planches (60). La consolidation (59) exige les décisions de revue et leurs empreintes; la synchronisation (55) protège les éditions humaines/extérieures, sauvegarde chaque job et se réexécute sans dupliquer les formes.

Le contrôle des glyphes individuels a écarté des boîtes qui semblaient correctes sur les vignettes : séparateurs à la place d’une lettre, marques omises, provinces encadrées au mauvais emplacement, chiffres partiels et textes encore ambigus. Des rectangles ont ensuite été corrigés à la main. Les transcriptions nouvelles/corrigées restent des propositions de l’assistant; les autres hypothèses de texte non retenues ne sont pas versées à l’entraînement.

| Cas encore `uncertain` | Nombre | Interprétation |
|---|---:|---|
| Transcription vide dans CVAT | 100 | Absence d’étiquette exploitable, sans affirmer que toutes les images sont illisibles |
| Disposition ou glyphe observé hors V1 approuvée | 50 | Formats à plusieurs lignes, correspondances latines/arabes ou glyphes non activés; aucun nouveau format officiel déduit |
| Hypothèse compatible avec la V1, alignement ou glyphe non confirmé | 277 | Inclut des plaques encore lisibles à reprendre; la conformité au format ne prouve pas le texte |

**88 des 129 corrections** conservent une quarantaine explicite pour correspondance train/validation/calibration ou autre vue. Le notebook 42 lit ce manifeste supplémentaire avant tout import. Aucun candidat n’est rendu éligible par son seul changement de statut. Les CSV partagés et splits sont inchangés par SHA-256; aucune image/étiquette OCR test n’a été ouverte. Aucun entraînement, promotion API ni gain de précision/couverture SVM n’est revendiqué.

Ordre de reprise local : générer les propositions (52–54, 56–58), inspecter les planches et compléter les décisions locales (60), consolider avec **59**, puis synchroniser avec **55**. Les fichiers `selection_approval.json` et `visual_review.json` figent les boîtes/textes relus; une modification ultérieure exige une nouvelle revue avant synchronisation. Les décisions, images et sauvegardes restent sous `data/review/parallel_train_v1/`, hors Git. Le rapport final est `continued_recovery/report.json`; l’inventaire des images affichées est `review_coverage.json`.

Vérifications réellement exécutées : neuf notebooks exécutés, JSON et syntaxe valides; synchronisation réexécutée sans doublons. Tests ciblés : **`49 passed in 2.48s`**, puis **`50 passed in 2.73s`**. Suite complète `uv run --all-groups pytest -q` : **`173 passed, 4 warnings in 5.89s`**, architecture incluse. Ruff : **`All checks passed!`**. Les avertissements concernent la dépréciation de `SVC(probability=True)`. Les nouveaux tests couvrent le rattachement de la hamza sans séparateurs, la récupération d’un chiffre fragmenté, le refus des plans hors train/incohérents et l’invalidation d’une revue après modification des boîtes ou du texte.

Les sections suivantes conservent l’historique; elles ne décrivent pas le compteur courant.


## Historique — alignements HOG et lettres centrales (notebooks 48–51)

État réellement relu dans CVAT : **556 `uncertain`, 687 `assistant_pending`, 5 `human_checked`** sur 1 248 crops train. Cette reprise passe de 801 à 556 incertains : **245 corrections candidates, 1 843 rectangles**. Les cinq validations humaines sont préservées. Le but de 100–200 incertains n’est pas atteint.

Le notebook 48 compare contours adaptatifs, MSER et Otsu, puis cherche les boîtes par formes HOG et ordre spatial sur une transcription existante. Il produit 528 propositions; après inspection des 22 planches, 193 sont retenues (1 444 rectangles) et synchronisées par le notebook 49. Le notebook 50 reprend la lettre centrale par composantes connexes : 185 propositions, huit planches inspectées, 52 retenues (399 rectangles) et synchronisées par le notebook 51. Les autres propositions restent incertaines : séparateur confondu avec `أ`, hamza omise, chiffre partiel, texte ambigu ou pixels insuffisants. Les scores HOG ne sont pas des probabilités OCR.

Les 556 cas restants comprennent 151 transcriptions absentes ou hors format pris en charge, 122 échecs d’alignement spatial et 283 propositions rejetées visuellement. Cette répartition ne signifie pas que les 151 plaques sont toutes illisibles. Répéter les mêmes tests ne corrige pas leurs étiquettes.

**Aucune validation humaine simulée et aucun gain de précision SVM annoncé.** Les candidats exigent une revue humaine avant import. Parmi les corrections, 190 restent explicitement en quarantaine (148 dans le premier lot, 42 dans le second) pour doublons ou correspondances avec validation/calibration. Le notebook 42 lit ces deux manifestes supplémentaires avant tout import. Les CSV partagés, poids et splits sont inchangés; aucune image test n’a été ouverte.

Les synchronisations sont réexécutables avec reçus par job et sauvegardes : elles protègent les validations humaines et les modifications extérieures, contrôlent les transcriptions et les empreintes des pixels. Fichiers locaux : `data/review/parallel_train_v1/{template_recovery,letter_recovery}/` (`visual_review.json`, propositions, sauvegardes, rapports, quarantaine).

Vérifications : deux passes ciblées réussies (`40 passed in 1.85s`, puis `40 passed in 2.04s`), puis suite complète `uv run --all-groups pytest -q` : **`163 passed, 4 warnings in 5.67s`**, architecture incluse. Un premier test ajouté a échoué sur un chemin de configuration incorrect, corrigé avant les trois passes réussies. Ruff : `All checks passed!`. Les avertissements concernent la dépréciation de `SVC(probability=True)`. Les tests logiciels ne mesurent pas la fiabilité des transcriptions.

Les sections ci-dessous conservent l’historique des reprises précédentes.


Relevé : 2026-12-18T13:42:59.935684+00:00. Les données et poids restent locaux, hors Git. Ce document décrit les résultats observés, sans confondre tests logiciels et précision OCR.




## Réexamen des incertains — notebooks 46 et 47

CVAT et Docker ont été redémarrés localement. Le comptage live de départ est **831 `uncertain`, 412 `assistant_pending`, 5 `human_checked`**; 833 était une estimation antérieure. Les captures et toutes les propositions restent dans `data/review/parallel_train_v1/recovery_v1/`, hors Git.

Le compteur ne représente pas uniquement du flou. L’audit initial distingue 282 reprises géométriques, 109 lectures ambiguës, 32 formats/glyphes hors périmètre, 33 correspondances validation/calibration, 72 doublons train historiques, 284 autres vues de textes train, 17 cas du premier job et 2 pertes de caractères au prétraitement. Une plaque lisible peut donc rester exclue pour absence d’alignement ou fuite potentielle.

Comparaison effectuée sur les crops train :

| Méthode / étape | Nouvelles propositions |
|---|---:|
| Mise à l’échelle normalisée + corrélation des pixels | 0 |
| SIFT + affine RANSAC | 4 |
| SIFT + homographie RANSAC | 19 |
| Accord d’au moins deux seuillages par régions (Otsu, adaptatif, CLAHE/Otsu) | 6 |
| Nouvelle génération depuis les propositions relues | 1 |
| Génération suivante : aucune autre cible correspondant à la nouvelle référence | 0 |

Les contrôles vérifient inliers, étendue spatiale, reprojection, corrélation des pixels, bornes, ordre des caractères et chevauchement. Les seuils sont dans `configs/annotation_recovery.yaml`. Ce sont des critères de proposition, pas une précision OCR mesurée. Les références de l’assistant ne sont jamais décrites comme une vérité humaine. Aucun réglage n’est choisi sur les images test et aucune baisse de seuil n’est utilisée pour atteindre artificiellement un compteur cible.

**30 propositions / 229 boîtes ont été relues visuellement par l’assistant puis synchronisées dans CVAT.** État observé : **801 `uncertain`, 442 `assistant_pending`, 5 `human_checked`**. Le but de 100–200 incertains **n’est pas atteint**. La nouvelle génération s’arrête faute de nouvelle vue utile; répéter sans nouvel apport ne démontre aucun gain.

Les 30 récupérations concernent 9 doublons train historiques et 21 autres vues train : leurs boîtes sont récupérées mais leurs groupes restent en quarantaine. Le fichier `quarantine_preserved.json` est désormais explicitement lu par le notebook 42, qui interdit leur import avant résolution des groupes. Le statut de revue et l’éligibilité au dataset sont donc distincts; aucune nouvelle plaque unique d’entraînement ni amélioration de couverture SVM n’est revendiquée ici.

Le notebook 47 protège les corrections extérieures et les validations humaines, sauvegarde avant écriture et relit chaque frame après synchronisation. Sa réexécution ne duplique pas les rectangles. Les cinq annotations humaines sont inchangées; aucune nouvelle valeur `human_checked` n’est écrite. Les CSV partagés, les poids et les splits sont inchangés (SHA-256 vérifiés); aucune image/étiquette OCR test n’est lue. Le notebook 42 a reçu un garde-fou testé, sans import transactionnel lancé durant cette reprise.

Vérifications : notebooks 46–47 exécutés; `uv run --all-groups pytest -q` → **`157 passed, 4 warnings in 7.74s`**, architecture incluse; `uv run --all-groups ruff check src ml backend tests` → **`All checks passed!`**. Les avertissements concernent la dépréciation de `SVC(probability=True)`. Les nouveaux tests couvrent le transport des boîtes, le rejet de pixels incohérents, la protection des validations humaines et le maintien des doublons en quarantaine.

## Revue des boîtes train — dernier état, notebook 45

Les **648 plaques candidates ont toutes été examinées géométriquement** : les 104 plaques avec 788 boîtes proposées et les 544 plaques sans boîtes. L’assistant a parcouru 27 planches de contours numérotés, choisi les composantes, unions/coupes et coordonnées, puis vérifié les glyphes extraits sur 14 planches. Les contours et régions de lettre ne sont que des aides : compte exact, espace central ou sortie OpenCV ne valent pas validation.

Au dernier relevé CVAT, après préservation des éditions extérieures :

| Résultat | Plaques |
|---|---:|
| Anciennes propositions corrigées et retenues par l’assistant | 83 |
| Plaques auparavant sans boîtes, nouvellement alignées | 275 |
| Alignements laissés `uncertain` après revue/échec de construction | 283 |
| Plaques retouchées extérieurement, préservées sans écrasement | 7 |
| **Total examiné** | **648** |

Les **358 alignements candidats retenus** représentent **2693 boîtes**. Les 283 cas incertains comprennent 19 anciennes propositions et 264 plaques auparavant sans boîtes; les formes ambiguës y sont retirées, les textes candidats restent disponibles pour revue. Parmi les sept cas protégés, deux avaient des propositions et cinq n’avaient pas de boîtes à la préparation. Une autre frame hors sélection a reçu huit boîtes pendant la revue; elle est également préservée. Ces modifications extérieures ne sont pas attribuées au travail de l’assistant.

Avant les retouches extérieures, le plan géométrique de l’assistant retenait 365 alignements / 2 748 boîtes. Ce plan reste une trace de revue, pas un relevé autoritaire écrasant CVAT. Le rapport distingue le plan et l’état effectivement synchronisé. Le contrôle de concurrence ignore l’ordre des objets renvoyés par CVAT et protège les vraies modifications de points, classes, source ou attributs. Un test couvre le changement d’ordre et une modification réelle de coordonnées.

Au relevé de la tâche 5 : **412 `assistant_pending`, 836 `uncertain`, 3104 rectangles**, dont les alignements antérieurs et les éditions extérieures. Les décisions de l’assistant restent explicitement **non validées humainement** (`human_verified=False`, `boxes_verified=False` dans l’audit). Le champ technique CVAT `source=manual` décrit l’édition des formes, pas l’identité humaine d’un réviseur. Aucun `human_checked` n’est écrit par le notebook.

Workflow : `notebooks/45_character_geometry_review.ipynb`, configuration d’assistance `configs/annotation_geometry.yaml`. Audit local : `geometry_review/report.json`, `final_plan.json`, `alignment_review.csv`, sauvegarde initiale, journaux par job, planches de revue et aperçus retenus. Les transcriptions/pixels restent dans `data/`, hors Git. Les notebooks 43–44 décrivent les étapes précédentes et ne doivent pas être utilisés pour rétablir leurs anciennes boîtes.

Le notebook 45 est exécuté et réexécutable sans duplication. Toutes les mutations sont limitées aux frames sélectionnées. Les CSV partagés et les manifestes de splits sont inchangés par SHA-256; aucune image ni étiquette OCR test n’est consultée. Le notebook 42 importe **0 annotation** sans validation humaine. Aucun réentraînement, promotion API ou gain OCR n’est revendiqué. Suite : relecture équipe des alignements retenus, reprise des crops/boîtes incertains, puis import des seuls cas effectivement approuvés.

Vérification exécutée : `uv run --all-groups pytest -q` → **`149 passed, 4 warnings in 7.12s`**, architecture incluse; `uv run --all-groups ruff check src ml backend tests` → **`All checks passed!`**. Les avertissements portent sur `SVC(probability=True)`.

## Revue intégrale train — état actuel, notebook 44

Les **1 184 crops restants ont tous été examinés visuellement par l’assistant**, sur 37 planches source/préparé, puis enregistrés et relus via l’API de CVAT. Il ne reste aucune frame `unannotated` dans la tâche 5. Les 20 jobs sont affectés au compte technique existant; ils restent en annotation, sans certification humaine ni clôture artificielle.

Pour les 1 184 nouvelles frames :

| Résultat de revue | Plaques |
|---|---:|
| Transcriptions candidates, `assistant_pending` | 648 |
| Lecture ambiguë, `uncertain` | 109 |
| Format hors périmètre V2 ou glyphe non confirmé, `uncertain` | 33 |
| Correspondance textuelle avec validation/calibration, quarantaine | 33 |
| Correspondance avec un train déjà transcrit, quarantaine | 72 |
| Autre vue textuellement identique dans les lots train, quarantaine | 287 |
| Crop préparé ayant perdu des caractères, quarantaine | 2 |
| **Total** | **1 184** |

**1 042 textes candidats** sont renseignés, y compris les textes des doublons conservés pour revue. Une vérification agrandie a corrigé une confusion de lettre avant le bilan final. La correspondance textuelle sert d’alerte de groupe, sans prétendre identifier avec certitude le même véhicule. Aucun split n’est déplacé.

OpenCV a proposé **788 rectangles sur 104 plaques** ayant un compte compatible; ces formes portent `source=auto`. Elles ne sont pas présentées comme alignements vérifiés. **544 nouvelles plaques candidates restent sans boîtes**, et les 104 propositions doivent être relues. Le champ local `boxes_verified` reste faux pour toutes ces nouvelles propositions. Le notebook n’a forcé aucun alignement pour obtenir artificiellement le bon nombre de caractères.

En cumulant le premier lot : tâche CVAT 5 = **1 248 frames parcourues, 1 096 textes renseignés, 695 `assistant_pending`, 553 `uncertain`, zéro `human_checked`, 1 136 rectangles** (348 antérieurs relus visuellement + 788 propositions automatiques). Les 139 transcriptions train déjà intégrées ne sont pas modifiées.

Notebooks : `44_all_remaining_train_annotation.ipynb` (revue et synchronisation), `42_parallel_annotation_coordinator.ipynb` (import). Données locales : `data/review/parallel_train_v1/full_review/report.json`, `plan.json`, `review_queue.csv`, sauvegardes avant/après et journaux par job. Le CSV de revue contient une URL par frame et la raison de mise en attente. Les textes/pixels restent hors Git; aucune donnée n’est envoyée vers un service externe.

Le notebook 44 a été réexécuté sans dupliquer les formes; les tests couvrent la protection des corrections extérieures, les doublons, le refus des crops val/test et la distinction entre proposition géométrique et vérité. Le notebook 42 exécuté après synchronisation importe **0 annotation** faute de `human_checked`; les trois CSV partagés sont inchangés par SHA-256. Les manifestes de splits sont inchangés, les images/étiquettes OCR test ne sont pas consultées. Aucun SVM n’est réentraîné et aucun gain de précision/couverture n’est revendiqué.

Suite : relecture réelle des textes et rectangles, résolution des groupes en quarantaine, puis approbation humaine des seuls cas fiables et import par le notebook 42 avant réentraînement/calibration. Les cas impossibles restent `uncertain`.

Vérification exécutée : `uv run --all-groups pytest -q` → **`143 passed, 4 warnings in 7.74s`**, architecture incluse. `uv run --all-groups ruff check src ml backend tests` → **`All checks passed!`**. Les quatre avertissements portent sur la dépréciation de `SVC(probability=True)`.

## Où en est le projet ?

**L’objectif de 80 % de couverture à au moins 95 % de précision n’est pas atteint.** La localisation des plaques fonctionne et a été évaluée; la lecture automatique des caractères reste le principal blocage.

| Phase | Travail réalisé | Limite actuelle |
|---|---|---|
| 1 — Données | Inventaire, audit, pHash, harmonisation YOLO une classe, splits groupés reproductibles, crops et revue des annotations | Certaines licences/archives OCR restent à obtenir; les pHash ne prouvent pas l’identité de tous les véhicules |
| 2 — Détection | YOLO11n, transfert d’apprentissage 20 époques sur MPS; détecteur injecté; exemples et évaluation enregistrée | Détection seule; les plaques minuscules des vidéos restent difficiles |
| 3 — Reconnaissance | Crop, rectification OpenCV, segmentation, HOG, SVM, validation V2, CVAT local, MLflow, calibration et statuts prudents | Couverture insuffisante; modèle de production absent; annotations de l’assistant à relire |
| 4 — Moteur/API | Pipeline injecté, tracker IoU, vote vidéo; FastAPI/JWT, SQLAlchemy/Alembic, MinIO, Celery/Redis, validations et rétention, tests | API non joignable au contrôle; aucun SVM validé chargé, pas de vidéo réelle démontrant des lectures correctes |
| 5 — Frontend/déploiement final | Prévu dans les documents | Dossier frontend absent; phase non livrée |

Les essais historiques de PostgreSQL/MinIO/Celery sont consignés dans `phases/phase_status.md`. Ils ne signifient pas que ces services applicatifs tournent aujourd’hui. Au relevé, seul le projet Compose CVAT du dépôt est actif (8 services); l’API sur `127.0.0.1:8000` ne répond pas.

## Résultats réels

**Détection — rapport test déjà produit en phase 2**, sans nouveau passage pendant les corrections OCR : mAP@50 **0.9773**, mAP@50–95 **0.7433**, précision **0.9794**, rappel **0.9682**. Ces métriques concernent les boîtes, pas la lecture des numéros.

**OCR sur l’ancien lot de 27 plaques** : le candidat groupé passe de 8 à **9 acceptations correctes sur 27**; précision observée 9/9, couverture **33,3 %**, seuil 0,53. Segmentation exacte : 21/27. Le SVM utilise 846 caractères réels et 540 synthétiques, choisis par CV sur plaques train réelles.

Ce chiffre ne se généralise pas au lot difficile. Au même seuil sur les 32 crops supplémentaires, **2 lectures sont acceptées, une seule correcte**. Présenter seulement les 9/9 du petit lot facile serait trompeur.

**Calibration conjointe sur les 59 crops déjà utilisés** : 48 vérités lisibles, 11 cas illisibles/ambigus maintenus au dénominateur. Le meilleur seuil admissible avec au moins cinq acceptations est **0.69** : **7/7 lectures confirmées correctes**, couverture **11.9 %**. Les acceptations sans vérité seraient comptées non confirmées, jamais correctes. Aucun résultat de production de 95 % n’est établi : le développement réutilise ces lots, et sept succès restent un support trop faible.

Les candidats restent expérimentaux. `models/recognition/svm.joblib` de production est absent. Les configurations de référence sont `configs/recognition_recovery_candidate.yaml` (diagnostic 27) et `configs/recognition_recovery_joint_candidate.yaml` (calibration conjointe prudente). Aucun modèle n’est promu dans l’API.

## Ce qui a été fait pendant la dernière reprise

- Tâche CVAT 3 : 19 alignements supplémentaires corrigés; les 33 plaques lisibles du lot sont maintenant alignées. Une lettre ambiguë reste `uncertain`, hors entraînement. Les boîtes et textes sont revus par l’assistant, pas certifiés humains.
- Archive externe téléchargée : **101,567 fichiers image**, 63.5 Mio, 19 classes de dossier. **Exclue du train** : aucune licence trouvée dans l’inventaire ou sur le dépôt consulté; `À VÉRIFIER`. Ce n’est pas l’archive officielle des 705 plaques OCR UM6P.
- Six polices téléchargées avec licences OFL; **540 glyphes synthétiques** générés, explicitement distingués des vraies plaques. Ils apportent des exemples de `j` et `w`, mais aucun nouvel exemple réel fiable de ces deux classes.
- SVM comparé avec/sans synthétique sur plaques train groupées; sélection C=10, gamma=scale, poids de classes équilibrés; calibration sigmoid par groupes, graine 42. Le candidat retenu emploie le synthétique avec poids réduit.
- Segmentation expérimentale : recherche de bande, contours de plaque plus petits, redressement par lignes de Hough et regroupement par ligne de base. Les transformations transportent les rectangles d’entraînement dans le même repère que l’inférence.
- Les variantes géométriques régressives sont conservées pour diagnostic, **désactivées dans le candidat retenu**. L’augmentation du seul compte de segments sur train ne suffit pas à valider un découpage. La variante par ligne a notamment régressé en validation; elle n’est pas promue.
- Décodage optionnel guidé par les positions autorisées de la structure V2, sans renormaliser les probabilités. Test de confiance faible ajouté; aucun gain retenu sur le candidat, donc option désactivée.
- Aucune image ou étiquette test consultée durant cette reprise; empreintes des trois manifestes de splits inchangées. La phase 2 avait déjà évalué son détecteur sur test; l’OCR test reste non transcrit et non évalué.

Notebooks exécutés pour cette reprise : `31` à `39`. Le notebook `40` produit ce bilan. Les anciens notebooks et leurs métriques restent historiques; ne pas mélanger leurs dénominateurs.

## Combien de données ?

| Catégorie | Quantité mesurée | Usage |
|---|---:|---|
| Images de véhicules installées (deux sources Kaggle) | 2 016 | Données brutes |
| Images de détection après dédoublonnage | 1 964 | Train 1 375, val 295, test 294 |
| Crops de plaques / lignes CSV de revue | 1,987 | Plusieurs plaques possibles par image |
| Transcriptions train renseignées | 139 | Dont 129 au statut validé par l’assistant, 9 alignements en revue, 1 glyphe ambigu |
| Anciennes transcriptions val | 27 | Développement réutilisé |
| Nouveau lot de calibration | 32 crops, 21 transcriptions lisibles | Stocké séparément du manifeste train |
| Transcriptions test OCR | 0 | Test fermé durant les améliorations |
| Caractères réels train | 846 / 112 plaques | Données réelles utilisées par le SVM |
| Caractères réels val | 162 / 21 plaques | Mesure conditionnelle aux alignements |
| Rectangles manuels locaux | 97 plaques | Restants alignements automatiques contrôlés par les règles |
| Caractères synthétiques | 540 / 6 familles de polices | Complément, pas des plaques réelles |
| Exemples de caractères du candidat retenu | 1 386 | 846 réels + 540 synthétiques |
| Vidéos MoVITS installées | 11 | Ancien essai : 12 frames, aucune plaque détectée, reconnaissance non testée |
| Images dans le nouveau RAR externe | 101,567 | Archivées, non entraînées, licence à vérifier |

Ces quantités ne doivent pas être additionnées comme si elles représentaient toutes des plaques indépendantes. Les 1 987 crops sont issus des 1 964 images; les caractères sont issus de ces crops. L’archive externe et les glyphes synthétiques sont d’autres catégories.

CVAT : 133 frames dans quatre tâches, 727 rectangles de caractères; **zéro frame human_checked** au contrôle. Les tâches 1–3 sont train; la tâche 4 est calibration, jamais importée dans le train.

## Lignes de code et espace

- **90 fichiers Python**, **6,221 lignes non vides**.
- **39 notebooks**, **5,264 lignes non vides de cellules de code**.
- Total physique des deux catégories : **11,485 lignes**. Commentaires/docstrings et répétitions entre notebooks compris; sorties JSON, dépendances et données exclues. Ce n’est pas un compte d’instructions uniques.

| Dossier | Espace comptabilisé par du |
|---|---:|
| Projet complet | **3.98 Gio** |
| data (inclus dans le total) | 2.16 Gio |
| data/raw (inclus dans data) | 1.78 Gio |
| data/processed (inclus dans data) | 76.2 Mio |
| CVAT bind mounts (inclus dans data) | 89.4 Mio |
| models | 134.8 Mio |
| .venv | 1.57 Gio |

Espace libre relevé sur le volume : **21.37 Gio**. Ce sont des mesures au moment du relevé, arrondies; ne pas additionner parents et sous-dossiers. Les images/volumes/cache internes à Docker sont hors de cette mesure du dossier et concernent aussi d’autres projets : voir `docker_global_not_only_this_project` dans l’inventaire JSON. Aucun nettoyage Docker ou suppression de données n’a été effectué.

## Ce qui bloque maintenant

1. **Reconnaissance réelle insuffisante** : compte exact de segmentation 21/27 sur l’ancien petit lot, seulement 9 lectures complètes; résultats beaucoup plus faibles sur les crops difficiles. Les 80 % ne sont pas obtenus.
2. **Qualité et volume de vérité terrain** : 11 crops illisibles/ambigus dans le lot de 32; 1 glyphe train ambigu; annotations assistant non relues par l’équipe; de nombreuses plaques train restent sans transcription. Les vraies classes j/w restent absentes du train réel.
3. **Accès/licences** : archive officielle UM6P OCR toujours non obtenue, compétition MoroccoAI soumise à accès/règles; nouvelle archive de caractères non entraînée faute de licence confirmée. Les glyphes synthétiques ne remplacent pas des exemples de plaques réelles.
4. **Validation indépendante absente** : les lots de 27 et 32 sont désormais du développement. Un modèle et seuil doivent être figés avant une nouvelle calibration/évaluation indépendante; ne pas utiliser le test pour ajuster les paramètres.
5. **Intégration de production** : aucun SVM validé dans le pipeline API; API non démarrée actuellement. Le job vidéo réel avec plaques effectivement lues reste à démontrer.
6. **Suite du produit** : frontend et déploiement final non réalisés; ce n’est pas un problème à résoudre en baissant le seuil OCR.

Le Mac M1 permet d’exécuter les entraînements SVM sur CPU. Les blocages observés ici sont la donnée, la segmentation et la validation, pas l’absence d’un GPU supplémentaire.

## Vérification

Commande exécutée : `uv run --all-groups pytest -q`.

```text
124 passed, 4 warnings in 6.25s
```

Le test d’architecture YOLO est inclus. Les quatre avertissements signalent la dépréciation future de `SVC(probability=True)`; le contrat du projet le conserve. Ruff passe sur `src ml backend tests`; le lint global des notebooks reste en échec (301 constats, rapport `data/processed/project_review/ruff_global.json`). Les notebooks livrés sont exécutés, syntaxe/JSON vérifiés et sans pixels de plaques ni secrets embarqués.

Détails locaux : `data/processed/project_review/inventory.json`, `data/processed/project_review/cvat_live.json`, `data/processed/project_review_pytest.log`, `data/processed/recognition/recovery_joint_calibration.json`. Environnement : `uv sync --all-groups`, puis `uv run jupyter lab`. Pour démarrer l’API quand la configuration est fournie : `uv run uvicorn backend.app.main:app --reload`; cela ne rend pas le SVM actuel valide pour la production.
