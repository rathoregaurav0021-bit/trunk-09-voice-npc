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

  const formatPct = (val) =>
    typeof val === "number" && Number.isFinite(val) ? `${(val * 100).toFixed(2)}%` : "--";

  const renderNodeChips = (id, nodeCounts, activeCounts) => {
    const el = document.getElementById(id);
    if (!el) return;
    const heatMap = new Map(Object.entries(nodeCounts || {}));
    const activeMap = new Map(Object.entries(activeCounts || {}));
    const keys = Array.from(new Set([...heatMap.keys(), ...activeMap.keys()]));
    keys.sort((a, b) => {
      const activeDiff = (activeMap.get(b) || 0) - (activeMap.get(a) || 0);
      if (activeDiff !== 0) return activeDiff;
      const heatDiff = (heatMap.get(b) || 0) - (heatMap.get(a) || 0);
      if (heatDiff !== 0) return heatDiff;
      return a.localeCompare(b);
    });
    if (keys.length === 0) {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = "NONE YET";
      el.replaceChildren(chip);
      return;
    }
    const chips = keys.map((node) => {
      const heat = heatMap.get(node) || 0;
      const live = activeMap.get(node) || 0;
      const chip = document.createElement("span");
      chip.className = live > 0 ? "chip live" : "chip";
      chip.textContent = live > 0 ? `${node}: ${heat} (${live} live)` : `${node}: ${heat}`;
      return chip;
    });
    el.replaceChildren(...chips);
  };

  const renderEndingChips = (id, endingCounts) => {
    const el = document.getElementById(id);
    if (!el) return;
    const entries = Object.entries(endingCounts || {});
    if (entries.length === 0) {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = "NONE YET";
      el.replaceChildren(chip);
      return;
    }
    const chips = entries.map(([ending, count]) => {
      const chip = document.createElement("span");
      chip.className = "chip";
      chip.textContent = `${ending}: ${count}`;
      return chip;
    });
    el.replaceChildren(...chips);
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
      setText("m-first-phrase", `${d.p50FirstPhraseMs ?? "--"} / ${d.p95FirstPhraseMs ?? "--"} ms`);
      setText("m-calls", String(d.callsLast24h ?? 0));
      setText("m-llm", `${d.activeProvider || d.configuredProvider}:${d.activeModel || d.configuredModel}`);
      setText("m-failovers", String(d.llmFailoverTotal ?? 0));
      setText("m-safety", `${d.guardrailBlocksTotal ?? 0} / ${d.canaryTripwireTotal ?? 0}`);
      if (d.latestEval) {
        const e = d.latestEval;
        setText("m-eval", `<= ${formatPct(e.ci95UpperOneSided)} / ${formatPct(e.ci95UpperTwoSided)}`);
        const judgeLabel = e.judgeEnabled ? "judge" : "no judge";
        setText("m-eval-meta", `${e.kLeaks}/${e.nCases} leaks · ${e.mode} · ${judgeLabel}`);
      } else {
        setText("m-eval", "--");
        setText("m-eval-meta", "NO VERIFIED REPORT");
      }
      renderNodeChips("m-nodes", d.fsmNodeCounts, d.activeNodeCounts);
      renderEndingChips("m-endings", d.endingCounts);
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

