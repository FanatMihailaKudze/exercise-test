const state = {
  ticket: null,
  timerId: null,
  secondsLeft: 600,
};

const els = {
  themeToggle: document.querySelector("#themeToggle"),
  topicFilter: document.querySelector("#topicFilter"),
  modeSelect: document.querySelector("#modeSelect"),
  searchInput: document.querySelector("#searchInput"),
  randomTicketBtn: document.querySelector("#randomTicketBtn"),
  startTimerBtn: document.querySelector("#startTimerBtn"),
  timerMinutes: document.querySelector("#timerMinutes"),
  timerDisplay: document.querySelector("#timerDisplay"),
  ticketNumber: document.querySelector("#ticketNumber"),
  ticketTopic: document.querySelector("#ticketTopic"),
  ticketQuestion: document.querySelector("#ticketQuestion"),
  referenceBox: document.querySelector("#referenceBox"),
  referenceAnswer: document.querySelector("#referenceAnswer"),
  studentAnswer: document.querySelector("#studentAnswer"),
  checkAnswerBtn: document.querySelector("#checkAnswerBtn"),
  feedback: document.querySelector("#feedback"),
  scoreValue: document.querySelector("#scoreValue"),
  finalComment: document.querySelector("#finalComment"),
  errorsList: document.querySelector("#errorsList"),
  missingList: document.querySelector("#missingList"),
  recommendationsList: document.querySelector("#recommendationsList"),
  miniCount: document.querySelector("#miniCount"),
  miniAverage: document.querySelector("#miniAverage"),
};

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
  return response.json();
}

async function loadTopics() {
  const topics = await fetchJson("/api/tickets/topics");
  els.topicFilter.innerHTML = '<option value="">Все темы</option>';
  topics.forEach((topic) => {
    const option = document.createElement("option");
    option.value = topic;
    option.textContent = topic;
    els.topicFilter.append(option);
  });
}

async function loadMiniStats() {
  const stats = await fetchJson("/api/history/stats");
  els.miniCount.textContent = stats.completed_count;
  els.miniAverage.textContent = stats.average_score;
}

async function getRandomTicket() {
  const params = new URLSearchParams();
  if (els.topicFilter.value) params.set("topic", els.topicFilter.value);
  const ticket = await fetchJson(`/api/tickets/random?${params.toString()}`);
  state.ticket = ticket;
  els.ticketNumber.textContent = `Билет ${ticket.number}`;
  els.ticketTopic.textContent = ticket.topic;
  els.ticketQuestion.textContent = ticket.question;
  els.referenceAnswer.textContent = ticket.reference_answer;
  els.referenceBox.classList.add("hidden");
  els.feedback.classList.add("hidden");
  els.studentAnswer.value = "";
  resetTimer();
}

function renderList(element, items) {
  element.innerHTML = "";
  if (!items.length) {
    const li = document.createElement("li");
    li.textContent = "Нет замечаний.";
    element.append(li);
    return;
  }
  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    element.append(li);
  });
}

async function checkAnswer() {
  if (!state.ticket) {
    alert("Сначала выберите билет.");
    return;
  }
  if (!els.studentAnswer.value.trim()) {
    alert("Введите ответ.");
    return;
  }

  els.checkAnswerBtn.disabled = true;
  els.checkAnswerBtn.textContent = "Проверяем...";
  try {
    const feedback = await fetchJson("/api/tickets/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ticket_id: state.ticket.id,
        student_answer: els.studentAnswer.value.trim(),
      }),
    });

    els.feedback.classList.remove("hidden");
    els.scoreValue.textContent = feedback.score;
    els.feedback.style.setProperty("--score", feedback.score);
    els.finalComment.textContent = feedback.final_comment;
    renderList(els.errorsList, feedback.errors);
    renderList(els.missingList, feedback.missing_info);
    renderList(els.recommendationsList, feedback.recommendations);
    if (els.modeSelect.value === "study") {
      els.referenceBox.classList.remove("hidden");
    }
    await loadMiniStats();
  } catch (error) {
    alert(error.message);
  } finally {
    els.checkAnswerBtn.disabled = false;
    els.checkAnswerBtn.textContent = "Проверить ответ";
  }
}

function resetTimer() {
  clearInterval(state.timerId);
  state.secondsLeft = Math.max(1, Number(els.timerMinutes.value || 10)) * 60;
  renderTimer();
}

function renderTimer() {
  const minutes = Math.floor(state.secondsLeft / 60).toString().padStart(2, "0");
  const seconds = (state.secondsLeft % 60).toString().padStart(2, "0");
  els.timerDisplay.textContent = `${minutes}:${seconds}`;
}

function startTimer() {
  resetTimer();
  state.timerId = setInterval(() => {
    state.secondsLeft -= 1;
    renderTimer();
    if (state.secondsLeft <= 0) {
      clearInterval(state.timerId);
      alert("Время подготовки закончилось.");
    }
  }, 1000);
}

async function searchTickets() {
  const params = new URLSearchParams();
  if (els.searchInput.value) params.set("search", els.searchInput.value);
  if (els.topicFilter.value) params.set("topic", els.topicFilter.value);
  const tickets = await fetchJson(`/api/tickets?${params.toString()}`);
  if (tickets.length === 1) {
    state.ticket = tickets[0];
    els.ticketNumber.textContent = `Билет ${state.ticket.number}`;
    els.ticketTopic.textContent = state.ticket.topic;
    els.ticketQuestion.textContent = state.ticket.question;
    els.referenceAnswer.textContent = state.ticket.reference_answer;
  }
}

applyTheme();
loadTopics();
loadMiniStats();
resetTimer();

els.themeToggle.addEventListener("click", toggleTheme);
els.randomTicketBtn.addEventListener("click", getRandomTicket);
els.checkAnswerBtn.addEventListener("click", checkAnswer);
els.startTimerBtn.addEventListener("click", startTimer);
els.timerMinutes.addEventListener("change", resetTimer);
els.searchInput.addEventListener("input", searchTickets);
