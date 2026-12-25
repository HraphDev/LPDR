import { Navigate, NavLink, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth.jsx";
import Analytics from "./pages/Analytics.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import History from "./pages/History.jsx";
import ImageDetection from "./pages/ImageDetection.jsx";
import Login from "./pages/Login.jsx";
import VideoProcessing from "./pages/VideoProcessing.jsx";

const NAV = [
  ["/", "Tableau de bord"],
  ["/image", "Photo"],
  ["/video", "Vidéo"],
  ["/historique", "Historique"],
  ["/statistiques", "Statistiques"],
];

export default function App() {
  const { user, ready, logout } = useAuth();
  if (!ready) return <div className="p-8 text-gray-500">Chargement…</div>;
  if (!user) return <Login />;

  return (
    <div className="flex min-h-screen">
      <aside className="flex w-56 shrink-0 flex-col bg-[#14213d] text-gray-200">
        <div className="px-5 py-5 text-lg font-semibold text-white">M-ALPR</div>
        <nav className="flex flex-1 flex-col gap-1 px-3">
          {NAV.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) =>
                `rounded-lg px-3 py-2 text-sm ${isActive ? "bg-white/15 font-medium text-white" : "hover:bg-white/10"}`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-white/10 px-5 py-4 text-xs">
          <div className="truncate text-gray-300">{user.username}</div>
          <button onClick={logout} className="mt-2 text-gray-400 underline hover:text-white">
            Se déconnecter
          </button>
        </div>
      </aside>
      <main className="flex-1 overflow-x-hidden p-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/image" element={<ImageDetection />} />
          <Route path="/video" element={<VideoProcessing />} />
          <Route path="/historique" element={<History />} />
          <Route path="/statistiques" element={<Analytics />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
