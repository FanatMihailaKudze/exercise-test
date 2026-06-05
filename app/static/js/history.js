const themeToggle = document.querySelector("#themeToggle");

function applyTheme() {
  document.documentElement.dataset.theme = localStorage.getItem("theme") || "light";
}

function toggleTheme() {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  localStorage.setItem("theme", next);
  applyTheme();
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error("Ошибка загрузки данных");
  return response.json();
}

function drawChart(progress) {
  const canvas = document.querySelector("#progressChart");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = getComputedStyle(document.documentElement).getPropertyValue("--line");
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i += 1) {
    const y = 20 + i * 70;
    ctx.beginPath();
    ctx.moveTo(40, y);
    ctx.lineTo(canvas.width - 20, y);
    ctx.stroke();
  }

  if (!progress.length) {
    ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue("--muted");
    ctx.font = "18px system-ui";
    ctx.fillText("Пока нет результатов", 40, 170);
    return;
  }

  const points = progress.map((item, index) => {
    const x = 40 + (index * (canvas.width - 80)) / Math.max(1, progress.length - 1);
    const y = 300 - item.score * 2.6;
    return { x, y, score: item.score };
  });

  ctx.strokeStyle = getComputedStyle(document.documentElement).getPropertyValue("--primary");
  ctx.lineWidth = 4;
  ctx.beginPath();
  points.forEach((point, index) => {
    if (index === 0) ctx.moveTo(point.x, point.y);
    else ctx.lineTo(point.x, point.y);
  });
  ctx.stroke();

  points.forEach((point) => {
    ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue("--accent");
    ctx.beginPath();
    ctx.arc(point.x, point.y, 6, 0, Math.PI * 2);
    ctx.fill();
  });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderHistory(items) {
  const list = document.querySelector("#historyList");
  list.innerHTML = "";
  if (!items.length) {
    list.innerHTML = '<article class="history-item">История пока пустая.</article>';
    return;
  }
  items.forEach((item) => {
    const article = document.createElement("article");
    article.className = "history-item";
    article.innerHTML = `
      <header>
        <strong>Билет ${item.ticket_number} · ${escapeHtml(item.ticket_topic)}</strong>
        <span>${new Date(item.created_at).toLocaleString()} · ${item.score}/100</span>
      </header>
      <p>${escapeHtml(item.question)}</p>
      <details>
        <summary>Ответ и комментарий</summary>
        <p><strong>Ваш ответ:</strong> ${escapeHtml(item.student_answer)}</p>
        <p><strong>Комментарий:</strong> ${escapeHtml(item.final_comment)}</p>
      </details>
    `;
    list.append(article);
  });
}

async function init() {
  applyTheme();
  const [stats, history] = await Promise.all([fetchJson("/api/history/stats"), fetchJson("/api/history")]);
  document.querySelector("#averageScore").textContent = stats.average_score;
  document.querySelector("#completedCount").textContent = stats.completed_count;
  document.querySelector("#bestScore").textContent = stats.best_score ?? 0;
  document.querySelector("#worstScore").textContent = stats.worst_score ?? 0;
  drawChart(stats.progress);
  renderHistory(history);
}

themeToggle.addEventListener("click", toggleTheme);
init().catch((error) => alert(error.message));
