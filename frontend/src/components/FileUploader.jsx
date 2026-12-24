import { useRef, useState } from "react";

export default function FileUploader({ activeTab, file, onFileSelect }) {
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef(null);

  const accept = activeTab === "image" ? "image/*" : "audio/*";

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) onFileSelect(dropped);
  };

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      className={`border-2 border-dashed rounded-xl p-8 text-center transition ${
        dragOver
          ? "border-brand-500 bg-brand-50"
          : "border-gray-300 bg-white"
      }`}
    >
      <div className="text-4xl mb-2">
        {activeTab === "image" ? "🖼" : "🎙"}
      </div>
      <p className="text-gray-700 mb-2">
        Drag & drop your {activeTab} file here, or
      </p>
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        className="text-brand-600 font-medium underline"
      >
        browse files
      </button>
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        className="hidden"
        onChange={(e) => onFileSelect(e.target.files?.[0])}
      />
      {file && (
        <p className="mt-4 text-sm text-gray-600">
          Selected: <strong>{file.name}</strong> (
          {(file.size / 1024).toFixed(1)} KB)
        </p>
      )}
    </div>
  );
}
