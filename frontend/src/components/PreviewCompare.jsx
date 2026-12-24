export default function PreviewCompare({
  activeTab,
  originalUrl,
  protectedUrl,
}) {
  if (!protectedUrl) return null;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-6">
      <div>
        <h3 className="font-semibold mb-2">Before</h3>
        {activeTab === "image" ? (
          <img
            src={originalUrl}
            alt="Original"
            className="w-full rounded-lg border"
          />
        ) : (
          <audio controls src={originalUrl} className="w-full" />
        )}
      </div>
      <div>
        <h3 className="font-semibold mb-2">After (Protected)</h3>
        {activeTab === "image" ? (
          <img
            src={protectedUrl}
            alt="Protected"
            className="w-full rounded-lg border"
          />
        ) : (
          <audio controls src={protectedUrl} className="w-full" />
        )}
      </div>
    </div>
  );
}
