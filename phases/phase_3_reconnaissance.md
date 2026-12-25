# Phase 3 — Recadrage, rectification et reconnaissance (OpenCV + HOG + SVM)

## État courant — lot 15, treillis de candidats et causes des incertains restants (notebooks 157–167)

Relevé CVAT relu par le [notebook 167](../notebooks/167_batch15_verified_summary.ipynb) : **149 `uncertain`, 1 094 `assistant_pending` et 5 `human_checked` préservés** sur les 1 248 crops train de la tâche 5. Le lot 15 publie **3 plaques / 22 rectangles** (f191, f378, f730 ; une transcription nouvelle, f730 `4|2|7|8|و|1`), dont 2 en quarantaine (autre vue train). **L’objectif de 50 incertains n’est pas atteint et ne peut pas l’être sans décision d’équipe ni relecture humaine** (voir le plancher ci-dessous). Aucun `human_checked` n’a été écrit, aucune image test n’a été ouverte, les CSV partagés et les splits gardent leurs empreintes.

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

**Classe ط ajoutée (2026-12-21, décision d’équipe).** Il y a une seule classe `t` affichée `ط` ; `T` est accepté à la saisie. Elle est autorisée comme lettre du format V2 et le label `t` est ajouté dans les tâches CVAT 1–3 et 5–8. Les 9 plaques train « lettre ط » de l’inventaire hors V1 peuvent maintenant être annotées dans la tâche 5. Voir [la décision](phase_3_formats_v1.md).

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

**Troisième lecteur pré-entraîné, activé à la demande de l'utilisateur (2026-12-22, [notebook 195](../notebooks/195_nuqta_third_reader.ipynb)).** `Nuqta-Arabic-OCR-0.8B` (Hugging Face, 1,8 Go, local, sans entraînement) relit seulement les plaques où SVM et CRNN ne sont pas d'accord. Règle N2 : la lecture complète du SVM ou du CRNN est gardée si chaque partie (série, lettre, province) est confirmée par un deuxième lecteur.

| Règle | Train hors pli (1 066) | 48 plaques hors train |
|---|---|---|
| Aujourd'hui (accord SVM + CRNN) | 58,3 % lues, 99,2 % justes | 72,9 % lues, 94,3 % justes (33/35) |
| N1 : texte entier identique | 61,6 % lues, 99,2 % justes | 79,2 % lues, 94,7 % justes (36/38) |
| N2 : confirmation par partie | 68,6 % lues, 98,5 % justes | 81,2 % lues, 94,9 % justes (37/39) |

N2 ajoute 6 lectures fausses sur 109 dans train hors pli. Les 48 plaques ont déjà servi plusieurs fois : résultat descriptif. Test jamais lu. Contrôle de l'application complète ([notebook 196](../notebooks/196_nuqta_application_check.ipynb)) : 39/48 lues, 37 justes. Clip vidéo de 3 s : 107 s de traitement, contre 76 s sans Nuqta. La confiance affichée est celle du lecteur gardé (SVM ou CRNN), non recalibrée. Retour arrière : `third_reader.enabled: false` dans `configs/recognition.yaml`.

Travaux associés de cette reprise :

- **Coordinateur (notebook 42)** : prise en charge des versions de crops (`versioned_crop_sources`), une seule version importée par plaque, géométrie validée dans le repère du crop choisi, reçus portant `crop_version`, mode `MALPR_COORDINATOR_DRY_RUN=1` sans écriture. Essai à blanc sur CVAT : 5 frames approuvées, 3 prêtes, 2 refusées (rotation, compte boîtes/texte). L’import réel n’a pas été lancé.
- **Jeu expérimental (157)** : `data/processed/recognition_experimental_v1/plates.json`, 1 066 plaques train / 8 026 caractères / 754 groupes CV, annotations `assistant_pending` admises **à titre expérimental seulement** (décision d’équipe du 2026-12-20), quarantaines `heldout_text` exclues. Classes `ج` et `W` absentes.
- **Segmentation (158)** : la segmentation actuelle est exacte sur 10,6 % des plaques train ; le nouveau sur-segmenteur `CandidateSegmenter` contient la bonne boîte pour 95,7 % des caractères (82,9 % des plaques complètes).
- **Treillis (`src/pipeline/candidate_segmenter.py`, `src/pipeline/lattice_decoder.py`, `CandidateFeatureExtractor`)** : HOG + géométrie + SVM avec classe `reject`, décodage contraint par le format V2. Mode optionnel `recognition.decoding: lattice` ; le comportement par défaut est inchangé. Prototype sur une partie train tenue à l’écart (209 plaques, **pas une mesure de validation**) : 65,6 à 68,9 % de plaques exactes, environ 48 % de couverture à 95 % de précision, 1 à 2 s par plaque. **L’objectif 80 % / 95 % n’est pas atteint.** L’entraînement en CV groupée et le gel du seuil (160) puis l’évaluation sur un lot de validation figé avant exécution (161–163) restent à terminer ; aucun modèle n’est promu.
- **Inventaire hors V1 (159)** : 53 frames classées par cause, sans modifier aucune règle.

Vérifications : notebooks 164–167 exécutés ; `uv run pytest -q` → **`202 passed, 4 warnings`** (avertissements : dépréciation de `SVC(probability=True)`) ; ruff sans erreur sur les fichiers modifiés.

**Plaques 2026 avec « MA », à l'essai et activées (2026-12-22, [notebook 197](../notebooks/197_ma_plate_bar_cut.ipynb)).** Sans entraînement. Une plaque refusée est coupée à la première barre verticale seulement si Nuqta lit « MA » suivi de la série ; le reste est relu, « MA » n'est pas affiché. La série doit être celle de Nuqta et chaque partie confirmée par deux lecteurs. Seule photo réelle : `80171أ13`, juste ; mêmes pixels avec 12 cadrages décalés de 1 à 3 pixels : 6 justes, 0 faux, 6 refusés. La coupe a été mise au point sur cette même photo : **aucune précision n'est mesurée**, il faut une dizaine de photos avec le vrai texte. Les 48 plaques hors train sont inchangées (39 lues, 37 justes) et 0 des 492 lectures Nuqta de plaques normales ne commence par « MA ». Retour arrière : `ma_plate.enabled: false`.

