export default function RiskReport({ risks }) {
  if (!risks || risks.length === 0) return null;

  return (
    <div className="bg-yellow-50 border border-yellow-300 p-4 rounded-lg mb-4">
      <h2 className="font-semibold text-yellow-800 mb-2">
        ⚠ Detected Privacy Risks
      </h2>
      <ul className="list-disc pl-5 text-sm text-yellow-900 space-y-1">
        {risks.map((r, i) => (
          <li key={i}>{typeof r === "string" ? r : JSON.stringify(r)}</li>
        ))}
      </ul>
    </div>
  );
}
