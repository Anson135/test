const api = typeof browser !== "undefined" ? browser : chrome;
const BUILTIN_RULES = [
  "roblox.com","rbxcdn.com","minecraft.net","minecraft.com","poki.com",
  "crazygames.com","coolmathgames.com","miniclip.com","kongregate.com",
  "addictinggames.com","y8.com","friv.com","armorgames.com",
  "silvergames.com","now.gg","kizi.com","itch.io","newgrounds.com",
  "store.steampowered.com","steamcommunity.com","epicgames.com",
  "fortnite.com","leagueoflegends.com","playvalorant.com","riotgames.com",
  "battle.net","blizzard.com","ubisoft.com","gog.com"
];

async function getState() {
  const data = await api.storage.local.get(["commitment", "customDomains"]);
  return {
    commitment: data.commitment || null,
    customDomains: data.customDomains || []
  };
}

function makeRules(domains) {
  return domains.map((domain, index) => ({
    id: index + 1,
    priority: 1,
    action: { type: "block" },
    condition: {
      urlFilter: `||${domain}^`,
      resourceTypes: ["main_frame", "sub_frame"]
    }
  }));
}

async function syncRules() {
  const state = await getState();
  const active = state.commitment &&
    state.commitment.active &&
    Date.now() < state.commitment.endsAt;
  const domains = [...new Set([...BUILTIN_RULES, ...state.customDomains])];
  const desired = active ? makeRules(domains) : [];
  const existing = await api.declarativeNetRequest.getDynamicRules();
  await api.declarativeNetRequest.updateDynamicRules({
    removeRuleIds: existing.map(rule => rule.id),
    addRules: desired
  });
}

async function updateExpiry() {
  const state = await getState();
  if (state.commitment && state.commitment.active) {
    const now = Date.now();
    const c = state.commitment;
    const expired = now >= c.endsAt;
    const reflectionComplete = c.cancelRequestedAt &&
      now >= c.cancelRequestedAt + 24 * 60 * 60 * 1000;
    if (expired || reflectionComplete) {
      c.active = false;
      c.cancelledAt = now;
      await api.storage.local.set({ commitment: c });
    }
  }
  await syncRules();
}

api.runtime.onInstalled.addListener(() => {
  api.alarms.create("gameblock-expiry", { periodInMinutes: 1 });
  updateExpiry();
});
api.runtime.onStartup.addListener(() => {
  api.alarms.create("gameblock-expiry", { periodInMinutes: 1 });
  updateExpiry();
});
api.alarms.onAlarm.addListener(alarm => {
  if (alarm.name === "gameblock-expiry") updateExpiry();
});
api.storage.onChanged.addListener((changes, area) => {
  if (area === "local" && (changes.commitment || changes.customDomains)) syncRules();
});
syncRules();