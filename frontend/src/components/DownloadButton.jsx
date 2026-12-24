export default function DownloadButton({ fileUrl, filename }) {
  if (!fileUrl) return null;

  return (
    <a
      href={fileUrl}
      download={filename || "protected-file"}
      className="inline-block mt-4 bg-brand-600 hover:bg-brand-700 text-white px-5 py-2 rounded-lg font-medium"
    >
      ⬇ Download Protected File
    </a>
  );
}
