const $ = (sel) => document.querySelector(sel);

function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  localStorage.setItem("theme", theme);
  $("#themeBtnText").textContent = theme === "dark" ? "亮色" : "暗色";
}

function initTheme() {
  const saved = localStorage.getItem("theme");
  if (saved === "light" || saved === "dark") return setTheme(saved);
  const prefersDark = window.matchMedia?.("(prefers-color-scheme: dark)")?.matches;
  setTheme(prefersDark ? "dark" : "light");
}

function toast(msg) {
  const el = $("#toast");
  el.textContent = msg;
  el.classList.add("on");
  window.clearTimeout(toast._t);
  toast._t = window.setTimeout(() => el.classList.remove("on"), 2200);
}

function parseStartMonth(range) {
  // 2025.12-2026.01
  const m = String(range || "").match(/^(\d{4})\.(\d{2})-/);
  if (!m) return 0;
  return Number(m[1]) * 100 + Number(m[2]);
}

function escapeHtml(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function loadResume() {
  const res = await fetch("./data/resume.json", { cache: "no-store" });
  if (!res.ok) throw new Error("无法读取 data/resume.json");
  return await res.json();
}

function renderHero(data) {
  document.title = `${data.name}｜个人主页`;

  $("#brandName").textContent = data.name;
  $("#name").textContent = data.name;
  $("#footerName").textContent = data.name;

  $("#title").textContent = data.hero?.title || "";
  $("#intro").textContent = data.hero?.intro || "";
  $("#personalInfo").textContent = data.personalInfoText || "";

  const highlightList = $("#highlights");
  const topSkills = (data.skillTags || [])
    .slice()
    .sort((a, b) => (b.level || 0) - (a.level || 0))
    .slice(0, 4)
    .map((x) => x.name)
    .join(" / ");

  const eduTop = (data.education || [])[0];
  const bullets = [
    topSkills ? `技术关键词：${topSkills}` : null,
    eduTop ? `教育背景：${eduTop.school}（${eduTop.time}）` : null,
    `亮/暗色模式切换 + 一键复制分享链接`,
  ].filter(Boolean);

  highlightList.innerHTML = bullets.map((b) => `<li>${escapeHtml(b)}</li>`).join("");
}

function renderTimeline(data) {
  const all = (data.timeline || []).slice().sort((a, b) => parseStartMonth(b.time) - parseStartMonth(a.time));

  const container = $("#timelineList");
  const render = (filter) => {
    const items = filter === "all" ? all : all.filter((x) => x.type === filter);
    container.innerHTML = items
      .map((it) => {
        const title = it.title || "经历条目";
        const highlights = (it.highlights || []).map((h) => `<li>${escapeHtml(h)}</li>`).join("");
        return `
          <div class="t-item">
            <div class="card">
              <div class="t-head">
                <div class="t-title">${escapeHtml(title)}</div>
                <div class="t-meta">${escapeHtml(it.time)} · ${escapeHtml(it.org || "")}</div>
              </div>
              <div style="margin-top:10px; display:flex; gap:10px; flex-wrap:wrap;">
                <span class="chip">${escapeHtml(it.type)}</span>
              </div>
              <ul class="bullet">${highlights}</ul>
            </div>
          </div>
        `;
      })
      .join("");
  };

  const buttons = Array.from(document.querySelectorAll(".segmented .seg"));
  buttons.forEach((btn) => {
    btn.addEventListener("click", () => {
      buttons.forEach((b) => b.classList.remove("on"));
      btn.classList.add("on");
      render(btn.dataset.filter);
    });
  });

  render("all");
}

function renderSkills(data) {
  const cloud = $("#skillCloud");
  const tags = (data.skillTags || []).slice().sort((a, b) => (b.level || 0) - (a.level || 0));
  cloud.innerHTML = tags
    .map((t) => {
      const level = Number(t.level || 1);
      const cls = level >= 3 ? "lv3" : level === 2 ? "lv2" : "lv1";
      const tip = level >= 3 ? "熟练" : level === 2 ? "掌握" : "了解";
      return `<span class="tag ${cls}" title="${tip}">${escapeHtml(t.name)}</span>`;
    })
    .join("");

  $("#skillDetail").textContent = data.skillDetailText || "";
}

function renderEducation(data) {
  const wrap = $("#eduCards");
  wrap.innerHTML = (data.education || [])
    .map(
      (e) => `
        <div class="card">
          <div class="edu-meta">${escapeHtml(e.time || "")}</div>
          <div class="edu-title">${escapeHtml(e.school || "")}</div>
          <div class="muted" style="margin-top:6px; font-weight:700;">${escapeHtml(e.major || "")}</div>
        </div>
      `
    )
    .join("");
}

function linkOrEmpty(label, url) {
  const u = String(url || "").trim();
  if (!u) return `<div class="muted">${escapeHtml(label)}：未提供</div>`;
  const href = u.startsWith("http") ? u : `https://${u}`;
  return `<div><a href="${escapeHtml(href)}" target="_blank" rel="noreferrer">${escapeHtml(label)}：${escapeHtml(u)}</a></div>`;
}

function renderContact(data) {
  const emails = data.contacts?.emails || [];
  const phones = data.contacts?.phones || [];
  const github = data.contacts?.github || "";
  const linkedin = data.contacts?.linkedin || "";

  $("#emailList").innerHTML =
    emails.length > 0
      ? emails.map((e) => `<div><a href="mailto:${escapeHtml(e)}">${escapeHtml(e)}</a></div>`).join("")
      : `<div class="muted">未提供</div>`;

  $("#phoneList").innerHTML =
    phones.length > 0
      ? phones.map((p) => `<div><a href="tel:${escapeHtml(p)}">${escapeHtml(p)}</a></div>`).join("")
      : `<div class="muted">未提供</div>`;

  $("#socialLinks").innerHTML = [linkOrEmpty("GitHub", github), linkOrEmpty("LinkedIn", linkedin)].join("");

  $("#about").textContent = data.about || "";
  $("#year").textContent = String(new Date().getFullYear());
}

function initCopyLink() {
  $("#copyLinkBtn").addEventListener("click", async () => {
    const url = window.location.href;
    try {
      await navigator.clipboard.writeText(url);
      toast("已复制链接，可直接分享");
    } catch {
      // 降级方案
      const ta = document.createElement("textarea");
      ta.value = url;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      toast("已复制链接（兼容模式）");
    }
  });
}

async function main() {
  initTheme();
  $("#themeBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "light";
    setTheme(cur === "dark" ? "light" : "dark");
  });
  initCopyLink();

  try {
    const data = await loadResume();
    renderHero(data);
    renderTimeline(data);
    renderSkills(data);
    renderEducation(data);
    renderContact(data);
  } catch (e) {
    console.error(e);
    toast("加载简历数据失败：请用本地服务器打开（见 README）");
  }
}

main();

