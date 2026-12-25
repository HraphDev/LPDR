// Mesures hors ligne du système (configuration v4 + Nuqta, 2026-12-22, notebook 196).
// Sources : phases/phase_2_detection.md et PROJECT_REVIEW.md. Ces chiffres ne sont pas recalculés par l'application.
export const MODEL_REPORT = {
  detection: {
    name: "Détection des plaques (YOLO11n)",
    recall: 0.968,
    precision: 0.979,
    sample: "294 images du test de détection",
  },
  recognition: {
    name: "Lecture des plaques (SVM + CRNN, Nuqta pour départager)",
    coverage: 0.812,
    precision: 0.949,
    correct: 37,
    read: 39,
    sample: "48 plaques hors entraînement (27 validation relues + 21 calibration)",
  },
};
