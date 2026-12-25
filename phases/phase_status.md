# État vérifié des phases 1 à 4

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


État observé le 17 décembre 2026 dans le dépôt local; les mises à jour phase 3/4 incluent les annotations et scans exécutés ce jour. Les archives brutes, données dérivées, poids, base PostgreSQL, secrets `.env` et objets MinIO sont ignorés par Git. Les notebooks sont les points d'entrée des expériences; les modules Python restent l'implémentation appelée par l'API.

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

## Historique des contrôles antérieurs

Les mesures ci-dessous décrivent les étapes précédentes; l’état courant de reconnaissance est donné ci-dessus.

## Phase 1 — Données

| Livrable | État constaté |
|---|---|
| Sources installées | Deux archives Kaggle locales : 420 images ayoubalaoui0 et 1 596 images elmehditaf96. MoVITS v3 téléchargé et extrait : 11 vidéos AVI lisibles; 33 ZIP d'annotations contrôlés, dont 11 exports YOLO marqués `vehicule`; SHA-256 de l'archive `22d0541c74cb2e3f5f6cd8c1682c047aa53b229f311e5edfaf85a72a2a84f562`. Tailles et sources sont documentées dans `data/SOURCES.md`. |
| Sources encore inaccessibles | Roboflow demande une clé; l'archive officielle OCR UM6P n'a pas été récupérée (le Drive public connexe fournit des crops de glyphes isolés, pas les plaques/transcriptions appariées); MoroccoAI affiche « Invitation required » et demande l'acceptation de ses règles. Le dépôt ParkiBrain décrit 2 124 images OCR mais renvoie aussi à MSDA et ne contient pas les fichiers de données. Les vidéos d'étude IEEE 2025 ne sont pas mises en libre téléchargement dans les sources consultées. |
| Audit | 2 016 images lisibles avant dédoublonnage; zéro image illisible. Les deux archives ne contiennent aucune transcription OCR détectée. |
| Dédoublonnage | Seuil pHash 4 : 52 paires dans 52 groupes; la préparation conserve 1 964 représentants. Les bruts restent intacts. |
| Conversions | 1 964 images préparées avec une classe `license_plate`; 123 annotations boîte et 320 polygones de la source ayoubalaoui0 ont été harmonisés; 1 596 boîtes viennent de la source elmehditaf96. |
| Splits | Train 1 375 images / 1 387 boîtes; validation 295 / 306; test 294 / 294. Assertions de non-recouvrement des groupes pHash passées. Aucun identifiant véhicule n'étant disponible, les vues similaires non capturées par le pHash ne peuvent pas être exclues. |
| Caractères | 1 987 crops; 26 transcriptions manuelles train et 27 validation, 0 test. Manifeste aligné : 152 caractères sur 20 plaques train, 146 sur 19 plaques val. 1 654 cas restent à revoir; aucun crop test n'a été ouvert. |
| Notebook | `notebooks/01_dataset_exploration.ipynb` régénère le manifeste en préservant les annotations. `notebooks/08_data_gap_resolution.ipynb` propose la saisie train/validation, garde les conditions confirmées et masque le split test. |

## Phase 2 — Détection

| Livrable | État constaté |
|---|---|
| Configuration | `yolo11n`, 640 px, batch 4, MPS, graine 42. Les manifestes du projet sont relatifs; `ml/detection/dataset_config.py` fabrique les chemins absolus temporaires attendus par Ultralytics. |
| Entraînement | Le run `models/detection/runs/yolo11n-20261217T151833Z` a complété 20 époques sur train/validation; le meilleur checkpoint est celui de l'époque 20. L'époque 21 a été interrompue après une longue absence de nouveau checkpoint MPS. `configs/detection.yaml` est réglé à 20 époques pour les prochains runs. La mémoire MPS signalée était de 2,26 Go. |
| Validation finale | Sur l'époque 20 : précision 0,98406, rappel 0,93137, mAP@50 0,96761, mAP@50–95 0,75112. Ce sont des métriques de validation utilisées pour choisir le checkpoint. |
| Test final | Passage unique, 294 images/294 boîtes : précision **0,97936**, rappel **0,96820**, mAP@50 **0,97734**, mAP@50–95 **0,74327**. Résultats dans `models/detection/evaluation.json` et MLflow; aucun réglage n'a suivi l'évaluation test. |
| Poids et inspection | Meilleur poids copié dans `models/detection/best.pt`. Un appel réel à `PlateDetector.detect` sur une image train a retourné une boîte (confiance 0,886). Six prédictions visuelles sur des exemples train sont sous `models/detection/predictions/examples-20261217T185256Z/`; les scénarios nuit/flou/inclinaison restent à étiqueter et inspecter à la main. Dans l'intégration vidéo MoVITS à 640 px, 0 boîte sur 12 frames. |
| Limites reproductibilité | Graine fixe configurée; PyTorch signale que certaines opérations MPS n'ont pas d'implémentation déterministe, donc une égalité bit à bit entre runs n'est pas garantie. Le run original prévoyait 100 époques mais a été arrêté après 20 checkpoints complets. |
| Notebook et tests | `notebooks/03_detection_experiments.ipynb`; test du détecteur et test d'architecture exécutés avec 4 réussites après le correctif de chemin dataset. |