**Photos prises de très près : deuxième cadrage (2026-12-22, [notebook 198](../notebooks/198_close_up_framing.ipynb)).** Quand la plaque remplit la photo, le détecteur coupe la boîte. Si une boîte occupe au moins 40 % de la largeur, la photo est entourée d'une marge grise et détectée une deuxième fois ; ce résultat n'est gardé que si la plaque est lue et, pour une plaque déjà lue, si la nouvelle boîte est au moins 1,15 fois plus large. Aucun entraînement. Photo signalée : `65528أ8`, juste. Les 48 recadrages hors train utilisés comme photos entières : 32 lues / 26 justes avant, 39 lues / 38 justes après. Règle mise au point sur ces mêmes 48 recadrages : mesure descriptive, à ne pas confondre avec le score de lecture 39/37. Sur 298 photos val, 111 ont une boîte large (comparées sans Nuqta) : aucune lecture existante ne change, 3 plaques de plus sont lues. Retour arrière : `close_up.enabled: false` dans `configs/detection.yaml`.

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

Le notebook de synthèse [153](../notebooks/153_batch14_verified_summary.ipynb) relit les trois tâches CVAT et vérifie les annotations, les signatures hors sélection et les fichiers protégés. Le bilan et la liste des cas restants sont disponibles dans `data/review/parallel_train_v1/batch14_v2/round_summary.json` et `remaining_review.csv`, avec les chemins locaux et liens CVAT. Les 43 notebooks de cette reprise ont été exécutés (les synthèses 142 et 147 vérifient les snapshots historiques). Ruff et la validation JSON/syntaxe des 43 notebooks passent. La suite complète a été exécutée avec `uv run --all-groups pytest -q` → **`181 passed, 4 warnings in 12.02s`**, architecture incluse. Les avertissements concernent la dépréciation de `SVC(probability=True)`.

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

Le [notebook 112](../notebooks/112_batch07_verified_summary.ipynb) vérifie les textes, classes et coordonnées publiés, les signatures des frames hors sélection et les cinq validations humaines. Le [notebook 113](../notebooks/113_source_registration_final_pass.ipynb) archive la dernière passe de recherche. Les sauvegardes et décisions figées par empreinte restent sous `data/review/parallel_train_v1/batch01_v2/` à `batch07_v2/`. Le bilan courant est `batch07_v2/round_summary.json`; `remaining_review.csv` contient les 206 liens CVAT, chemins source et notes de reprise. Les bilans intermédiaires conservent leurs compteurs historiques; utiliser 112 pour vérifier l’état courant.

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

Le [notebook 73](../notebooks/73_source_review_summary.ipynb) relit CVAT et vérifie les 730 rectangles, les textes retenus, l’absence de changement sur les frames hors sélection et les cinq validations humaines. Les CSV partagés et les fichiers de splits ont les mêmes empreintes; aucune image test n’a été consultée, aucun réglage ou entraînement SVM du projet n’a été effectué. Aucun gain de précision ou de couverture n’est mesuré par cette reprise.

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


> État courant : voir le [bilan complet](../PROJECT_REVIEW.md) et « Reprise actuelle — bilan du projet » en fin de document. Les expériences précédentes sont conservées comme historique.

**Semaines :** 5–6

> **Important :** cette phase n'utilise **pas** YOLO. Elle reçoit la boîte de la plaque produite par la phase 2, recadre et rectifie la plaque, puis lit les caractères.

**Chaîne :** boîte de plaque → crop → rectification → segmentation → features HOG → SVM → validation → texte + confiance.

**Livrable :** `plate_extractor.py`, rectification, segmenteur, extracteur HOG, SVM entraîné dans `models/recognition/`, rapport de métriques.

## 3.0 Crop et rectification (début de semaine 5)

Ces étapes n'appartiennent à aucune autre phase.

1. `src/pipeline/plate_extractor.py` : recadrer l'image avec la boîte, avec une petite marge.
2. `ml/preprocessing/rectification.py` : corriger l'inclinaison et la perspective (par exemple transformation de perspective à partir du contour de la plaque).
3. `ml/preprocessing/enhancement.py` : amélioration du contraste pour les images sombres ou floues.
4. Tester sur plaques inclinées, floues et de nuit.

## 3.1 Formats de plaques marocaines

Le segmenteur, l'ordre de lecture et le `Validator` dépendent du format. À documenter à partir des données (phase 1) :

| Format | Remarque (à confirmer sur les datasets) |
|---|---|
| Plaque rectangulaire | Format courant sur voitures |
| Plaque carrée | Présente dans la source 2, deux lignes possibles |
| Anciens véhicules | Lettre arabe en tête, puis numéro de province, puis numéro du véhicule (source 3) |
| Nouvelles plaques avec « WW » ou « M » | Mentionnées dans la source 3 |

Pour chaque format, écrire : la structure attendue, le nombre de caractères et les caractères autorisés à chaque position.

## 3.2 Segmentation (semaine 5)

1. Seuillage adaptatif, contours, filtrage par taille et position.
2. Gérer les plaques à une et à deux lignes.
3. Vérifier le nombre de caractères : un nombre inattendu entraîne `not_recognized`, sans deviner.
4. Mesurer le taux de plaques correctement segmentées.

## 3.3 Features et SVM (semaine 6)

1. Redimensionner chaque caractère (ex. 32×32), extraire le HOG.
2. Entraîner `SVC(kernel="rbf", probability=True)`. Choisir `C` et `gamma` par validation croisée.
3. Splits des caractères **par plaque**, jamais par caractère (voir phase 1).
4. **Ordre de lecture :** trier les caractères par position dans l'image et appliquer l'ordre configuré pour le format. Pour la V1 civile à une ligne, l'équipe a explicitement retenu l'ordre spatial gauche→droite, avec l'exemple canonique `27483أ49`; cette décision précise la règle générique de lecture arabe donnée dans le prompt. Ne pas appliquer cet ordre aux formats anciens ou multilignes sans validation dédiée.
5. Confiance de la plaque : **la plus faible** des probabilités des caractères.
6. Le `Validator` contrôle le format et le nombre de caractères.

## 3.4 Métriques

| Métrique | Objectif (fixé en fin de phase 1) | Résultat |
|---|---|---|
| Taux de segmentation exacte | à définir | validation : 19/27 (70,4 %) |
| Character accuracy | à définir | validation alignée et classes présentes : 66/131 (50,4 %) |
| Exact match accuracy | à définir | validation alignée et classes présentes : 1/17 (5,9 %) |
| Matrice de confusion | analyse des erreurs | JSON validation notebook 04; zéro correct sur 5, 8, 9, a et d dans ce petit lot |

## 3.5 Critères de sortie

- [ ] Rectification testée sur plaques inclinées
- [ ] Formats de plaques documentés et gérés par le `Validator`
- [ ] Segmenteur testé sur les cas réels (flou, nuit, caractères collés)
- [ ] SVM évalué séparément sur un jeu de test de caractères découpé par plaque
- [ ] Seuils `low_confidence` et `not_recognized` définis et documentés
- [ ] Aucun import de `ultralytics` dans ce module

