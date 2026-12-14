const api = typeof browser !== "undefined" ? browser : chrome;
const $ = id => document.getElementById(id);
function fmt(ms) {
  const d = Math.max(0, Math.ceil(ms / 86400000));
  return `${d} day${d === 1 ? "" : "s"}`;
}
async function render() {
  const data = await api.storage.local.get(["commitment"]);
  const c = data.commitment;
  if (!c || !c.active || Date.now() >= c.endsAt) {
    $("status").textContent = "Not active";
    $("details").textContent = "Choose a commitment when you're ready.";
    $("progressBar").style.width = "0%";
    $("progressText").textContent = "";
    return;
  }
  const remaining = c.endsAt - Date.now();
  const total = Math.max(1, c.endsAt - c.startedAt);
  const elapsed = Math.min(total, Math.max(0, Date.now() - c.startedAt));
  $("status").textContent = "Protection is active";
  $("details").textContent = `${fmt(remaining)} remaining · Ends ${new Date(c.endsAt).toLocaleDateString()}`;
  $("progressBar").style.width = `${(elapsed / total) * 100}%`;
  $("progressText").textContent = `${Math.round((elapsed / total) * 100)}% completed`;
}
$("manage").addEventListener("click", () => api.runtime.openOptionsPage());
$("options").addEventListener("click", () => api.runtime.openOptionsPage());
render();