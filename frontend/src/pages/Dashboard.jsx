import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import DailyBars from "../components/DailyBars.jsx";
import { Badge, Card, ErrorBox, PlateText, Province, StatTile } from "../components/ui.jsx";
import { formatDate, formatPercent } from "../format.js";

const DAYS = 14;

function lastDays(items) {
  const counts = new Map();
  for (const item of items) {
    const day = new Date(item.upload_date).toLocaleDateString("sv-SE");
    counts.set(day, (counts.get(day) ?? 0) + 1);
  }
  const out = [];
  for (let i = DAYS - 1; i >= 0; i -= 1) {
    const date = new Date();
    date.setDate(date.getDate() - i);
    const day = date.toLocaleDateString("sv-SE");
    out.push({
      day,
      count: counts.get(day) ?? 0,
      label: date.toLocaleDateString("fr-FR", { weekday: "short", day: "numeric", month: "short" }),
      short: date.toLocaleDateString("fr-FR", { day: "numeric", month: "numeric" }),
    });
  }
  return out;
}

export default function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [history, setHistory] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([api.analytics(), api.history(100)])
      .then(([stats, page]) => {
        setOverview(stats);
        setHistory(page);
      })
      .catch(setError);
  }, []);

  const days = useMemo(() => lastDays(history?.items ?? []), [history]);
  const recent = useMemo(
    () =>
      (history?.items ?? [])
        .flatMap((item) => item.detections.map((d) => ({ ...d, item })))
        .slice(0, 8),
    [history],
  );

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Tableau de bord</h1>
      <ErrorBox error={error} />
      {overview && (
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatTile label="Fichiers analysés" value={overview.total_uploads} />
          <StatTile label="Plaques détectées" value={overview.total_detections} />
          <StatTile label="Plaques lues" value={overview.completed_recognitions} />
          <StatTile
            label="Taux de lecture"
            value={formatPercent(overview.recognition_rate)}
            hint="Plaques lues / plaques détectées, sur tes analyses"
          />
        </div>
      )}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <Card title={`Activité des ${DAYS} derniers jours`}>
          <DailyBars days={days} />
          {history && history.total > history.items.length && (
            <p className="mt-6 text-xs text-gray-500">Calculé sur les {history.items.length} analyses les plus récentes.</p>
          )}
        </Card>
        <Card title="Dernières plaques">
          {recent.length === 0 && <p className="text-sm text-gray-500">Rien pour l'instant.</p>}
          <ul className="divide-y divide-gray-100">
            {recent.map((d) => (
              <li key={d.id} className="flex items-center gap-3 py-2 text-sm">
                <div>
                  <PlateText text={d.plate_text} />
                  <Province name={d.province} className="block" />
                </div>
                <span className="truncate text-gray-500">{d.item.filename}</span>
                <span className="ml-auto whitespace-nowrap text-xs text-gray-500">{formatDate(d.item.upload_date)}</span>
                <Badge status={d.status} />
              </li>
            ))}
          </ul>
          <Link to="/historique" className="mt-3 inline-block text-sm text-[#257de0] underline">
            Voir tout l'historique
          </Link>
        </Card>
      </div>
    </div>
  );
}