## Exécution et données attendues

Le notebook `notebooks/04_recognition_experiments.ipynb` pilote l'inspection des crops et les expériences. L'environnement se prépare avec `uv sync --all-groups`, puis le noyau Jupyter `M-ALPR (uv)`.

Le manifeste de caractères attendu est `data/processed/characters/manifest.csv`, avec les colonnes `plate_id,split,image_path,label`. Les chemins d'image sont relatifs au dossier du manifeste. `plate_id` doit rester dans un seul split. Pour mesurer le taux de segmentation exacte, `plates.csv` fournit les crops source avec `plate_id,split,image_path`, alignés sur les mêmes groupes. Les expériences sont pilotées par `notebooks/04_recognition_experiments.ipynb`; les modules Python portent l'implémentation appelée par ce notebook et l'API.

```bash
uv run python -m ml.recognition.train_svm
uv run python -m ml.recognition.evaluate
uv run pytest -q tests/test_recognition.py tests/test_architecture.py
```

La configuration V1 approuvée se trouve dans [`../configs/plate_formats.yaml`](../configs/plate_formats.yaml) et [`../configs/character_classes.yaml`](../configs/character_classes.yaml). La décision et ses limites sont consignées dans [`phase_3_formats_v1.md`](phase_3_formats_v1.md). Un SVM HOG candidat a été entraîné sur les glyphes isolés du Drive connexe UM6P et peut afficher des propositions non vérifiées dans `notebooks/08_data_gap_resolution.ipynb`. Un premier lot de transcriptions de plaques a été saisi visuellement dans `data/review/plate_transcriptions.csv`, sans ouvrir le split test. Le manifeste contient 152 caractères train (20 plaques) et 146 caractères validation (19 plaques); 26 plaques train et 27 validation ont une transcription humaine, les cas non alignés restent en revue. Le SVM candidat est entraîné avec `class_weight=balanced` et `GroupKFold` par plaque. Mesures de validation : CV équilibrée 0,4604; segmentation exacte 19/27 (70,4 %); accuracy caractère 50,4 %; exact match 1/17 (5,9 %). Aucun seuil n'atteint la précision cible de 95 %, donc aucun modèle de production n'est chargé par l'API. Les limites et classes absentes du train sont dans [`phase_status.md`](phase_status.md).


## État mesuré sur les données locales (17 décembre 2026)

Les annotations humaines restent limitées et ne sont pas considérées comme une vérité terrain officielle. Sur 27 plaques de validation transcrites visuellement, le segmenteur renvoie le nombre exact pour 19 (70,4 %). Parmi les 17 plaques alignées et dont toutes les classes existent au train, l'accuracy caractère est 50,4 % et l'exact match 1/17. Le meilleur seuil de confiance permettant encore cinq plaques acceptées ne donne que 20 % de précision; la cible configurée de 95 % n'est pas atteinte.

Cas par condition : les deux exemples de faible lumière transcrits ont une segmentation exacte de 0/2; le seul exemple nuit transcrit est mal segmenté; les deux exemples flous et l'exemple incliné n'ont pas de transcription complète fiable, donc seules les sorties brutes du segmenteur (0, 9 et 8 segments) sont rapportées. Sur train, le cas de caractères fusionnés donne 7 segments pour 8 caractères. Ces effectifs ne permettent pas une généralisation.


## Dernière expérience : correction des alignements (suite du 17 décembre 2026)

Le notebook `11_segmentation_annotation_retraining.ipynb` est le point d'entrée de la reprise. Il traite seulement train/validation et ne régénère aucun split. Les sorties anciennes ci-dessus constituent l'historique; les chiffres suivants les remplacent pour ce candidat.

- Cinq transcriptions train ajoutées après inspection visuelle : 31 train et 27 validation renseignées au total. Neuf alignements suspects sont exclus même si le compte des segments correspond. Ces lectures de l'assistant restent à relire par l'équipe.
- Deux plaques train ont des boîtes de caractères revues localement (séparateur exclu), dans `data/review/manual_character_boxes.csv`. Une empreinte du prétraitement impose une nouvelle revue si les pixels changent. Ces boîtes ne sont utilisées ni sur validation ni à l'inférence.
- Manifeste régénéré : 136 caractères train / 18 plaques et 124 caractères validation / 16 plaques. La classe `waw` possède désormais un exemple train; `j` et `w` restent absentes. Ce support demeure insuffisant.
- SVM : C=100, gamma=0.001; balanced accuracy GroupKFold train 0,8181. Validation sur les 16 plaques alignées : accuracy caractère 95/124 (76,6 %), exact match 5/16 (31,25 %). Sur toutes les 27 plaques transcrites, exact match bout en bout : 5/27 (18,5 %).
- Régression à corriger : le filtrage des séparateurs choisi sur train ramène la segmentation exacte validation à 16/27 (59,3 %), contre 19/27 auparavant. Il ne permet pas de déclarer le segmenteur corrigé sur toutes les plaques. Aucun réglage supplémentaire n'a été choisi en consultant le test.
- La calibration à 95 % échoue toujours. Le candidat reste local, sans promotion dans l'API. La hausse d'accuracy caractère est conditionnée à l'alignement; elle ne suffit pas à valider le système.
- Régression de cache corrigée : les PNG candidats sont réécrits lors de la régénération; les alignements marqués à revoir n'entrent plus automatiquement dans le SVM.
- Vérification exécutée : `87 passed, 4 warnings in 5.66s`; Ruff : `All checks passed!`. Le test d'architecture est inclus. Aucun crop test n'a été ouvert pour cette expérience.


## Correction de la régression et enrichissement train — dernière mesure

Le notebook 11 a été exécuté après correction. La polarité est choisie avant le filtre des séparateurs; le filtre ne retire rien d’un compte déjà plausible de 7–8 glyphes. Cela préserve les formes ambiguës (1, أ, barre). Les seuils restent dans `configs/recognition.yaml`. Le test synthétique vérifie que retirer une barre ne change pas les pixels du premier plan.

21 transcriptions train supplémentaires ont été lues visuellement, sans proposition OCR; elles restent à relire par l’équipe. Au total : 52 transcriptions train et 27 validation. Un alignement fusionné supplémentaire est exclu. 13 découpages train supplémentaires ont été corrigés visuellement, soit 15 plaques avec boîtes locales revues. Aucune boîte manuelle n’est utilisée sur validation ou à l’inférence. Ni transcription identique train/validation ni doublon textuel dans les transcriptions train n’a été trouvé; cela ne prouve pas l’absence de toutes les vues d’un même véhicule.

