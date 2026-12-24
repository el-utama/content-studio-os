"use strict";
const token = document.querySelector('meta[name="studio-token"]').content;
const byId = id => document.getElementById(id);
const labels = {
  setup: "Persiapan Studio", doctor: "Pemeriksaan perangkat",
  check: "Pemeriksaan konfigurasi", test: "Tes proyek",
  start: "Memulai gateway", stop: "Menghentikan gateway", recover: "Pemulihan", project: "Pendaftaran proyek", shortcut: "Shortcut Desktop"
};
let busy = false;
let closed = false;
let loadedSettings = false;

async function api(path, body) {
  const options = {headers: {"X-Studio-Token": token}};
  if (body !== undefined) {
    options.method = "POST";
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Permintaan gagal.");
  return data;
}
function error(message = "") {
  byId("error").textContent = message;
  byId("error").hidden = !message;
}
function setBusy(value) {
  busy = value;
  document.querySelectorAll("[data-action], #close").forEach(b => b.disabled = value);
}
function gateway(state) {
  const badge = byId("badge");
  badge.className = "badge";
  if (state.gateway_ready) {
    badge.textContent = "Siap";
    badge.classList.add("ready");
  } else if (state.phase === "stopped") {
    badge.textContent = "Berhenti";
  } else {
    badge.textContent = state.phase === "unresponsive" ? "Perlu diperiksa" : "Belum siap";
    badge.classList.add("warn");
  }
}
async function refresh() {
  if (closed) return;
  try {
    const data = await api("/api/status");
    gateway(data.gateway);
    byId("shortcut").hidden = !data.desktop_shortcut;
    if (!loadedSettings && data.settings) {
      byId("hermes").value = data.settings.hermes === "hermes" ? "" : data.settings.hermes;
      byId("ports").value = (data.settings.ports || []).join(", ");
      byId("no-tcp").checked = !!data.settings.no_tcp;
      byId("ports").disabled = byId("no-tcp").checked;
      byId("renderer").checked = data.settings.renderer !== false;
      loadedSettings = true;
    }
    const job = data.job;
    setBusy(!!job && job.state === "running");
    if (job) {
      byId("activity-title").textContent = labels[job.action] || "Aktivitas";
      byId("activity-message").textContent = job.state === "running"
        ? "Sedang berjalan. Tunggu sampai selesai."
        : job.message || "";
      const list = byId("diagnostics");
      list.replaceChildren();
      list.hidden = !job.details;
      for (const item of job.details || []) {
        const row = document.createElement("li");
        row.textContent = item.name + " — " + (item.available ? "Tersedia" : "Perlu diperiksa")
          + (item.available && item.detail ? " (" + item.detail + ")" : "");
        list.appendChild(row);
      }
      byId("log-details").hidden = !job.log;
      if (byId("log-text").dataset.job !== job.id) {
        byId("log-text").hidden = true;
        byId("log-text").textContent = "";
      }
    }
  } catch (e) {
    error("Panel tidak dapat menghubungi layanan lokal. " + e.message);
  }
}
function options(action) {
  const noTcp = byId("no-tcp").checked;
  const raw = byId("ports").value.trim();
  let ports = [];
  if (action === "start" && !noTcp) {
    ports = raw.split(",").map(x => Number(x.trim()));
    if (!raw || ports.some(p => !Number.isInteger(p) || p < 1 || p > 65535)) {
      throw new Error("Pilih tanpa TCP atau isi port yang valid di pengaturan gateway.");
    }
  }
  return {hermes: byId("hermes").value.trim(), renderer: byId("renderer").checked,
          no_tcp: noTcp, ports};
}
document.querySelectorAll("[data-action]").forEach(button => {
  button.addEventListener("click", async () => {
    error();
    try {
      const action = button.dataset.action;
      const opts = options(action);
      if (action === "shortcut" && !confirm("Buat shortcut Content Studio di Desktop akun Windows ini?")) return;
      if (action === "recover" && !confirm("Periksa reservasi gateway yang terhenti?")) return;
      if (action === "setup" && !confirm("Pasang dependensi proyek dan buat home Hermes khusus? Unduhan mungkin diperlukan.")) return;
      await api("/api/action", {action, options: opts});
      setBusy(true);
      await refresh();
    } catch (e) {
      error(e.message);
      setBusy(false);
    }
  });
});
byId("no-tcp").addEventListener("change", () => {
  byId("ports").disabled = byId("no-tcp").checked;
});
byId("refresh").addEventListener("click", refresh);
byId("show-log").addEventListener("click", async () => {
  try {
    const data = await api("/api/log");
    byId("log-text").textContent = data.text;
    byId("log-text").dataset.job = (await api("/api/status")).job?.id || "";
    byId("log-text").hidden = false;
  } catch (e) { error(e.message); }
});
byId("close").addEventListener("click", async () => {
  if (!confirm("Tutup panel? Gateway yang aktif akan tetap berjalan.")) return;
  try {
    await api("/api/close", {});
    closed = true;
    setBusy(true);
    byId("activity-title").textContent = "Panel ditutup";
    byId("activity-message").textContent = "Kamu boleh menutup tab ini. Gateway tetap mengikuti status terakhir.";
    byId("badge").textContent = "Panel ditutup";
  } catch (e) { error(e.message); }
});
refresh();
setInterval(refresh, 2000);
