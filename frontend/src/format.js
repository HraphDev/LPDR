// Libellés en français simple pour les statuts renvoyés par l'API.
export const PLATE_STATUS = {
  completed: { label: "Lue", tone: "good", icon: "✓" },
  low_confidence: { label: "Pas sûr", tone: "warning", icon: "?" },
  not_recognized: { label: "Pas reconnue", tone: "serious", icon: "–" },
  no_plate_detected: { label: "Aucune plaque", tone: "neutral", icon: "∅" },
};

export const JOB_STATUS = {
  pending: { label: "En attente", tone: "neutral", icon: "…" },
  running: { label: "En cours", tone: "warning", icon: "⟳" },
  completed: { label: "Terminé", tone: "good", icon: "✓" },
  failed: { label: "Échec", tone: "critical", icon: "!" },
};

export const formatDate = (value) =>
  new Date(value).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "short" });

export const formatPercent = (value) =>
  `${(value * 100).toLocaleString("fr-FR", { maximumFractionDigits: 1 })} %`;

export const formatDuration = (ms) =>
  ms == null ? "—" : ms < 1000 ? `${ms} ms` : `${(ms / 1000).toLocaleString("fr-FR", { maximumFractionDigits: 1 })} s`;

export const bboxOf = (box) =>
  Array.isArray(box) ? box : [box.x1, box.y1, box.x2, box.y2];