| Mesure validation | Avant | Après |
|---|---:|---:|
| Segmentation exacte, mêmes 27 plaques | 16/27 (59,3 %) | 21/27 (77,8 %) |
| Lecture complète, mêmes 27 plaques | 5/27 (18,5 %) | 9/27 (33,3 %) |

Le manifeste contient désormais 245 caractères train sur 32 plaques et 162 caractères val sur 21 plaques. Le candidat SVM retenu par GroupKFold train utilise C=1, gamma=0.1; balanced accuracy CV : 0,8907. L’accuracy caractère validation est 113/154 (73,4 %) sur 20 plaques alignées dont toutes les classes existent au train, avec 9/20 lectures complètes. Le dénominateur a augmenté : ne pas comparer directement ce pourcentage aux 95/124 de l’expérience précédente.

La meilleure précision de seuil ayant au moins cinq plaques acceptées est 87,5 %, sous la cible configurée de 95 %. Le seuil n’est pas calibré et le modèle n’est pas promu dans l’API. `j` et `w` restent absentes du train; `waw` n’a qu’un exemple. Les données restent trop peu nombreuses pour une validation de production.

Les rapports locaux sont `manual_validation_metrics.json` et `conservative_separator_comparison.json`, sous `data/processed/recognition/`. Le second conserve les empreintes de la configuration, du manifeste et des poids. Aucun split n’a été régénéré et aucun crop test ouvert. Les prévisualisations de revue ont été supprimées.

Vérifications exécutées : `89 passed, 4 warnings in 6.43s`; `ruff` : `All checks passed!`. Le test d’architecture est inclus.


## Expérience 12 — enrichissement, alternatives HOG/SVM et précision corrigée

**La cible de 95 % n’est pas atteinte.** Le notebook `12_recognition_improvement.ipynb` a été exécuté de bout en bout. Il ajoute 19 transcriptions train, corrige une lecture après zoom, exclut un alignement suspect et ajoute neuf découpages train revus. Total local : 71 plaques train transcrites et 27 validation; 24 plaques train avec boîtes manuelles. Ces annotations de l’assistant restent à relire par l’équipe.

Le manifeste final contient 322 caractères train sur 42 plaques et 162 caractères validation sur 21 plaques. Le jeu test n’a pas été ouvert; les empreintes des trois manifestes de splits sont vérifiées inchangées. Les contrôles par plaque et les variantes synthétiques sont regroupés avant augmentation : aucune rotation d’un caractère d’un pli validation n’entre dans le pli train.

Trois fenêtres OpenCV sont comparées sur train avec le compte exact et l’IoU des boîtes revues, en pénalisant les composants supplémentaires. Le bloc 31 reste retenu. Le centrage avec marges et les rotations de ±3° sont comparés au HOG de base, avec les mêmes plis train; la sélection privilégie l’exact match plaque de `argmax(predict_proba)`, comme l’inférence. Le modèle retenu reste le HOG de base, C=10, gamma=0.1; CV train : exact match 0,6190, balanced accuracy 0,8872. Ces scores sont des scores de sélection et ne constituent pas une mesure indépendante.

**Correction du protocole :** le seuil est désormais mesuré sur toutes les sorties que le pipeline accepterait, y compris une lecture de longueur erronée ou une classe absente du modèle. L’ancien calcul conditionnait la précision à l’alignement et au support des classes. Ses précisions sélectives historiques ne sont pas directement comparables aux nouvelles. Un test de régression couvre précisément une lecture acceptée de sept caractères pour une vérité terrain de huit. Le cas sans aucun caractère évaluable produit une matrice de confusion vide sans interrompre le rapport.

Sur les mêmes 27 crops de validation : segmentation exacte **21/27 (77,8 %)**; accuracy caractère **113/154 (73,4 %)** sur les 20 plaques alignées dont les classes sont connues; lecture complète **8/27 (29,6 %)**. L’ajout de données ne donne donc pas de gain de lecture complète sur ce petit lot (9/27 auparavant).

| Politique de lecture sélective (diagnostic validation) | Correctes / acceptées | Précision | Couverture des 27 plaques |
|---|---:|---:|---:|
| SVM retenu + seuil | 5/6 | 83,3 % | 22,2 % |
| Accord entre trois seuillages | 6/7 | 85,7 % | 25,9 % |
| Moyenne des probabilités de trois SVM | 7/8 | 87,5 % | 29,6 % |
| Accord strict des trois SVM | 5/6 | 83,3 % | 22,2 % |

Les seuils sont balayés sur la validation réutilisée pour le développement, avec au moins cinq acceptations. Ils sont descriptifs. Même le meilleur résultat 7/8 a un intervalle de Wilson descriptif à 95 % d’environ [52,9 %, 97,8 %]; il ne démontre pas une précision de production de 95 %. Aucune variante ni nouveau seuil n’est promu dans l’API.

**Priorités :** faire relire les annotations, enrichir les lettres absentes `j` et `w` et les faibles supports (`waw` : 1, `h` : 4, `d` : 5 dans le train aligné), puis prévoir une calibration groupée sur davantage de plaques. Le notebook recommande également une revue locale via CVAT et des essais OpenCV sur les caractères fusionnés/points des lettres. Aucun OCR deep learning n’est ajouté.

Résultats et empreintes : `data/processed/recognition/experiment12_summary.json`, `feature_augmentation_train_selection.json`, `manual_validation_metrics.json`, `multithreshold_agreement_validation.json` et `ensemble_validation_diagnostic.json`. Les aperçus de plaques générés pour la revue ont été supprimés; le notebook livré conserve uniquement des sorties numériques.

Vérification exécutée : `92 passed, 4 warnings in 6.21s`; Ruff : `All checks passed!`. Les avertissements portent sur `SVC(probability=True)`.


## Dernière reprise — CVAT local et calibration groupée

CVAT Community v2.86.0 est installé et répond sur **http://localhost:8082**. L’installation est isolée dans `infrastructure/cvat/compose.yaml`, avec un port hôte lié à `127.0.0.1`; tous les volumes de données sont sous `data/cvat/`. Le SDK est épinglé par uv (`annotation`). Les images serveur/UI officielles nécessitent l’émulation amd64 sur le Mac M1. L’interface et l’API ont répondu HTTP 200.

