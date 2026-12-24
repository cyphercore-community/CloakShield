export default function ModeTabs({ activeTab, setActiveTab }) {
  const tabs = [
    { key: "image", label: "🖼 Image Protection" },
    { key: "audio", label: "🎙 Audio Protection" },
  ];

  return (
    <div className="flex gap-2 mb-6">
      {tabs.map((t) => (
        <button
          key={t.key}
          onClick={() => setActiveTab(t.key)}
          className={`px-4 py-2 rounded-lg font-medium transition ${
            activeTab === t.key
              ? "bg-brand-600 text-white shadow"
              : "bg-gray-200 text-gray-700 hover:bg-gray-300"
          }`}
        >
          {t.label}
        </button>
      ))}
    </div>
  );
}
