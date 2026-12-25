# CVAT local pour M-ALPR

## Reprise actuelle — revue des 556 incertains (notebooks 52–60)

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


Installation Community v2.86.0 dédiée à la revue du **train**. Le serveur et l’UI officiels utilisent l’émulation `linux/amd64` sur le Mac M1. La composition est réduite à huit services; aucun service d’inférence automatique n’est installé. Les ports applicatifs sont liés exclusivement à `127.0.0.1:8082`.

Depuis la racine du dépôt :

```bash
uv sync --all-groups
uv run jupyter lab
```

Exécuter `notebooks/13_cvat_local_annotation.ipynb`. Sa première cellule crée les secrets manquants dans `.env`, démarre les conteneurs et initialise l’administrateur sans afficher son mot de passe. Les identifiants sont `CVAT_ADMIN_USERNAME` et `CVAT_ADMIN_PASSWORD` dans `.env`. Le SDK `cvat-sdk==2.86.0` est géré par uv dans le groupe `annotation`.

- Interface : http://localhost:8082
- Tâche préparée : http://localhost:8082/tasks/1
- Données persistantes : `data/cvat/` (PostgreSQL, Redis, Kvrocks, images, clés et logs).
- Échanges de revue : `data/review/cvat/` (frames prétraitées, manifeste, export et sauvegardes).
- Références amont : `upstream.json` et `image_digests.json`. Les images installées et leurs digests y sont consignés.

Les fichiers de données restent dans le dépôt local et sont ignorés par Git. Aucune image test n’est chargée dans CVAT. Les conteneurs n’exposent pas directement PostgreSQL ou Redis sur l’hôte. Les actualités distantes et l’analytics CVAT sont désactivés dans cette composition.

## Revue

La tâche initiale contient désormais 41 crops train et 282 boîtes après les corrections du notebook 15. La tâche 2 contient 26 nouveaux crops train et 198 boîtes revues par l’assistant : 25 plaques V1 `assistant_pending`, une plaque corrigée hors V1 `uncertain`. Les onze derniers cas sont traités dans le notebook 21; les notebooks 22–24 réentraînent et contrôlent les candidats. La référence précédente est conservée car la couverture ne progresse pas. Les notebooks 16–20 préparent le lot, appliquent la revue de l’assistant puis réentraînent et contrôlent le candidat. Les préannotations viennent de lectures visuelles de l’assistant; `assistant_pending` ne signifie pas validation humaine.

1. Corriger les rectangles des caractères dans les pixels prétraités affichés. Exclure les séparateurs de plaque.
2. Dans le tag `plate_text`, corriger `transcription`, avec un jeton par caractère séparé par `|` dans l’ordre spatial gauche→droite. Exemple approuvé : `2|7|4|8|3|أ|4|9`.
3. Utiliser `human_checked` seulement après revue par l’équipe; choisir `uncertain` si la lecture reste ambiguë.
4. Réexécuter les cellules d’export et d’import du notebook 13. Elles vérifient le split train, les pixels de référence, les classes, les limites des rectangles et le format V1, puis sauvegardent les CSV avant toute écriture. Les coordonnées sont quantifiées pour les crops NumPy.
5. Réexécuter le notebook 14 pour réentraîner et recalibrer. Le split test reste fermé.

| Code de classe CVAT | Glyphe |
|---|---|
| `0`–`9` | Chiffres correspondants |
| `a` | أ |
| `b` | ب |
| `j` | ج |
| `d` | د |
| `h` | ه |
| `waw` | و |
| `w` | W latin |

La réexécution du notebook ne remplace pas les annotations d’une tâche déjà créée. Un changement du prétraitement doit faire l’objet d’une nouvelle revue des boîtes; les empreintes des pixels protègent cette correspondance.

## Commandes de service

```bash
docker compose --env-file .env -f infrastructure/cvat/compose.yaml up -d
docker compose --env-file .env -f infrastructure/cvat/compose.yaml ps
docker compose --env-file .env -f infrastructure/cvat/compose.yaml logs --tail 50 cvat_server cvat_worker
docker compose --env-file .env -f infrastructure/cvat/compose.yaml stop
```

Au premier démarrage, les images Docker doivent être téléchargées. Les démarrages serveur peuvent prendre du temps sous émulation. Le notebook attend au maximum cinq minutes que l’API réponde, puis peut être réexécuté. Éviter de supprimer `data/cvat/`, qui contient la revue et le compte local.