Le notebook **13** installe les services de façon idempotente, prépare le train, crée la tâche locale et exporte les annotations. La tâche `http://localhost:8082/tasks/1` contient **41 crops train et 233 boîtes de caractères**. Les identifiants restent dans `.env` (`CVAT_ADMIN_USERNAME`, `CVAT_ADMIN_PASSWORD`). Les préannotations sont marquées `assistant_pending` : zéro frame n’est encore marquée `human_checked`. La revue visuelle de l’assistant ne constitue pas une certification humaine. Le notebook importe uniquement les frames explicitement approuvées par l’équipe, valide les classes/boîtes/pixels/format et sauvegarde les CSV avant écriture; val et test sont refusés à l’import. Les rectangles sous-pixel sont quantifiés pour rester utilisables comme slices NumPy.

Huit transcriptions train rares ont été ajoutées à l’œil : deux `و`, une `ه` et cinq `د`. Sept de leurs découpages sont alignés manuellement; un cas demeure en revue. Total des transcriptions : **79 train, 27 validation, zéro test**. Le manifeste final fournit **373 caractères train de 49 plaques**, avec `waw` : 3, `h` : 5 et `d` : 8. `j` et `w` restent absentes; les formats non approuvés n’ont pas été ajoutés.

Le notebook **14** réentraîne le SVC (C=10, gamma=0.1, poids de classes équilibrés) et compare ses probabilités natives à une calibration sigmoid explicite. La calibration utilise trois plis StratifiedGroupKFold de plaques train entières, graine 42; toutes les classes sont présentes de chaque côté des plis, sans recouvrement des plaques. Les poids, paramètres, rapports, seuil et configuration candidat sont journalisés dans MLflow et sauvegardés localement. Le split test n’est pas ouvert et les manifestes de splits sont vérifiés inchangés.

Sur les 27 crops validation annotés : segmentation exacte **21/27 (77,8 %)**. Le candidat à calibration groupée atteint **6 lectures correctes sur 6 acceptées (100 % empirique)** au seuil **0,62**, avec une couverture de **6/27 (22,2 %)**. Les lectures complètes avant le filtre de confiance sont **8/27**; l’accuracy caractère sur les plaques alignées évaluables est **74,0 %**. Le SVC natif atteint également 6/6 acceptées au seuil 0,36 et 9/27 lectures complètes. La calibration explicite groupe les plaques correctement, mais ne démontre pas à elle seule un gain d’accuracy.

**La cible de précision sélective est atteinte empiriquement sur ce petit lot, sans validation de production.** La validation a servi plusieurs fois au développement; pour 6/6, l’intervalle de Wilson descriptif à 95 % est environ [61,0 %, 100 %]. Les annotations restent à relire par l’équipe. Le modèle demeure candidat et n’est pas chargé automatiquement par l’API.

Le candidat figé est `models/recognition/svm_hog_group_calibrated_candidate.joblib`, avec `configs/recognition_group_candidate.yaml` et son empreinte. Le vrai `SVMRecognizer` a été contrôlé sur les crops bruts validation : 6 `completed`, tous corrects, 4 `low_confidence` et 17 `not_recognized`. Une divergence existante a été corrigée : le reconnaisseur applique désormais la rectification puis l’amélioration configurées avant segmentation, comme l’entraînement et l’évaluation. Aucun traitement n’est forcé à retourner une plaque.

Les notebooks 13 et 14 ont été exécutés de bout en bout. Les sorties conservées sont numériques; aucun pixel de plaque ni secret n’est embarqué. Les aperçus temporaires de revue ont été supprimés. Rapports locaux : `group_calibration_training.json`, `group_calibration_comparison.json`, `group_calibrated_recognizer_smoke.json` et `cvat_group_calibration_summary.json`, sous `data/processed/recognition/`.

Vérifications exécutées : **`100 passed, 4 warnings in 6.76s`**; Ruff : **`All checks passed!`**; composition Docker CVAT valide. Les tests couvrent l’architecture YOLO, le prétraitement cohérent et le rejet de corrections CVAT hors train ou incohérentes.


## Revue CVAT et couverture — expérience précédente

Les notebooks **15 à 20** ont été exécutés dans l’ordre, via `uv run --all-groups jupyter nbconvert --to notebook --execute notebooks/<nom>.ipynb`. Le notebook 15 corrige la tâche initiale; 16 prépare le lot; 17 applique la revue visuelle; 18 mesure la fenêtre proportionnelle; 19 revient à la fenêtre historique; 20 fige et contrôle le candidat. Les fichiers de revue restent locaux sous `data/review/cvat/`.

- CVAT tâche 1 : 38 frames corrigées, dont sept sans boîtes auparavant; 41 frames et 282 boîtes au total. Tâche 2 : 26 nouvelles plaques train transcrites, dont 15 alignements revus utilisables; 11 alignements restent exclus. La tâche 2 contient 121 boîtes, comprenant aussi les propositions non approuvées. Les tags restent `assistant_pending`, zéro `human_checked` : ces lectures de l’assistant doivent encore être relues par l’équipe.
- Total : 105 transcriptions train, 27 validation, zéro test. Le manifeste final contient 515 caractères issus de 68 plaques train et 162 caractères de 21 plaques validation. Supports train : `waw` 4, `h` 7, `d` 12; `j` et `w` toujours absentes. Aucun exemple de ces deux classes n’a été inventé.
- La fenêtre adaptative proportionnelle à la hauteur, choisie sur la géométrie train, régresse de 21/27 à 19/27 segments exacts en validation sans gain de couverture. Elle reste une expérience; la configuration finale conserve le bloc 31 avec ratio de hauteur 0. Les boîtes manuelles servent au train uniquement; validation et inférence utilisent la segmentation automatique.
- SVM réentraîné sur CPU : C=10, gamma=0.1, `class_weight=balanced`; calibration sigmoid avec trois plis train de plaques entières, graine 42. Paramètres issus de la précédente sélection train, sans nouvelle recherche sur test. Modèle et rapports journalisés dans MLflow.

| Mesure sur les mêmes 27 plaques validation | Candidat précédent | Nouveau candidat |
|---|---:|---:|
| Segmentation : compte exact | 21/27 | 21/27 |
| Lectures acceptées correctes / acceptées | 6/6 | 8/8 |
| Précision sélective observée | 100 % | 100 % |
| Couverture | 22,2 % | 29,6 % |
| Lecture complète avant rejet par confiance | 8/27 | 9/27 |

Le seuil du nouveau candidat est **0,49**. Le vrai `SVMRecognizer`, à partir des crops bruts validation, confirme 8 `completed` corrects, 3 `low_confidence` et 16 `not_recognized`. L’accuracy caractère sur les plaques automatiquement alignées avec classes connues est 115/154 (74,7 %). La cible de 95 % est satisfaite **empiriquement sur les acceptations de cette validation réutilisée**, sans garantie de production : intervalle de Wilson descriptif pour 8/8 ≈ [67,6 %, 100 %].

