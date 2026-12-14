const api = typeof browser !== "undefined" ? browser : chrome;
const $ = id => document.getElementById(id);
const BUILTIN = ["roblox.com","rbxcdn.com","minecraft.net","minecraft.com","poki.com",
"crazygames.com","coolmathgames.com","miniclip.com","kongregate.com","addictinggames.com",
"y8.com","friv.com","armorgames.com","silvergames.com","now.gg","kizi.com","itch.io",
"newgrounds.com","store.steampowered.com","steamcommunity.com","epicgames.com","fortnite.com",
"leagueoflegends.com","playvalorant.com","riotgames.com","battle.net","blizzard.com","ubisoft.com","gog.com"];
function validDomain(s) {
  const d = s.trim().toLowerCase().replace(/^https?:\/\//, "").split("/")[0];
  return /^(?=.{1,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}$/.test(d) ? d : null;
}
async function read() {
  const data = await api.storage.local.get(["commitment","customDomains"]);
  return { c: data.commitment || null, domains: data.customDomains || [] };
}
async function render() {
  const {c, domains} = await read();
  if (c && c.active && Date.now() < c.endsAt) {
    $("currentStatus").textContent = "Protection is active";
    $("currentDetails").textContent = `Started ${new Date(c.startedAt).toLocaleDateString()} · Ends ${new Date(c.endsAt).toLocaleDateString()}`;
  } else {
    $("currentStatus").textContent = "No active commitment";
    $("currentDetails").textContent = "When you're ready, choose a period below.";
  }
  $("domains").innerHTML = "";
  domains.forEach(domain => {
    const li = document.createElement("li");
    const span = document.createElement("span"); span.textContent = domain;
    const btn = document.createElement("button"); btn.textContent = "Remove"; btn.className = "remove";
    btn.addEventListener("click", async () => {
      const latest = await read();
      await api.storage.local.set({customDomains: latest.domains.filter(x => x !== domain)});
      render();
    });
    li.append(span, btn); $("domains").append(li);
  });
}
$("start").addEventListener("click", async () => {
  const {c} = await read();
  if (c && c.active && Date.now() < c.endsAt) {
    $("message").textContent = "A commitment is already active.";
    return;
  }
  const days = Number($("period").value);
  const now = Date.now();
  await api.storage.local.set({commitment:{active:true,startedAt:now,endsAt:now+days*86400000,days}});
  $("message").textContent = `Your ${days}-day commitment has started. Website restrictions are now active.`;
  render();
});
$("add").addEventListener("click", async () => {
  const domain = validDomain($("domain").value);
  if (!domain) { $("message").textContent = "Enter a valid domain, e.g. example-game.com."; return; }
  const {domains} = await read();
  if (!domains.includes(domain) && !BUILTIN.includes(domain)) domains.push(domain);
  await api.storage.local.set({customDomains:domains});
  $("domain").value = ""; $("message").textContent = `${domain} added to your custom list.`; render();
});
$("cancel").addEventListener("click", async () => {
  const {c} = await read();
  if (!c || !c.active) { $("message").textContent = "There is no active commitment."; return; }
  if (c.cancelRequestedAt) { $("message").textContent = `Cancellation already requested. It becomes available after ${new Date(c.cancelRequestedAt+86400000).toLocaleString()}.`; return; }
  c.cancelRequestedAt = Date.now();
  await api.storage.local.set({commitment:c});
  $("message").textContent = "Cancellation requested. Restrictions will end after the 24-hour reflection period.";
});
$("emergency").addEventListener("click", async () => {
  const confirmed = window.confirm("Emergency override immediately ends this browser commitment and removes its website restrictions. Continue?");
  if (!confirmed) return;
  const {c} = await read();
  if (c) { c.active = false; c.emergencyOverrideAt = Date.now(); await api.storage.local.set({commitment:c}); }
  $("message").textContent = "Emergency override used. Website restrictions are disabled.";
  render();
});
async function checkCancellation() {
  const {c} = await read();
  if (c && c.active && c.cancelRequestedAt && Date.now() >= c.cancelRequestedAt+86400000) {
    c.active = false; c.cancelledAt = Date.now();
    await api.storage.local.set({commitment:c});
    $("message").textContent = "The reflection period is complete. Your commitment has ended.";
  }
}
checkCancellation().then(render);