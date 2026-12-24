const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function checkHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error("Backend unhealthy");
  return res.json();
}

export async function protectImage(file, options) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("remove_metadata", options.removeMetadata);
  formData.append("blur_sensitive", options.blurSensitive);
  formData.append("ai_protection", options.aiProtection);

  const res = await fetch(`${API_BASE}/api/protect-image`, { method: "POST", body: formData, }); if (!res.ok) throw new Error("Image protection failed"); return res; }  export async function protectAudio(file) { const formData = new FormData(); formData.append("file", file);  const res = await fetch(`${API_BASE}/api/protect-audio`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error("Audio protection failed");
  return res;
}

export async function parseProtectionResponse(res) {
  const reportHeader = res.headers.get("X-Privacy-Report");
  let risks = [];

  if (reportHeader) {
    try {
      const report = JSON.parse(reportHeader);
      if (report.gps_found) risks.push("GPS coordinates detected & removed");
      if (report.metadata_removed) risks.push("Image metadata stripped");
      if (report.detected_text?.length) risks.push(`Sensitive text found: ${report.detected_text.join(", ")}`);
      if (report.blurred_objects?.length) risks.push(`Blurred objects: ${report.blurred_objects.join(", ")}`);
      if (report.ai_protection_applied) risks.push("Experimental AI protection applied");
    } catch (e) {
      console.error("Failed to parse X-Privacy-Report", e);
    }
  }

  const blob = await res.blob();
  return {
    risks,
    fileUrl: URL.createObjectURL(blob),
    filename: null,
  };
}