Le candidat est `models/recognition/svm_hog_cvat_coverage_candidate.joblib`, configuré par `configs/recognition_coverage_candidate.yaml` avec son SHA-256. Il n’est pas promu dans l’API; le checkpoint précédent reste disponible pour retour arrière. Rapports : `cvat_coverage_summary.json`, `coverage_fixed_calibration_comparison.json`, `coverage_recognizer_smoke.json` sous `data/processed/recognition/`. Les manifestes de splits ont été vérifiés inchangés pendant les runs; aucun crop test n’a été ouvert.

La validation indépendante reste à faire après relecture des annotations et ajout de davantage de plaques, notamment `j`/`w`, nuit, flou et caractères fusionnés. Les prévisualisations temporaires sont supprimées; les images nécessaires aux tâches CVAT sont conservées localement.

Vérifications de cette reprise : `uv run --all-groups pytest -q` → **`107 passed, 4 warnings in 7.23s`**, architecture incluse. Les quatre avertissements signalent la dépréciation de `SVC(probability=True)` dans scikit-learn. `uv run --all-groups ruff check src ml backend tests` → `All checks passed!`. Le contrôle Ruff global incluant les notebooks reste en échec (133 constats dans 19 fichiers, notamment imports, `exec` et noms définis dynamiquement); rapport local `data/processed/recognition/ruff_global_findings.json`. Les six notebooks 15–20 ont été exécutés et leur syntaxe/JSON vérifiés, sans erreur de cellule ni image embarquée.


## Revue des onze alignements restants — historique

Les notebooks **21–24** ont été exécutés de bout en bout : corrections CVAT, réentraînement avec paramètres antérieurs, nouvelle grille train, puis contrôle du vrai reconnaisseur. Commande générique : `uv run --all-groups jupyter nbconvert --to notebook --execute notebooks/<nom>.ipynb`.

**Les onze cas ont été revus, dont dix utilisables en V1.** Une ancienne transcription de l’assistant contenait un chiffre saisi deux fois; le crop montre seulement quatre chiffres avant la lettre. Le texte et les sept rectangles correspondants ont été corrigés dans CVAT, mais ce cas reste `uncertain`, hors du format V1 approuvé, et exclu du SVM. Aucun cinquième chiffre ni nouveau format n’a été inventé. Les dix autres cas sont alignés et ajoutés au train. Les CSV ont été sauvegardés; les annotations humaines restent protégées.

La tâche CVAT 2 compte maintenant **26 crops et 198 boîtes**, avec 25 tags `assistant_pending` et un `uncertain`; zéro `human_checked`. Les boîtes des 26 crops ont donc été revues par l’assistant; une seconde lecture par l’équipe reste requise. Les propositions automatiques non relues des onze cas ont été remplacées. Les preuves locales sont `data/review/cvat/coverage_v2/remaining_review/{plan,before,after,applied,live_verified}.json`.

Le manifeste contient **592 caractères issus de 78 plaques train**, contre 515/68 auparavant; validation inchangée : 162 caractères/21 plaques alignées parmi les mêmes 27 plaques transcrites. Il reste 105 transcriptions train au total, dont le cas hors V1 corrigé; zéro transcription test. Supports train : `waw` 4, `h` 8, `d` 12; `j` et `w` restent absentes.

La grille `C/gamma` de la config a été réévaluée avec cinq plis de plaques train entières. Le choix train est **C=10, gamma=scale**, poids équilibrés, HOG et segmentation inchangés. Exact match CV train : 57/78 (73,1 %), balanced accuracy moyenne 91,4 %; ce sont des estimations de sélection, pas des mesures indépendantes. La calibration sigmoid utilise trois plis train groupés, graine 42, toutes les classes présentes de chaque côté.

| Mesure sur les mêmes 27 plaques validation | Référence notebook 20 | Nouveau candidat |
|---|---:|---:|
| Segmentation : compte exact | 21/27 | 21/27 |
| Lecture complète avant rejet | 9/27 | 9/27 |
| Lectures acceptées correctes / acceptées | 8/8 | 8/8 |
| Précision sélective observée | 100 % | 100 % |
| Couverture | 29,6 % | 29,6 % |
| Seuil | 0,49 | 0,43 |

**Pas de gain mesurable de couverture.** Le vrai `SVMRecognizer` confirme 8 `completed` corrects, 3 `low_confidence`, 16 `not_recognized`. L’accuracy caractère conditionnelle aux plaques alignées/classes connues est 114/154 (74,0 %, contre 115/154 auparavant). Les nouvelles annotations ne suffisent donc pas à améliorer la lecture sur ce petit lot.

Le nouveau modèle reste disponible comme expérience dans `models/recognition/svm_hog_cvat_remaining_candidate.joblib`, avec `configs/recognition_remaining_candidate.yaml` et SHA-256. **Le candidat précédent reste la référence**, sans remplacement de sa configuration ni promotion dans l’API. Les poids précédents ont aussi été sauvegardés dans `models/recognition/checkpoints/before_remaining_review.joblib`.

La cible de 95 % est satisfaite seulement empiriquement sur les huit acceptations de cette validation réutilisée; pour 8/8, l’intervalle de Wilson descriptif à 95 % reste ≈ [67,6 %, 100 %]. Aucun seuil ne garantit 95 % en production. Les manifestes des trois splits sont vérifiés identiques à la reprise précédente; aucune image test n’a été ouverte. Les annotations val/test sont vérifiées inchangées, et aucun texte identique train/val n’est présent dans les transcriptions locales.

Rapports sous `data/processed/recognition/` : `remaining_train_grid_selection.json`, `remaining_reselected_calibration_training.json`, `remaining_reselected_calibration_comparison.json`, `remaining_recognizer_smoke.json`, `cvat_remaining_summary.json`. Paramètres, modèles et rapports sont enregistrés dans MLflow. Les sorties des notebooks sont numériques, sans pixels ni secrets; les aperçus temporaires ont été supprimés.

Pour poursuivre sans surajuster davantage cette validation : faire relire les annotations, collecter des plaques avec `j`/`w` et les lettres peu représentées, améliorer la segmentation des six échecs de compte, puis constituer un lot de calibration distinct du test réservé. La prise en charge d’un numéro à quatre chiffres nécessite une validation explicite de format par l’équipe; elle n’est pas activée ici.

