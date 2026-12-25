import { useState } from "react";
import { ErrorBox } from "../components/ui.jsx";
import { useAuth } from "../auth.jsx";

export default function Login() {
  const { login } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(username, password);
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#14213d] p-6">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4 rounded-2xl bg-white p-8 shadow-xl">
        <div>
          <h1 className="text-xl font-semibold">M-ALPR</h1>
          <p className="text-sm text-gray-500">Lecture des plaques marocaines</p>
        </div>
        <label className="block text-sm">
          <span className="text-gray-700">Nom d'utilisateur</span>
          <input
            name="username"
            autoComplete="username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2"
            required
          />
        </label>
        <label className="block text-sm">
          <span className="text-gray-700">Mot de passe</span>
          <input
            name="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2"
            required
          />
        </label>
        <ErrorBox error={error} />
        <button
          disabled={busy}
          className="w-full rounded-lg bg-[#257de0] py-2 font-medium text-white hover:bg-[#1b64be] disabled:opacity-60"
        >
          {busy ? "Connexion…" : "Se connecter"}
        </button>
      </form>
    </div>
  );
}
