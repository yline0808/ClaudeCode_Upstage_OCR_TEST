import { Link, useLocation } from "react-router-dom";

export default function Layout({ children }) {
  const location = useLocation();

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <header className="sticky top-0 z-10 h-16 bg-white shadow-sm flex items-center px-4">
        <div className="max-w-4xl mx-auto w-full flex items-center justify-between">
          <Link to="/" className="text-lg font-bold text-indigo-600">
            🧾 영수증 관리
          </Link>
          <nav className="flex gap-4">
            <Link
              to="/"
              className={`text-sm font-medium px-3 py-1 rounded-lg transition-colors ${
                location.pathname === "/"
                  ? "bg-indigo-50 text-indigo-600"
                  : "text-gray-600 hover:text-indigo-600"
              }`}
            >
              내역
            </Link>
            <Link
              to="/upload"
              className={`text-sm font-medium px-3 py-1 rounded-lg transition-colors ${
                location.pathname === "/upload"
                  ? "bg-indigo-50 text-indigo-600"
                  : "text-gray-600 hover:text-indigo-600"
              }`}
            >
              업로드
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1 max-w-4xl mx-auto w-full px-4 py-6">
        {children}
      </main>

      <footer className="bg-gray-50 border-t border-gray-200 py-4 text-center text-xs text-gray-400">
        Receipt Expense Tracker
      </footer>
    </div>
  );
}