Vérification : `uv run --all-groups pytest -q` → **`107 passed, 4 warnings in 7.16s`**, architecture incluse. Les avertissements portent sur la dépréciation de `SVC(probability=True)`; le contrat actuel est conservé.


## Extension V2 et nouveau lot de calibration — historique

L’équipe a explicitement approuvé les numéros de **2 à 5 chiffres**, suivis d’une lettre déjà approuvée et de 1–2 chiffres de province, sur une ligne. `configs/plate_formats.yaml` version 2 applique cette extension, sans ajouter les formats anciens, multilignes, WW ou M. La décision répond aux exemples observés; elle ne prétend pas décrire tous les formats marocains. Les longueurs 1 et 6 restent rejetées par des tests.

Les notebooks **25–30** ont été exécutés : sélection figée des lots, transcription train/CVAT, revue des rectangles, sélection de segmentation et SVM sur train, nouvelle calibration, puis intégrité et conditions visuelles. Les CSV, archives, images CVAT et rapports restent locaux. Le workflow utilise `uv`; aucune transcription OCR automatique ni YOLO caractères n’a été ajouté.

- **34 nouvelles transcriptions train**, dont une corrigée après agrandissement et une lettre ambiguë explicitement exclue du SVM. Une proposition en doublon textuel est écartée. Total : **139 transcriptions train**. Parmi ce lot, **14 alignements** sont revus dans CVAT; les autres restent en revue. Le cas antérieur à quatre chiffres est réactivé après l’accord de format, avec ses sept boîtes relues; son tag CVAT repasse `assistant_pending`, sans certification humaine.
- **704 caractères sur 93 plaques train**, contre 592/78. Supports rares : `waw` 5, `h` 8, `d` 12. Aucun nouveau `j`/`w` fiable n’a été trouvé dans le lot inspecté : ces classes restent absentes du train et ne sont pas synthétisées sous une fausse provenance réelle.
- CVAT tâche **3** : extension train; tâche **4** : 32 crops de calibration avec tags de transcription ou `uncertain`. Toutes les lectures de l’assistant restent `human_verified=False` et nécessitent une relecture par l’équipe.
- Conditions visuelles annotées sur train : 8 exemples d’inclinaison, 4 de faible lumière et 2 de flou. Les crops sombres ne sont pas étiquetés nuit sans preuve suffisante; aucun nouvel exemple nuit n’est confirmé dans cette extension. Ces conditions incluent des crops dont la lecture reste en revue.
- Deux améliorations de segmentation sont comparées à la base sur la géométrie train : rattachement de petits points/hamzas et hauteur minimale de caractères abaissée. Toutes deux dégradent le score train, donc **elles ne sont pas activées**. La régression n’est pas masquée par un réglage sur calibration. Le code de rattachement est optionnel, désactivé par défaut et couvert par un test de non-fusion du voisin.
- Grille SVM et calibration sur groupes de plaques train uniquement : C=10, gamma=0.01; poids équilibrés et calibration sigmoid en trois plis, graine 42. Le fichier `expansion_precalibration_frozen.json` conserve le modèle, la configuration et leurs empreintes avant l’évaluation du nouveau lot.

### Ancienne validation de développement

Sur les mêmes **27 plaques**, segmentation exacte **21/27**, lecture complète avant rejet **9/27** pour le modèle groupé. La calibration sur cette validation réutilisée accepte **8/27**, toutes correctes : précision observée 100 %, couverture **29,6 %**, inchangée. Ces chiffres ne constituent pas une évaluation indépendante.

### Nouveau lot réservé avant inspection

**32 crops val sans transcription antérieure** ont été réservés par tirage déterministe, sans filtre de qualité et avec une plaque par image. Ils n’entrent pas dans le manifeste de caractères ni dans la sélection du SVM. Les textes de calibration restent dans un fichier distinct du CSV des expériences. Aucun conflit textuel avec les transcriptions existantes n’est trouvé, sans prétendre exclure toutes les vues d’un même véhicule.

**21 transcriptions sont lisibles; 11 restent illisibles ou ambiguës.** Les 32 restent au bilan de couverture. Une lecture acceptée sans vérité disponible serait comptée non confirmée dans la précision prudente, jamais comme correcte.

| Politique sur le nouveau lot de 32 crops | Acceptées | Correctes confirmées | Couverture | Précision confirmée |
|---|---:|---:|---:|---:|
| Ancienne référence, règles V1 et seuil 0,49 | 2 | 2 | 6,25 % | 100 % sur 2 |
| Mêmes poids/seuil, règles V2 | 3 | 2 | 9,38 % | 66,7 % |
| Nouveau SVM V2, sans rejet par confiance | 3 | 1 | 9,38 % | 33,3 % |

**Aucun seuil admissible à 95 % avec au moins cinq acceptations n’est trouvé.** Le nouveau modèle n’a que trois sorties au format valide sur ce lot. Au seuil diagnostic 0,66, il ne reste qu’une lecture correcte acceptée; cela ne suffit pas à calibrer un modèle. Les faibles résultats révèlent la difficulté du lot et la fragilité de la validation de développement, pas un gain de couverture. Une baisse du seuil ne résout pas ces erreurs.

`configs/recognition_expansion_candidate.yaml` porte `threshold_calibrated: false`, `status: uncalibrated_experiment`, `production_validated: false`; le seuil technique de 1,0 évite une utilisation confiante de ce candidat non calibré. **Aucun modèle n’est promu dans l’API et les poids précédents restent conservés.** Le modèle précédent ne garantit pas davantage 95 % sous les nouvelles règles V2.

Le lot de 32 est désormais utilisé pour calibrer et diagnostiquer; il ne doit plus être présenté comme un futur jeu d’évaluation indépendant. Une nouvelle itération devra disposer d’un autre lot de calibration et, à la fin seulement, du test réservé. Les trois manifestes de splits sont vérifiés inchangés; aucun crop test n’est ouvert et aucune transcription test n’est renseignée.

Rapports sous `data/processed/recognition/` : `expansion_segmentation_train_selection.json`, `expansion_train_grid_selection.json`, `expansion_calibration_training.json`, `expansion_calibration_comparison.json`, `expansion_precalibration_frozen.json`, `expansion_new_calibration.json`, `expansion_summary.json`. Les paramètres, poids et rapports du candidat sont journalisés dans MLflow.

**Restant à faire :** relecture humaine, alignements encore en revue, exemples fiables de `j` et `w`, davantage de crops lisibles en haute résolution et de nuit, segmentation des caractères fusionnés, nouvelle calibration sans réutiliser ce lot pour revendiquer une évaluation finale. Le travail de l’assistant ne peut pas être étiqueté comme une validation humaine.

