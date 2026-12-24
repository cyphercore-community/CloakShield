export default function Navbar({ backendOnline }) {
  return (
    <header className="bg-white border-b border-gray-200">
      <div className="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-brand-700">CloakShield</h1>
          <p className="text-sm text-gray-500">
            Protect your digital identity before sharing.
          </p>
        </div>
        <span
          className={`text-xs px-3 py-1 rounded-full font-medium ${
            backendOnline === true
              ? "bg-green-100 text-green-700"
              : backendOnline === false
              ? "bg-red-100 text-red-700"
              : "bg-gray-100 text-gray-600"
          }`}
        >
          {backendOnline === null
            ? "Checking backend..."
            : backendOnline
            ? "Backend Online"
            : "Backend Offline"}
        </span>
      </div>
    </header>
  );
}
