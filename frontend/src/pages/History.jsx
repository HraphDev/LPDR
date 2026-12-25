import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "../api.js";
import { AuthImage, Badge, Card, ErrorBox, ImageWithBoxes, PlateText, Province, useAuthBlob } from "../components/ui.jsx";
import { formatDate } from "../format.js";

const PAGE = 50;

function Detail({ item, onClose }) {
  const isImage = item.media_type === "image";
  const original = useAuthBlob(isImage ? `/detection/${item.media_id}/original` : null);
  return (
    <Card title={`Détail — ${item.filename}`}>
      <button onClick={onClose} className="float-right -mt-8 text-sm text-gray-500 underline">
        Fermer
      </button>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
        <div>
          {isImage && original.url && <ImageWithBoxes src={original.url} plates={item.detections} />}
          {isImage && original.error && (
            <p className="text-sm text-gray-500">
              {original.error.status === 404 ? "Image d'origine absente du stockage." : original.error.message}
            </p>
          )}
          {isImage && !original.url && !original.error && <p className="text-sm text-gray-400">Chargement…</p>}
          {!isImage && <p className="text-sm text-gray-500">Vidéo : seules les plaques extraites sont affichées.</p>}
        </div>
        <ol className="space-y-3">
          {item.detections.length === 0 && <li className="text-sm text-gray-600">Aucune plaque.</li>}
          {item.detections.map((plate, i) => (
            <li key={plate.id} className="flex items-center gap-3 rounded-lg bg-gray-50 p-3 ring-1 ring-gray-200">
              <span className="w-5 text-sm text-gray-500">{i + 1}</span>
              <AuthImage
                path={`/detection/${item.media_id}/crops/${plate.id}`}
                alt={`Plaque ${i + 1}`}
                className="h-10 w-auto rounded ring-1 ring-gray-300"
              />
              <div>
                <PlateText text={plate.plate_text} />
                <Province name={plate.province} className="mt-1 block" />
              </div>
              <span className="ml-auto">
                <Badge status={plate.status} />
              </span>
            </li>
          ))}
        </ol>
      </div>
    </Card>
  );
}

export default function History() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [query, setQuery] = useState("");
  const [matches, setMatches] = useState(null);
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [selected, setSelected] = useState(null);
  const [error, setError] = useState(null);

  const load = useCallback(async (offset = 0) => {
    try {
      const page = await api.history(PAGE, offset);
      setItems((previous) => (offset === 0 ? page.items : [...previous, ...page.items]));
      setTotal(page.total);
    } catch (err) {
      setError(err);
    }
  }, []);

  useEffect(() => {
    load(0);
  }, [load]);

  const search = async (event) => {
    event.preventDefault();
    setError(null);
    if (!query.trim()) {
      setMatches(null);
      return;
    }
    try {
      const page = await api.search(query.trim(), 100);
      setMatches(new Set(page.items.map((entry) => entry.media_id)));
    } catch (err) {
      setError(err);
    }
  };

  const visible = useMemo(
    () =>
      items.filter((item) => {
        const day = item.upload_date.slice(0, 10);
        if (from && day < from) return false;
        if (to && day > to) return false;
        if (matches && !matches.has(item.media_id)) return false;
        return true;
      }),
    [items, from, to, matches],
  );

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Historique</h1>
      <div className="flex flex-wrap items-end gap-3">
        <form onSubmit={search} className="flex items-end gap-2">
          <label className="text-sm">
            <span className="block text-gray-600">Plaque</span>
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="ex. 54895"
              className="plate-text mt-1 w-44 rounded-lg border border-gray-300 px-3 py-1.5"
            />
          </label>
          <button className="rounded-lg bg-[#257de0] px-3 py-1.5 text-sm font-medium text-white">Rechercher</button>
          {matches && (
            <button
              type="button"
              onClick={() => {
                setQuery("");
                setMatches(null);
              }}
              className="text-sm text-gray-500 underline"
            >
              Effacer
            </button>
          )}
        </form>
        <label className="text-sm">
          <span className="block text-gray-600">Du</span>
          <input type="date" value={from} onChange={(e) => setFrom(e.target.value)} className="mt-1 rounded-lg border border-gray-300 px-2 py-1.5" />
        </label>
        <label className="text-sm">
          <span className="block text-gray-600">Au</span>
          <input type="date" value={to} onChange={(e) => setTo(e.target.value)} className="mt-1 rounded-lg border border-gray-300 px-2 py-1.5" />
        </label>
        <span className="ml-auto text-sm text-gray-500">
          {visible.length} affichée(s) sur {total}
        </span>
      </div>
      <ErrorBox error={error} />
      {selected && <Detail item={selected} onClose={() => setSelected(null)} />}
      <div className="overflow-x-auto rounded-xl bg-white shadow-sm ring-1 ring-gray-200">
        <table className="w-full text-left text-sm">
          <thead className="bg-gray-50 text-gray-600">
            <tr>
              <th className="px-4 py-2 font-medium">Date</th>
              <th className="px-4 py-2 font-medium">Fichier</th>
              <th className="px-4 py-2 font-medium">Type</th>
              <th className="px-4 py-2 font-medium">Plaques</th>
              <th className="px-4 py-2 font-medium">Statut</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {visible.map((item) => (
              <tr
                key={item.media_id}
                onClick={() => setSelected(item)}
                className={`cursor-pointer hover:bg-gray-50 ${selected?.media_id === item.media_id ? "bg-[#257de0]/5" : ""}`}
              >
                <td className="whitespace-nowrap px-4 py-2 text-gray-600">{formatDate(item.upload_date)}</td>
                <td className="max-w-[16rem] truncate px-4 py-2">{item.filename}</td>
                <td className="px-4 py-2">{item.media_type === "video" ? "Vidéo" : "Photo"}</td>
                <td className="px-4 py-2">
                  <div className="flex flex-wrap gap-2">
                    {item.detections.filter((d) => d.plate_text).map((d) => (
                      <div key={d.id}>
                        <PlateText text={d.plate_text} />
                        <Province name={d.province} className="block" />
                      </div>
                    ))}
                    {item.detections.length > 0 && !item.detections.some((d) => d.plate_text) && (
                      <span className="text-gray-400">{item.detections.length} non lue(s)</span>
                    )}
                  </div>
                </td>
                <td className="px-4 py-2">
                  {item.status ? <Badge status={item.status} /> : <Badge status={item.job_status} kind="job" />}
                </td>
              </tr>
            ))}
            {visible.length === 0 && (
              <tr>
                <td colSpan={5} className="px-4 py-6 text-center text-gray-500">
                  Aucun résultat.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {items.length < total && (
        <button onClick={() => load(items.length)} className="text-sm text-[#257de0] underline">
          Charger plus
        </button>
      )}
      {matches && items.length < total && (
        <p className="text-xs text-gray-500">La recherche ne filtre que les analyses déjà chargées ; charger plus pour élargir.</p>
      )}
    </div>
  );
}