Vérification exécutée : `uv run --all-groups pytest -q` → **`114 passed, 4 warnings in 14.35s`**, architecture incluse; `uv run --all-groups ruff check src ml backend tests` → **`All checks passed!`**. Les avertissements concernent la dépréciation de `SVC(probability=True)`. Le lint global des notebooks conserve les limites signalées précédemment; les notebooks 25–30 sont exécutés et leur syntaxe/JSON vérifiés.


## Reprise actuelle — bilan du projet

Le bilan complet mesuré est dans [`../PROJECT_REVIEW.md`](../PROJECT_REVIEW.md), produit par le notebook 40 à partir du notebook 39. Les nombres ci-dessous remplacent les anciennes métriques pour la reprise actuelle; les sections suivantes restent historiques.

- Tâche CVAT 3 terminée pour les 33 plaques lisibles : 19 alignements supplémentaires corrigés, un glyphe ambigu toujours exclu. Au total CVAT : 133 frames, 727 rectangles, zéro `human_checked` au contrôle.
- Données du candidat retenu : **846 caractères réels sur 112 plaques train**, plus **540 glyphes synthétiques OFL**; les 162 caractères val de 21 plaques restent séparés. Le candidat réel/synthétique est retenu par CV sur plaques train réelles, C=10, gamma=scale, calibration sigmoid par groupes.
- Nouvelle archive installée : **101 567 fichiers image de caractères**, 63,5 Mio, 19 dossiers de classe; licence `À VÉRIFIER`, aucune licence incluse trouvée, archive exclue du train. Ce n’est pas le jeu officiel UM6P des 705 plaques OCR.
- Segmentation : nouvelles variantes de projection, rectification, redressement Hough et regroupement en ligne testées. Certaines augmentent le compte exact train mais régressent sur les lectures de développement : elles ne sont pas activées dans le candidat retenu. Le transport des boîtes par homographie garde l’entraînement et l’inférence dans le même repère.
- Décodage optionnel par positions autorisées implémenté et testé, probabilités non renormalisées; aucun gain retenu, option désactivée pour le candidat.
- Ancien lot de 27 : **9/9 lectures acceptées correctes**, couverture **33,3 %**, seuil 0,53; segmentation 21/27. Ce résultat n’est pas une mesure de production.
- Au même seuil sur l’ancien lot difficile de 32 : 2 acceptations, une seule correcte. Les métriques du petit lot facile ne doivent pas être présentées comme précision globale.
- Calibration conjointe des **59 crops** déjà utilisés (48 transcriptions lisibles, 11 ambiguës/illisibles maintenues au dénominateur) : seuil **0,69**, **7/7 acceptations confirmées correctes**, couverture **11,9 %**. Le minimum de cinq acceptations est respecté; aucun taux de production de 95 % n’est établi. L’objectif de 80 % n’est pas atteint.
- Candidat prudent : `configs/recognition_recovery_joint_candidate.yaml`; référence expérimentale sur le seul lot 27 : `configs/recognition_recovery_candidate.yaml`. Aucun `models/recognition/svm.joblib` de production ni promotion API.
- API localhost:8000 non joignable au relevé. Seul le projet Compose CVAT du dépôt est actif; les anciens contrôles PostgreSQL/MinIO/Celery ci-dessous restent historiques.
- Test OCR non consulté pendant les corrections; trois manifestes de splits inchangés. Les métriques de détection test de phase 2 sont lues dans le rapport déjà produit, pas recalculées.

Vérification exécutée : `124 passed, 4 warnings in 6.25s`; architecture incluse. Ruff : `All checks passed!` sur `src ml backend tests`. Les notebooks 31–40 sont exécutés; les variantes régressives restent explicitement expérimentales. Blocages principaux : qualité/volume de transcriptions réelles, segmentation/lecture des crops difficiles, classes réelles j/w absentes, licences des archives, relecture humaine et évaluation indépendante.


## Lots train parallèles — préparation opérationnelle

Les **1 248 crops train sans transcription** sont désormais préparés avec quatre threads et chargés dans la [tâche CVAT 5](http://localhost:8082/tasks/5), **20 jobs distincts**, groupes et plaques sans chevauchement. Les jobs restent à attribuer aux annotateurs. Le notebook 41 est idempotent; le notebook 42 fournit l’import centralisé sous verrou, sauvegardes et contrôle des annotations `human_checked`.

Il s’agit de préparation : **zéro nouvelle transcription importée**, modèle et métriques inchangés. Les 139 transcriptions train et le manifeste réel existant restent conservés; aucun test image/étiquette n’est ouvert. Configuration : `configs/parallel_annotation.yaml`. Documentation détaillée : `infrastructure/cvat/README.md`. Tests : `134 passed, 4 warnings in 9.70s`, architecture incluse; Ruff modules Python : `All checks passed!`.


## Premier lot annoté visuellement — notebook 43

Le [job CVAT 5](http://localhost:8082/tasks/5/jobs/5) (64 crops train) est affecté au compte technique existant. Le notebook `43_job05_visual_annotation.ipynb` a enregistré et relu via API **47 plaques `assistant_pending`, 348 rectangles**, et **17 plaques `uncertain`**. Parmi ces dernières : 10 lectures/glyphes ambigus et 7 doublons à résoudre, dont 2 correspondances avec la validation. Au total, 54 transcriptions candidates sont renseignées dans CVAT; elles ne sont pas des validations humaines. Les 19 autres jobs contiennent **1 184 crops non encore examinés**.

Le notebook 42 bloque également les transcriptions dupliquées entre train et validation/calibration, entre plaques train existantes et dans un même import (normalisation des alias Latin/arabe). Aucun déplacement de split n’a été effectué. Les cas en quarantaine ne doivent pas être approuvés avant résolution des groupes.

Le notebook 43 a été exécuté deux fois sans dupliquer les rectangles. Les modifications extérieures sont protégées; les sauvegardes et le plan restent dans `data/review/parallel_train_v1/job_5_review/`. L’assistant n’a marqué aucune plaque `human_checked`. Le notebook 42 exécuté ensuite a importé **0 plaque** : les trois CSV partagés sont inchangés (SHA-256 vérifiés). Aucun réentraînement ni nouvelle métrique n’est revendiqué. La suite est une relecture humaine, puis l’import des seules annotations approuvées et le réentraînement/calibration; le test reste fermé.

Vérification : `uv run --all-groups pytest -q` → `135 passed, 4 warnings in 7.69s` (architecture incluse). `uv run --all-groups ruff check src ml backend tests` → `All checks passed!`. Les avertissements concernent `SVC(probability=True)`.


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
