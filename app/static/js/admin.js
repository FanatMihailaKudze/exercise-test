const els = {
  themeToggle: document.querySelector("#themeToggle"),
  form: document.querySelector("#ticketForm"),
  ticketId: document.querySelector("#ticketId"),
  number: document.querySelector("#number"),
  topic: document.querySelector("#topic"),
  question: document.querySelector("#question"),
  referenceAnswer: document.querySelector("#referenceAnswer"),
  resetFormBtn: document.querySelector("#resetFormBtn"),
  importJson: document.querySelector("#importJson"),
  importBtn: document.querySelector("#importBtn"),
  adminSearch: document.querySelector("#adminSearch"),
  ticketsList: document.querySelector("#ticketsList"),
};

let tickets = [];

function applyTheme() {
  document.documentElement.dataset.theme = localStorage.getItem("theme") || "light";
}

function toggleTheme() {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  localStorage.setItem("theme", next);
  applyTheme();
}

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Ошибка запроса" }));
    throw new Error(error.detail || "Ошибка запроса");
  }
  if (response.status === 204) return null;
  return response.json();
}

function resetForm() {
  els.ticketId.value = "";
  els.number.value = "";
  els.topic.value = "Общее";
  els.question.value = "";
  els.referenceAnswer.value = "";
}

function fillForm(ticket) {
  els.ticketId.value = ticket.id;
  els.number.value = ticket.number;
  els.topic.value = ticket.topic;
  els.question.value = ticket.question;
  els.referenceAnswer.value = ticket.reference_answer;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderTickets() {
  const query = els.adminSearch.value.toLowerCase();
  const filtered = tickets.filter((ticket) => {
    return `${ticket.number} ${ticket.topic} ${ticket.question}`.toLowerCase().includes(query);
  });
  els.ticketsList.innerHTML = "";
  filtered.forEach((ticket) => {
    const row = document.createElement("article");
    row.className = "ticket-row";
    row.innerHTML = `
      <header>
        <strong>Билет ${ticket.number} · ${escapeHtml(ticket.topic)}</strong>
        <div class="ticket-actions">
          <button class="secondary-button" data-edit="${ticket.id}" type="button">Редактировать</button>
          <button class="secondary-button" data-delete="${ticket.id}" type="button">Удалить</button>
        </div>
      </header>
      <p>${escapeHtml(ticket.question)}</p>
    `;
    els.ticketsList.append(row);
  });
}

async function loadTickets() {
  tickets = await fetchJson("/api/tickets");
  renderTickets();
}

async function saveTicket(event) {
  event.preventDefault();
  const payload = {
    number: Number(els.number.value),
    topic: els.topic.value.trim(),
    question: els.question.value.trim(),
    reference_answer: els.referenceAnswer.value.trim(),
  };
  const id = els.ticketId.value;
  await fetchJson(id ? `/api/admin/tickets/${id}` : "/api/admin/tickets", {
    method: id ? "PUT" : "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  resetForm();
  await loadTickets();
}

async function deleteTicket(id) {
  if (!confirm("Удалить билет?")) return;
  await fetchJson(`/api/admin/tickets/${id}`, { method: "DELETE" });
  await loadTickets();
}

async function importTickets() {
  const payload = JSON.parse(els.importJson.value);
  await fetchJson("/api/admin/tickets/import", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  els.importJson.value = "";
  await loadTickets();
}

applyTheme();
loadTickets().catch((error) => alert(error.message));

els.themeToggle.addEventListener("click", toggleTheme);
els.form.addEventListener("submit", saveTicket);
els.resetFormBtn.addEventListener("click", resetForm);
els.adminSearch.addEventListener("input", renderTickets);
els.importBtn.addEventListener("click", () => importTickets().catch((error) => alert(error.message)));
els.ticketsList.addEventListener("click", (event) => {
  const editId = event.target.dataset.edit;
  const deleteId = event.target.dataset.delete;
  if (editId) fillForm(tickets.find((ticket) => ticket.id === Number(editId)));
  if (deleteId) deleteTicket(deleteId).catch((error) => alert(error.message));
});
