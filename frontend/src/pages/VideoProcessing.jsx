import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { AuthImage, Badge, Card, ErrorBox, FilePicker, PlateText, Province, StatTile } from "../components/ui.jsx";
import { formatDuration } from "../format.js";

const POLL_MS = 2000;

export default function VideoProcessing() {
  const [file, setFile] = useState(null);
  const [job, setJob] = useState(null);
  const [plates, setPlates] = useState([]);
  const [error, setError] = useState(null);
  const [startedAt, setStartedAt] = useState(null);
  const [now, setNow] = useState(Date.now());
  const timer = useRef(null);

  const running = job && !["completed", "failed"].includes(job.job_status);

  useEffect(() => {
    if (!running) return undefined;
    const tick = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(tick);
  }, [running]);

  useEffect(() => () => clearTimeout(timer.current), []);

  const poll = (id) => {
    timer.current = setTimeout(async () => {
      try {
        const state = await api.detection(id);
        setJob(state);
        if (state.job_status === "completed") {
          const page = await api.history(100);
          const item = page.items.find((entry) => entry.media_id === id);
          setPlates(item ? item.detections : []);
        } else if (state.job_status !== "failed") {
          poll(id);
        }
      } catch (err) {
        setError(err);
      }
    }, POLL_MS);
  };

  const submit = async (picked) => {
    clearTimeout(timer.current);
    setFile(picked);
    setJob(null);
    setPlates([]);
    setError(null);
    setStartedAt(Date.now());
    setNow(Date.now());
    try {
      const created = await api.submitVideo(picked);
      setJob(created);
      poll(created.detection_id);
    } catch (err) {
      setError(err);
    }
  };

  const read = plates.filter((plate) => plate.status === "completed");

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">Analyser une vidéo</h1>
      <FilePicker
        accept="video/mp4,video/quicktime,video/webm,video/x-msvideo"
        onFile={submit}
        disabled={running}
        label="Choisir une vidéo (MP4, MOV, WebM ou AVI ; 60 s et 25 Mo max.)"
      />
      <ErrorBox error={error} />
      {job && (
        <Card title={file?.name}>
          <div className="flex flex-wrap items-center gap-4 text-sm">
            <Badge status={job.job_status} kind="job" />
            {running && (
              <>
                <span className="text-gray-600">Temps écoulé : {Math.round((now - startedAt) / 1000)} s</span>
                <div className="h-2 w-48 overflow-hidden rounded-full bg-gray-200" aria-hidden="true">
                  <div className="h-full w-1/3 animate-pulse rounded-full bg-[#257de0]" />
                </div>
                <span className="text-xs text-gray-500">Environ 2 à 3 s par image de la vidéo.</span>
              </>
            )}
            {job.job_status === "completed" && (
              <span className="text-gray-600">Traitement : {formatDuration(job.processing_time_ms)}</span>
            )}
            {job.job_status === "failed" && (
              <span className="text-[#a32223]">Le traitement a échoué. Vérifier que le worker vidéo tourne.</span>
            )}
          </div>
        </Card>
      )}
      {job?.job_status === "completed" && (
        <>
          <div className="grid gap-4 sm:grid-cols-3">
            <StatTile label="Plaques suivies" value={job.detections.length} />
            <StatTile label="Plaques lues" value={read.length} />
            <StatTile label="Non lues" value={job.detections.length - read.length} hint="Pas sûr ou pas reconnue" />
          </div>
          <Card title="Plaques extraites">
            {plates.length === 0 && <p className="text-sm text-gray-600">Aucune plaque trouvée dans la vidéo.</p>}
            <ul className="divide-y divide-gray-100">
              {plates.map((plate, i) => (
                <li key={plate.id} className="flex items-center gap-4 py-3">
                  <span className="w-6 text-sm text-gray-500">{i + 1}</span>
                  <AuthImage
                    path={`/detection/${job.detection_id}/crops/${plate.id}`}
                    alt={`Plaque ${i + 1}`}
                    className="h-12 w-auto rounded ring-1 ring-gray-300"
                  />
                  <PlateText text={plate.plate_text} className="text-lg" />
                  <Province name={plate.province} />
                  <span className="ml-auto">
                    <Badge status={plate.status} />
                  </span>
                </li>
              ))}
            </ul>
          </Card>
        </>
      )}
    </div>
  );
}