## Phase 3 — Reconnaissance

| Livrable | État constaté |
|---|---|
| Crop/rectification/amélioration/segmentation/HOG | Modules et paramètres présents; notebook exécuté sur un crop train. L'exemple visuel n'est pas embarqué dans le fichier afin de ne pas enregistrer de pixels de plaque. |
| Mesure segmentation | Sur 27 plaques de validation transcrites visuellement, 19 ont le nombre exact de segments (70,4 %). Les deux exemples de faible lumière sont à 0/2; le cas nuit transcrit est à 0/1. Le cas train de caractères collés renvoie 7 segments pour 8 caractères. Flou/inclinaison sans transcription complète : aucune accuracy de lecture publiée. |
| Dataset SVM | 152 caractères train de 20 plaques et 146 val de 19 plaques; 0 test. `class_weight=balanced` est passé à `SVC`; C=1, gamma=scale; CV équilibrée groupée par plaque : 0,4604. Validation : accuracy caractère 50,4 %, exact match 1/17 (5,9 %). Le modèle local `svm_hog_manual_candidate.joblib` est candidat uniquement; classes `j` et `waw` absentes du train. |
| Formats/classes | V1 approuvée par l'équipe : 5 chiffres, 1 lettre (أ ب ج د ه و ou W), puis 1–2 chiffres de province; exemple canonique spatial `27483أ49`. Les configs `configs/plate_formats.yaml` et `configs/character_classes.yaml` sont présentes. Formats carrés/anciens exclus. |
| Seuil et tests | La cible de calibration 95 % exact-match n'est atteinte à aucun seuil; meilleur seuil avec ≥5 acceptées : précision 20 %. Seuil non calibré; le SVM n'est pas dans l'API. `notebooks/04_recognition_experiments.ipynb` exécuté : 27 tests passés, 4 FutureWarnings scikit-learn. |

## Phase 4 — Pipeline et backend

| Livrable | État constaté |
|---|---|
| Partie A | `ALPRPipeline`, tracker IoU et vote vidéo présents; aucune logique YOLO de tracking. Les tests unitaires couvrent les composants simulés. |
| PostgreSQL | PostgreSQL 17 Compose actif sur `127.0.0.1:55432`; migration Alembic `0001_initial` appliquée et confirmée comme `head`; les cinq tables métier existent. |
| Redis/Celery | Redis 7.2 actif sur `127.0.0.1:6379`; le worker Celery répond `pong` lors de ce contrôle et Beat est lancé. Un vrai upload vidéo a reçu 202 puis le worker a marqué le job failed : `models/recognition/svm.joblib` validé absent. |
| MinIO | Image locale construite depuis une révision MinIO Community épinglée; service Compose actif, ports sur loopback, objets dans le volume Docker `lpdr_minio_data` (ancien dossier `data/object_store/` abandonné le 2026-12-22 : erreurs 500 dues au Bureau synchronisé par iCloud). Aller-retour réel d'une image locale (145 937 octets) vérifié identique, objet de test supprimé. MinIO Community amont est archivé; cette instance sert au développement local. |
| API HTTP réelle | Uvicorn relié à PostgreSQL : health, login, profil et historique authentifiés ont répondu 200; l'historique sans jeton répond 401. Le contrôle courant de `/api/v1/health` retourne `status=ok`, `storage=configured`, `video_queue=configured` et `pipeline=unavailable`. Un test temporaire d'authentification a supprimé son compte. |
| Limite d'inférence | Requête HTTP réelle authentifiée à `/api/v1/detection/image` : 503, `pipeline not ready`, faute de SVM validé; aucun média n'a été stocké. Le compte local temporaire de test a été supprimé. Health répond 200 avec `pipeline=unavailable`. |
| Vidéo locale réelle | Deux clips respectent les limites (48,04 s, 1 201 frames). Scan complet : 36 boîtes caméra 1, 47 caméra 2. Les candidates vérifiées encadraient le toit/la carrosserie; aucune plaque confirmée. Les 11 exports YOLO MoVITS annotent `vehicule`. Un job réel a été soumis et a échoué au chargement du SVM; aucune détection confirmée ni lecture vidéo validée. |
| Notebook | `notebooks/05_pipeline_backend.ipynb`, `notebooks/06_backend_api.ipynb`, `notebooks/07_phase3_phase4_readiness.ipynb` et `notebooks/09_movits_video_test.ipynb` exécutés. Le dernier écrit l'inventaire et le scan de détection sous `data/processed/` sans exporter de frames. |

