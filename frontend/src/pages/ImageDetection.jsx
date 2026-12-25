import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Badge, Card, ErrorBox, FilePicker, ImageWithBoxes, LocalCrop, PlateText, Province } from "../components/ui.jsx";
import { formatDuration } from "../format.js";

export default function ImageDetection() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => () => preview && URL.revokeObjectURL(preview), [preview]);

  const analyse = async (picked) => {
    setFile(picked);
    setPreview(URL.createObjectURL(picked));
    setResult(null);
    setError(null);
    setBusy(true);
    try {
      setResult(await api.detectImage(picked));
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Analyser une photo</h1>
      <FilePicker
        accept="image/jpeg,image/png,image/webp"
        onFile={analyse}
        disabled={busy}
        label={busy ? "Analyse en cours…" : "Choisir une photo (JPEG, PNG ou WebP, 25 Mo max.)"}
      />
      <ErrorBox error={error} />
      {preview && (
        <div className="grid gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
          <Card title={file?.name}>
            <ImageWithBoxes src={preview} plates={result?.plates ?? []} />
          </Card>
          <Card title="Résultat">
            {busy && <p className="text-sm text-gray-500">Analyse en cours, quelques secondes…</p>}
            {result && (
              <div className="space-y-4">
                <div className="flex items-center justify-between text-sm">
                  <Badge status={result.status} />
                  <span className="text-gray-500">Temps : {formatDuration(result.processing_time_ms)}</span>
                </div>
                {result.plates.length === 0 && <p className="text-sm text-gray-600">Aucune plaque trouvée sur cette photo.</p>}
                <ol className="space-y-3">
                  {result.plates.map((plate, i) => (
                    <li key={i} className="rounded-lg bg-gray-50 p-3 ring-1 ring-gray-200">
                      <div className="mb-2 flex items-center justify-between">
                        <span className="text-sm font-medium">Plaque {i + 1}</span>
                        <Badge status={plate.status} />
                      </div>
                      <div className="flex items-center gap-4">
                        <LocalCrop src={preview} box={plate.bounding_box} />
                        <div>
                          <PlateText text={plate.text} className="text-xl" />
                          <Province name={plate.province} className="mt-1 block" />
                        </div>
                      </div>
                      {plate.status === "completed" && (
                        <div className="mt-1 text-xs text-gray-500">Confiance : {Math.round(plate.confidence * 100)} %</div>
                      )}
                    </li>
                  ))}
                </ol>
                <p className="text-xs text-gray-500">
                  Une plaque est lue quand deux lecteurs confirment chaque partie du texte ; sinon elle est marquée « Pas sûr »
                  ou « Pas reconnue », sans texte inventé.
                </p>
              </div>
            )}
          </Card>
        </div>
      )}
    </div>
  );
}