Documentation officielle : [installation Community](https://docs.cvat.ai/docs/administration/community/basics/installation/), [version épinglée](https://github.com/cvat-ai/cvat/releases/tag/v2.86.0).


## Extension V2 et calibration réservée

Les notebooks 25–30 portent la nouvelle itération. La tâche 3 contient les 34 nouvelles transcriptions train; 14 alignements sont relus et importés. Les autres restent en revue. La tâche 4 contient 32 crops de calibration réservés : 21 transcriptions lisibles et 11 tags uncertain. Aucun tag assistant_pending ne doit être présenté comme une validation humaine. Les CSV de calibration sont distincts du manifeste d’entraînement. Le cas court de la tâche 2 est réactivé après l’accord explicite de format 2–5 chiffres. Le candidat n’atteint aucun seuil admissible sur le nouveau lot et n’est pas promu dans l’API. Consulter `phases/phase_status.md` pour les résultats.


## Revue terminée du lot 3

Le notebook 31 corrige les 19 alignements restants : tâche 3, 34 frames, 247 rectangles; 33 frames assistant_pending et une uncertain. Les quatre tâches totalisent 133 frames et 727 rectangles, zéro human_checked au dernier contrôle. Le notebook 39 conserve un relevé via l’API locale. Les rectangles d’origine ne sont pas écrasés par les homographies expérimentales : le transport sert seulement à la préparation des glyphes d’entraînement. Le bilan actuel et les limites de couverture sont dans `PROJECT_REVIEW.md`.


## Préparation parallèle des crops train restants

La tâche **[5 — lots parallèles](http://localhost:8082/tasks/5)** contient **1 248 crops train**, répartis en **20 jobs** de 64 images maximum (18×64, un job de 63 et un de 33). Les groupes issus du manifeste de dédoublonnage ne traversent pas les jobs; chaque plaque apparaît une seule fois. Les anciens lots sont conservés. Les jobs sont **non attribués** : aucun annotateur ni compte utilisateur fictif n’est créé.

- `notebooks/41_parallel_train_annotation.ipynb` prépare les PNG avec **4 threads**, puis crée/vérifie la tâche et les jobs via le SDK CVAT. La préparation ne produit aucune transcription ni classe supposée correcte. Les nouvelles frames sont marquées `unannotated`. La sélection et les pixels sont figés pour permettre une reprise sans écraser les annotations.
- `notebooks/42_parallel_annotation_coordinator.ipynb` est l’unique écrivain des transcriptions, boîtes et manifeste de caractères. Il importe seulement les frames `human_checked`, valide texte/classes/rectangles/pixels, vérifie les révisions CVAT et protège les autres splits. Verrou interprocessus, empreintes des CSV, sauvegardes et journal récupérable empêchent les écritures concurrentes ou une publication partielle non détectée.
- Configuration : `configs/parallel_annotation.yaml`. Plan, liens et état local : `data/review/parallel_train_v1/{selection,manifest,task}.json` et `jobs.csv`. Ces fichiers et les images restent hors Git.

### Travail des annotateurs

1. Dans la tâche 5, ouvrir la liste des jobs et attribuer **un job à une personne**. Deux personnes ne doivent pas corriger le même job simultanément.
2. Ouvrir le job; corriger les rectangles et choisir les classes des caractères. Dans le tag `plate_text` déjà présent, saisir un jeton par caractère, séparé par `|`, en ordre spatial gauche→droite. Les glyphes arabes approuvés et leurs codes sont disponibles dans la configuration. Ne pas ajouter un deuxième tag de transcription pour la même frame.
3. Utiliser `assistant_pending` pendant une revue provisoire, `uncertain` si le texte reste illisible/ambigu, et `human_checked` seulement après une vraie revue humaine. Aucun algorithme ne doit certifier une annotation comme humaine.
4. Le coordinateur lance le notebook 42; les cas invalides restent dans `import_report.json` et ne sont pas entraînés. Après une nouvelle édition d’une frame approuvée, refaire sa revue avant réimport.
5. Réentraîner ensuite le SVM depuis les notebooks lorsque des annotations fiables ont effectivement été ajoutées. Ne pas lancer d’entraînement pour une file encore vide de validations.

### Commandes

```bash
uv run --all-groups jupyter nbconvert --to notebook --execute notebooks/41_parallel_train_annotation.ipynb --output-dir data/processed/notebook_runs
uv run --all-groups jupyter nbconvert --to notebook --execute notebooks/42_parallel_annotation_coordinator.ipynb --output-dir data/processed/notebook_runs
```

Lancer une seule préparation 41 à la fois. Plusieurs personnes peuvent travailler sur des jobs différents; un seul coordinateur 42 publie les fichiers partagés. En cas d’interruption pendant une publication, le journal permet de restaurer les sauvegardes au prochain import; une modification extérieure inattendue bloque la récupération plutôt que de l’écraser. En cas d’interruption pendant l’upload, contrôler la requête CVAT avant tout nouvel envoi.

Au premier import exécuté : **0 frame human_checked, 0 import**. Les transcriptions, boîtes locales et manifeste de caractères sont vérifiés inchangés; aucun SVM n’est réentraîné et aucune nouvelle couverture n’est revendiquée. Les trois splits sont inchangés et aucune image test n’est ouverte.

Vérification exécutée : `134 passed, 4 warnings in 9.70s`, architecture incluse. Ruff : `All checks passed!` sur `src ml backend tests`. Les tests couvrent les groupes/jobs, la préparation parallèle, le verrou exclusif, le retour arrière après échec et le refus d’écraser une édition extérieure.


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
