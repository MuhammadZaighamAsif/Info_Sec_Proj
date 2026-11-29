// textContent is used everywhere so that a submitted URL can never run as HTML.
const byId = (id) => document.getElementById(id);

const listItem = (text) => {
  const item = document.createElement("li");
  item.textContent = text;
  return item;
};

async function showHistory() {
  const response = await fetch("/api/history");
  if (!response.ok) return;
  const data = await response.json();
  byId("history").hidden = !data.enabled || data.scans.length === 0;
  byId("history-list").replaceChildren(...data.scans.map((scan) => listItem(
    `${scan.scanned_at}: ${scan.host} (${scan.risk_level}, ${scan.score.toFixed(2)})`)));
}

byId("clear-history").addEventListener("click", async () => {
  await fetch("/api/history", { method: "DELETE" });
  await showHistory();
});

// Hide an old error as soon as the input changes or fails the browser's own check.
for (const type of ["input", "invalid"]) {
  byId("url").addEventListener(type, () => { byId("error").hidden = true; });
}

byId("scan-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const url = byId("url").value.trim();
  byId("error").hidden = true;
  byId("result").hidden = true;

  try {
    const response = await fetch("/api/scan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The scan failed.");

    byId("level").textContent = `${data.risk_level} risk`;
    byId("checked").textContent = url;
    byId("score").textContent = `Model score: ${data.score.toFixed(2)} (0 to 1; not a probability)`;
    const messages = data.warnings.length
      ? data.warnings
      : ["No listed warning signs. This does not mean the link is safe."];
    byId("warnings").replaceChildren(...messages.map(listItem));
    byId("note").textContent = data.note;
    byId("result").className = data.risk_level.toLowerCase();
    byId("result").hidden = false;
    await showHistory();
  } catch (error) {
    byId("error").textContent = error.message;
    byId("error").hidden = false;
  }
});

showHistory();
