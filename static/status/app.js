(() => {
  const tokenInput = document.getElementById("token-input");
  const connectBtn = document.getElementById("connect-btn");
  const lamp = document.getElementById("status-lamp");
  const label = document.getElementById("status-label");
  let timer = null;

  const setText = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
  };

  async function refresh() {
    const token = tokenInput.value.trim();
    if (!token) return;
    try {
      const res = await fetch("/api/status", {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) {
        lamp.className = "lamp error";
        label.textContent = res.status === 401 ? "UNAUTHORIZED" : `HTTP ${res.status}`;
        return;
      }
      const d = await res.json();
      lamp.className = d.maintenanceMode ? "lamp error" : "lamp live";
      label.textContent = d.maintenanceMode ? "MAINTENANCE" : "ONLINE";
      setText("m-active", `${d.activeCalls ?? 0} / ${d.maxConcurrentCalls ?? 15}`);
      setText("m-spend", `$${d.dailySpendUsd ?? "0.00"} / $${d.dailySpendCapUsd ?? "1.50"}`);
      setText("m-latency", `${d.p50E2eMs ?? "--"} / ${d.p95E2eMs ?? "--"} ms`);
      setText("m-calls", String(d.callsLast24h ?? 0));
      setText("m-llm", `${d.activeProvider || d.configuredProvider}:${d.activeModel || d.configuredModel}`);
      setText("m-safety", `${d.guardrailBlocksTotal ?? 0} / ${d.canaryTripwireTotal ?? 0}`);
      setText("m-meta", `TRANSPORT: ${d.transportMode} // REGION: ${d.flyRegion}`);
    } catch {
      lamp.className = "lamp error";
      label.textContent = "OFFLINE";
    }
  }

  connectBtn.addEventListener("click", () => {
    refresh();
    if (timer) clearInterval(timer);
    timer = setInterval(refresh, 5000);
  });
})();

