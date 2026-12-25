# Phase 1 — Données marocaines

**Semaines :** 1–2

**Objectif :** disposer d'un dataset de plaques marocaines annoté, documenté et découpé sans fuite de données.

**Livrable :** rapport d'exploration, dataset annoté (format YOLO pour la détection, crops étiquetés pour les caractères), splits train/val/test.

## 1.1 Sources identifiées

Aucune source ne couvre tout le besoin. Il faut combiner plusieurs jeux de données.

| # | Source | Contenu | Utilisation | Statut |
|---|---|---|---|---|
| 1 | Roboflow Universe, « moroccan-license-plate-detection » (naima-el-menani), v1 : https://universe.roboflow.com/naima-el-menani/moroccan-license-plate-detection/dataset/1 | 2 601 images, boîtes annotées, export YOLO, split d'origine 70/20/10, images redimensionnées en « stretch 640×640 » | Détection (Model A) | À vérifier : licence, qualité, présence de personnes ou de visages |
| 2 | Alahyane et al., UM6P, « Open data for Moroccan license plates for OCR applications » : https://arxiv.org/pdf/2104.08244 | 705 images de véhicules (voitures, motos, camions), plaques carrées et rectangulaires, 17 classes de caractères (10 chiffres, 7 lettres arabes) | Caractères (Model B) | Lien de téléchargement dans l'article (référence [8]) à retrouver |
| 3 | Oublal et Dai, « MoroccoAI Data Challenge 2021 » (YoloNF) : https://arxiv.org/pdf/2207.10777 | 657 images marocaines, plus des exemples d'autres jeux, et des crops de caractères | Détection et caractères | Publication annoncée, à confirmer |
| 4 | Derrouz, Alami, Rabie, IEEE Access 2025, « MLPR » : https://ieeexplore.ieee.org/document/10848072/ | Vidéos annotées de véhicules marocains en conditions variées | Test final sur vidéo (phase 4) | Disponibilité à vérifier auprès des auteurs |
| 5 | Kaggle, « moroccan-license-plate-detection-yolo-format » (ayoubalaoui0) : https://www.kaggle.com/datasets/ayoubalaoui0/moroccan-license-plate-detection-yolo-format/data | Plaques marocaines déjà au format YOLO | Détection (Model A) | À vérifier : licence, nombre d'images, chevauchement avec les sources 1 et 3 |

> L'article IEEE 2025 signale le manque de datasets publics marocains. Les sources 2 et 3 sont rares et précieuses.

## 1.2 Tâches

1. **Inventaire :** lister chaque source, sa licence, son nombre d'images, son format d'annotation.
2. **Conformité :** vérifier la licence et l'absence de données personnelles inutiles (loi 09-08, CNDP). Les plaques sont des données personnelles.
3. **Dédoublonnage entre sources :** plusieurs sources peuvent contenir les mêmes images (par exemple les sources 1, 3 et 5). Détecter les doublons par hash perceptuel avant de fusionner.
4. **Harmonisation :**
   - convertir toutes les annotations au format YOLO normalisé (`class_id cx cy w h`) ;
   - unifier les noms de classes (une seule classe `license_plate` pour la détection) ;
   - traiter le redimensionnement « stretch 640×640 » de la source 1, qui déforme les plaques : repartir des images d'origine si possible, sinon documenter la déformation et utiliser le même prétraitement à l'inférence (phase 2).
5. **Exploration :** résolutions, doublons internes, flou, luminosité, taille et position des plaques, plaques partiellement masquées.
6. **Annotation complémentaire :** annoter dans CVAT les images sans boîte et les plaques manquantes.
7. **Dataset de caractères :** segmenter les plaques, aligner les caractères avec la transcription quand le nombre de segments est exact, vérifier à la main les autres cas.
8. **Splits :** ignorer les splits d'origine des sources (ex. 70/20/10 chez Roboflow) et tout re-découper après dédoublonnage : 70 % train, 15 % val, 15 % test. Toutes les photos d'un même véhicule restent dans le même split.
9. **Splits des caractères :** découper par **plaque**, jamais par caractère, sinon des caractères d'une même plaque se retrouvent en train et en test.
10. **Objectifs de performance :** à la fin de la phase, fixer avec l'équipe les cibles des phases 2 et 3 (voir tableaux de métriques).

## 1.3 Critères de sortie

- [ ] Toutes les sources sont inventoriées avec licence validée
- [ ] Doublons entre sources détectés et supprimés
- [ ] Rapport d'exploration produit (`01_dataset_exploration.ipynb`)
- [ ] Annotations YOLO converties, classes unifiées, déformation « stretch » traitée
- [ ] Dataset de caractères étiqueté, découpé par plaque
- [ ] Splits créés sans fuite, versionnés (DVC ou équivalent)

## 1.4 Premières tâches de l'équipe

1. Télécharger les sources 1, 2 et 5 et vérifier leurs licences.
2. Confirmer si la source 2 fournit les étiquettes de caractères ou seulement la transcription.
3. Construire le notebook d'exploration.