## Vérifications communes

- `uv run pytest -q` : **86 passed, 4 warnings**, en 9,27 s. Les warnings sont des `FutureWarning` scikit-learn sur `SVC(probability=True)`.
- `uv run ruff check backend ml src tests` : **All checks passed!**
- `docker compose config --quiet` : réussi.
- Toutes les cellules Python des notebooks compilent; le validateur accepte l'exemple synthétique `27483أ49`.
- Le test complet inclut `tests/test_architecture.py`; aucune dépendance YOLO n'a été ajoutée aux modules de reconnaissance ou au notebook.

## À fournir ou confirmer pour terminer

1. L'archive OCR UM6P et MoroccoAI restent inaccessibles sans autorisation. Revoir les 53 transcriptions train/validation déjà saisies à l'œil, puis augmenter le jeu surtout pour `ج` et `و`; conserver les cas ambigus sans transcription validée.
2. Formats et mapping V1 sont approuvés; les formats anciens/carrés et les autres lettres restent à confirmer avant de les inclure.
3. Le test YOLO est déjà évalué une fois sur 294 images. Ne le relancer qu'après une nouvelle version de modèle; enrichir la revue train/validation de nuit, flou, inclinaison et caractères collés, avec vrais labels pour calculer des métriques.
4. Pour valider IoU, vote et Celery de bout en bout, fournir un clip autorisé ≤60 s/1 800 frames/25 MiB avec plaques visibles et transcriptions autorisées. MoVITS ne fournit pas d'annotations de plaques et les candidats détectés ici étaient des faux positifs.
5. Examiner manuellement les risques de visages/personnes et la provenance/licence des deux jeux Kaggle avant toute redistribution ou déploiement.

## Incident stockage pendant le contrôle vidéo

L’upload réel a été stocké dans MinIO puis le job Celery a échoué au chargement du SVM. La suppression S3 du média temporaire a renvoyé HTTP 500; les logs MinIO signalent `resource deadlock avoided` sur le stockage monté. Après arrêt de MinIO, seul le répertoire de cet objet temporaire a été supprimé localement, puis le service a été redémarré. Le compte, le job et le média de test ont été supprimés de PostgreSQL. La cause du problème de stockage reste à diagnostiquer avant de valider la conservation automatique.

Les 53 transcriptions sont issues d’une revue visuelle assistée et doivent être relues par l’équipe; elles ne constituent pas une vérité terrain officielle. Les prévisualisations temporaires ont été supprimées. La matrice de confusion validation du notebook 04 est dans le rapport JSON local : les classes 5, 8, 9, a et d ont zéro caractère correct dans ce petit lot; j et waw sont absentes du train.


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

Vérifications de cette reprise : `uv run --all-groups pytest -q` → **`107 passed, 4 warnings in 7.23s`**, architecture incluse. Les quatre avertissements signalent la dépréciation de `SVC(probability=True)` dans scikit-learn. `uv run --all-groups ruff check src ml backend tests` → `All checks passed!`. Le contrôle Ruff global incluant les notebooks reste en échec (133 constats dans 19 fichiers, notamment imports, `exec` et noms définis dynamiquement); rapport local `data/processed/recognition/ruff_global_findings.json`. Les six notebooks 15–20 ont été exécutés et leur syntaxe/JSON vérifiés, sans erreur de cellule ni image embarquée.


## Lots train parallèles — préparation opérationnelle

Les **1 248 crops train sans transcription** sont désormais préparés avec quatre threads et chargés dans la [tâche CVAT 5](http://localhost:8082/tasks/5), **20 jobs distincts**, groupes et plaques sans chevauchement. Les jobs restent à attribuer aux annotateurs. Le notebook 41 est idempotent; le notebook 42 fournit l’import centralisé sous verrou, sauvegardes et contrôle des annotations `human_checked`.

Il s’agit de préparation : **zéro nouvelle transcription importée**, modèle et métriques inchangés. Les 139 transcriptions train et le manifeste réel existant restent conservés; aucun test image/étiquette n’est ouvert. Configuration : `configs/parallel_annotation.yaml`. Documentation détaillée : `infrastructure/cvat/README.md`. Tests : `134 passed, 4 warnings in 9.70s`, architecture incluse; Ruff modules Python : `All checks passed!`.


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
