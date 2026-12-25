import { useEffect, useMemo, useState } from "react";
import { api } from "../api.js";
import { Badge, Card, ErrorBox, StatTile } from "../components/ui.jsx";
import { formatDuration, formatPercent } from "../format.js";
import { MODEL_REPORT } from "../modelReport.js";

const median = (values) => {
  if (!values.length) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : Math.round((sorted[mid - 1] + sorted[mid]) / 2);
};

export default function Analytics() {
  const [overview, setOverview] = useState(null);
  const [items, setItems] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([api.analytics(), api.history(100)])
      .then(([stats, page]) => {
        setOverview(stats);
        setItems(page.items);
      })
      .catch(setError);
  }, []);

  const latency = useMemo(() => {
    const of = (type) => items.filter((i) => i.media_type === type && i.processing_time_ms != null).map((i) => i.processing_time_ms);
    return { image: of("image"), video: of("video") };
  }, [items]);

  const { detection, recognition } = MODEL_REPORT;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Statistiques et modèles</h1>
      <ErrorBox error={error} />

      <Card title="Résultats de tes analyses">
        {overview && (
          <ul className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {Object.entries(overview.status_counts).map(([status, count]) => (
              <li key={status} className="flex items-center justify-between rounded-lg bg-gray-50 px-4 py-3 ring-1 ring-gray-200">
                <Badge status={status} />
                <span className="text-2xl font-semibold tabular-nums">{count}</span>
              </li>
            ))}
          </ul>
        )}
        <p className="mt-3 text-xs text-gray-500">« Aucune plaque » compte les fichiers ; les autres cases comptent les plaques.</p>
      </Card>

      <div className="grid gap-4 sm:grid-cols-2">
        <StatTile
          label="Temps médian — photo"
          value={formatDuration(median(latency.image))}
          hint={`${latency.image.length} photo(s) récentes`}
        />
        <StatTile
          label="Temps médian — vidéo"
          value={formatDuration(median(latency.video))}
          hint={`${latency.video.length} vidéo(s) récentes`}
        />
      </div>

      <Card title="Performance mesurée des modèles">
        <table className="w-full text-left text-sm">
          <thead className="text-gray-600">
            <tr>
              <th className="py-2 font-medium">Étape</th>
              <th className="py-2 font-medium">Résultat</th>
              <th className="py-2 font-medium">Mesuré sur</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            <tr>
              <td className="py-3 pr-4">{detection.name}</td>
              <td className="py-3 pr-4">
                Trouve <strong>{formatPercent(detection.recall)}</strong> des plaques ;{" "}
                <strong>{formatPercent(detection.precision)}</strong> des boîtes sont de vraies plaques
              </td>
              <td className="py-3 text-gray-600">{detection.sample}</td>
            </tr>
            <tr>
              <td className="py-3 pr-4">{recognition.name}</td>
              <td className="py-3 pr-4">
                Lit <strong>{formatPercent(recognition.coverage)}</strong> des plaques ;{" "}
                <strong>{formatPercent(recognition.precision)}</strong> des lectures sont justes ({recognition.correct}/
                {recognition.read})
              </td>
              <td className="py-3 text-gray-600">{recognition.sample}</td>
            </tr>
          </tbody>
        </table>
        <p className="mt-3 text-xs text-gray-500">
          Chiffres mesurés hors ligne et figés (voir PROJECT_REVIEW.md). Ils ne sont pas recalculés à partir de tes analyses.
        </p>
      </Card>
    </div>
  );
}
