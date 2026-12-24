export default function ProtectionToggles({ activeTab, options, setOptions }) {
  if (activeTab === "audio") {
    return (
      <div className="bg-gray-50 p-4 rounded-lg text-sm text-gray-700 mb-4">
        Audio files are automatically processed for AI voice-clone protection.
      </div>
    );
  }

  return (
    <div className="bg-gray-50 p-4 rounded-lg space-y-3 mb-4">
      <h2 className="font-semibold text-gray-800">Protection Options</h2>

      <label className="flex items-center gap-3 cursor-pointer">
        <input
          type="checkbox"
          checked={options.removeMetadata}
          onChange={(e) =>
            setOptions({ ...options, removeMetadata: e.target.checked })
          }
          className="w-4 h-4"
        />
        <span>Remove Metadata (GPS, camera, timestamps)</span>
      </label>

      <label className="flex items-center gap-3 cursor-pointer">
        <input
          type="checkbox"
          checked={options.blurSensitive}
          onChange={(e) =>
            setOptions({ ...options, blurSensitive: e.target.checked })
          }
          className="w-4 h-4"
        />
        <span>Blur Sensitive Areas (IDs, plates, phone numbers)</span>
      </label>

      <label className="flex items-center gap-3 cursor-pointer">
        <input
          type="checkbox"
          checked={options.aiProtection}
          onChange={(e) =>
            setOptions({ ...options, aiProtection: e.target.checked })
          }
          className="w-4 h-4"
        />
        <span>Experimental AI Deepfake Protection</span>
      </label>
    </div>
  );
}
