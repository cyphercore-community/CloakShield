import { useEffect, useState } from "react";
import Navbar from "./components/Navbar";
import ModeTabs from "./components/ModeTabs";
import FileUploader from "./components/FileUploader";
import ProtectionToggles from "./components/ProtectionToggles";
import RiskReport from "./components/RiskReport";
import PreviewCompare from "./components/PreviewCompare";
import DownloadButton from "./components/DownloadButton";
import {
  checkHealth,
  protectImage,
  protectAudio,
  parseProtectionResponse,
} from "./services/api";

export default function App() {
  const [backendOnline, setBackendOnline] = useState(null);
  const [activeTab, setActiveTab] = useState("image");
  const [file, setFile] = useState(null);
  const [options, setOptions] = useState({
    removeMetadata: true,
    blurSensitive: true,
    aiProtection: false,
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [risks, setRisks] = useState([]);
  const [protectedUrl, setProtectedUrl] = useState(null);
  const [protectedName, setProtectedName] = useState(null);

  useEffect(() => {
    checkHealth()
      .then(() => setBackendOnline(true))
      .catch(() => setBackendOnline(false));
  }, []);

  const reset = () => {
    setRisks([]);
    setProtectedUrl(null);
    setProtectedName(null);
    setError("");
  };

  const handleFileSelect = (selected) => {
    if (!selected) return;
    reset();
    setFile(selected);
  };

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    setFile(null);
    reset();
  };

  const handleProtect = async () => {
    if (!file) return;
    setLoading(true);
    reset();

    try {
      const res =
        activeTab === "image"
          ? await protectImage(file, options)
          : await protectAudio(file);

      const parsed = await parseProtectionResponse(res);
      setRisks(parsed.risks || []);
      setProtectedUrl(parsed.fileUrl);
      setProtectedName(parsed.filename || `protected-${file.name}`);
    } catch (err) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  const originalUrl = file ? URL.createObjectURL(file) : null;

  return (
    <div className="min-h-screen">
      <Navbar backendOnline={backendOnline} />

      <main className="max-w-4xl mx-auto px-4 py-8">
        <ModeTabs activeTab={activeTab} setActiveTab={handleTabChange} />

        <FileUploader
          activeTab={activeTab}
          file={file}
          onFileSelect={handleFileSelect}
        />

        {file && (
          <ProtectionToggles
            activeTab={activeTab}
            options={options}
            setOptions={setOptions}
          />
        )}

        {file && (
          <button
            onClick={handleProtect}
            disabled={loading}
            className="bg-green-600 hover:bg-green-700 text-white px-5 py-2 rounded-lg font-medium disabled:opacity-50"
          >
            {loading ? "Processing..." : "Scan & Protect"}
          </button>
        )}

        {error && (
          <p className="mt-4 text-red-600 bg-red-50 p-3 rounded-lg">
            {error}
          </p>
        )}

        <RiskReport risks={risks} />

        <PreviewCompare
          activeTab={activeTab}
          originalUrl={originalUrl}
          protectedUrl={protectedUrl}
        />

        <DownloadButton fileUrl={protectedUrl} filename={protectedName} />
      </main>
    </div>
  );
}
