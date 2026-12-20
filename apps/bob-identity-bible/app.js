const courses = [
  { title: "Cardiac Physiology", subtitle: "12 of 18 modules", progress: 67, symbol: "♡" },
  { title: "Neuroanatomy", subtitle: "8 of 14 modules", progress: 57, symbol: "N" },
  { title: "Clinical Reasoning", subtitle: "5 of 10 modules", progress: 50, symbol: "CR" }
];

const questions = [
  {
    subject: "Cardiology",
    text: "A patient develops sudden shortness of breath and chest pain after a long flight. Which finding would most strongly support pulmonary embolism?",
    answers: ["Equal blood pressures in both arms", "An elevated D-dimer", "Sudden, non-radiating abdominal pain", "A systolic ejection murmur"],
    correct: 1,
    explanation: "An elevated D-dimer can support the possibility of thromboembolism, but clinical probability and imaging are essential. This question demonstrates why a structured workup matters."
  },
  {
    subject: "Clinical Reasoning",
    text: "Which approach best reflects efficient practice during an unfamiliar topic?",
    answers: ["Re-read the chapter repeatedly", "Use retrieval practice and spaced review", "Highlight every difficult sentence", "Study only immediately before an exam"],
    correct: 1,
    explanation: "Retrieval practice and spaced review strengthen durable recall better than passive rereading."
  },
  {
    subject: "Neuroanatomy",
    text: "Which structure primarily connects the two cerebral hemispheres?",
    answers: ["Thalamus", "Corpus callosum", "Hypothalamus", "Cerebellum"],
    correct: 1,
    explanation: "The corpus callosum is the major commissural tract linking the cerebral hemispheres."
  },
  {
    subject: "Pharmacology",
    text: "A dose-response curve that shifts right without changing the maximum effect usually indicates:",
    answers: ["Competitive antagonism", "Noncompetitive antagonism", "Positive synergism", "Increased efficacy"],
    correct: 0,
    explanation: "A competitive antagonist shifts the agonist dose-response curve right while preserving the maximum effect."
  },
  {
    subject: "Clinical Reasoning",
    text: "What is the most efficient next step after reviewing an incorrect answer?",
    answers: ["Ignore it and move on", "Memorize the correct option", "Explain the principle and retry a related problem", "Study unrelated subjects"],
    correct: 2,
    explanation: "Explaining the underlying concept and retrieving it again turns an error into a useful learning signal."
  }
];

const state = {
  questionIndex: 0,
  selected: null,
  checked: false,
  answered: 0,
  correct: 0,
  seconds: 0,
  timerSeconds: 25 * 60,
  timerRunning: false
};

const saved = JSON.parse(localStorage.getItem("bobPracticeState") || "{}");
if (saved.correct) state.correct = saved.correct;
if (saved.answered) state.answered = saved.answered;

function renderCourses() {
  document.getElementById("courseGrid").innerHTML = courses.map(course => `
    <button class="course-card" data-course="${course.title}">
      <span class="course-art">${course.symbol}</span>
      <span>
        <strong>${course.title}</strong>
        <small>${course.subtitle}</small>
        <span class="course-progress"><span style="width:${course.progress}%"></span></span>
      </span>
    </button>
  `).join("");
}

function renderLibrary(filter = "") {
  const items = [
    ...courses,
    { title: "Pharmacology", subtitle: "16 of 20 modules", progress: 80, symbol: "Rx" },
    { title: "Pathophysiology", subtitle: "9 of 17 modules", progress: 53, symbol: "P" }
  ].filter(item => item.title.toLowerCase().includes(filter.toLowerCase()));
  document.getElementById("libraryGrid").innerHTML = items.length ? items.map(item => `
    <article class="library-item">
      <div class="course-art">${item.symbol}</div>
      <h3>${item.title}</h3>
      <p>${item.subtitle}<br />${item.progress}% complete</p>
    </article>
  `).join("") : `<article class="library-item"><h3>No matches</h3><p>Try another topic.</p></article>`;
}

function renderQuestion() {
  const question = questions[state.questionIndex];
  state.selected = null;
  state.checked = false;
  document.getElementById("questionSubject").textContent = question.subject;
  document.getElementById("questionNumber").textContent = `Question ${state.questionIndex + 1} of ${questions.length}`;
  document.getElementById("questionProgress").style.width = `${((state.questionIndex + 1) / questions.length) * 100}%`;
  document.getElementById("questionText").textContent = question.text;
  document.getElementById("feedback").textContent = "";
  const next = document.getElementById("nextQuestion");
  next.textContent = "Check answer";
  next.disabled = true;
  document.getElementById("answerGrid").innerHTML = question.answers.map((answer, index) => `
    <button class="answer-option" data-answer="${index}">
      <span class="answer-key">${String.fromCharCode(65 + index)}</span>
      <span>${answer}</span>
    </button>
  `).join("");
  updateSessionStats();
}

function updateSessionStats() {
  const accuracy = state.answered ? Math.round((state.correct / state.answered) * 100) : 0;
  document.getElementById("sessionScore").textContent = `${accuracy}%`;
  document.getElementById("answeredCount").textContent = state.answered;
  document.getElementById("correctCount").textContent = state.correct;
  document.getElementById("accuracyStat").textContent = `${accuracy || 84}%`;
  document.getElementById("questionCount").textContent = 248 + state.answered;
}

function selectAnswer(index) {
  if (state.checked) return;
  state.selected = index;
  document.querySelectorAll(".answer-option").forEach((button, buttonIndex) => {
    button.classList.toggle("selected", buttonIndex === index);
  });
  document.getElementById("nextQuestion").disabled = false;
}

function handleQuestionAction() {
  const button = document.getElementById("nextQuestion");
  if (!state.checked) {
    if (state.selected === null) return;
    state.checked = true;
    const question = questions[state.questionIndex];
    state.answered++;
    if (state.selected === question.correct) state.correct++;
    document.querySelectorAll(".answer-option").forEach((option, index) => {
      option.classList.toggle("correct", index === question.correct);
      if (index === state.selected && index !== question.correct) option.classList.add("incorrect");
    });
    document.getElementById("feedback").textContent = question.explanation;
    button.textContent = state.questionIndex === questions.length - 1 ? "Finish session" : "Next question";
    localStorage.setItem("bobPracticeState", JSON.stringify({ answered: state.answered, correct: state.correct }));
    updateSessionStats();
  } else if (state.questionIndex === questions.length - 1) {
    showToast(`Session complete — ${state.correct} of ${state.answered} correct`);
    state.questionIndex = 0;
    renderQuestion();
  } else {
    state.questionIndex++;
    renderQuestion();
  }
}

function switchView(viewName) {
  document.querySelectorAll(".view").forEach(view => view.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach(item => item.classList.toggle("active", item.dataset.view === viewName));
  document.getElementById(`${viewName}View`).classList.add("active");
  const titles = {
    dashboard: "Good morning, Jordan",
    practice: "Practice session",
    library: "Explore your library",
    progress: "Your progress"
  };
  document.getElementById("pageTitle").textContent = titles[viewName];
  document.querySelector(".sidebar").classList.remove("open");
}

let timerInterval;
function updateTimer() {
  const minutes = Math.floor(state.timerSeconds / 60).toString().padStart(2, "0");
  const seconds = (state.timerSeconds % 60).toString().padStart(2, "0");
  document.getElementById("timer").textContent = `${minutes}:${seconds}`;
}
function toggleTimer() {
  state.timerRunning = !state.timerRunning;
  document.getElementById("timerToggle").textContent = state.timerRunning ? "Pause" : "Start";
  if (state.timerRunning) {
    timerInterval = setInterval(() => {
      state.timerSeconds = Math.max(0, state.timerSeconds - 1);
      state.seconds++;
      updateTimer();
      document.getElementById("practiceTime").textContent = formatTime(state.seconds);
      if (state.timerSeconds === 0) {
        clearInterval(timerInterval);
        state.timerRunning = false;
        document.getElementById("timerToggle").textContent = "Start";
        showToast("Focus session complete");
      }
    }, 1000);
  } else {
    clearInterval(timerInterval);
  }
}
function formatTime(seconds) {
  const minutes = Math.floor(seconds / 60).toString().padStart(2, "0");
  const remainder = (seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${remainder}`;
}

function renderProgress() {
  const chartValues = [55, 72, 48, 84, 66, 92, 78];
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  document.getElementById("activityChart").innerHTML = chartValues.map((value, index) => `
    <div class="chart-column"><div class="chart-bar" style="height:${value}%"></div><span>${days[index]}</span></div>
  `).join("");
  const subjects = [
    ["Cardiology", 91], ["Neuroanatomy", 84], ["Pharmacology", 78], ["Clinical reasoning", 73]
  ];
  document.getElementById("subjectPerformance").innerHTML = subjects.map(([name, value]) => `
    <div class="subject-row">
      <div><span>${name}</span><strong>${value}%</strong></div>
      <div class="bar-track"><span style="width:${value}%"></span></div>
    </div>
  `).join("");
}

function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), 2600);
}

document.querySelectorAll("[data-view]").forEach(button => {
  button.addEventListener("click", () => switchView(button.dataset.view));
});
document.getElementById("answerGrid").addEventListener("click", event => {
  const option = event.target.closest(".answer-option");
  if (option) selectAnswer(Number(option.dataset.answer));
});
document.getElementById("nextQuestion").addEventListener("click", handleQuestionAction);
document.getElementById("timerToggle").addEventListener("click", toggleTimer);
document.getElementById("timerReset").addEventListener("click", () => {
  clearInterval(timerInterval);
  state.timerRunning = false;
  state.timerSeconds = 25 * 60;
  document.getElementById("timerToggle").textContent = "Start";
  updateTimer();
});
document.getElementById("menuButton").addEventListener("click", () => {
  document.querySelector(".sidebar").classList.toggle("open");
});
document.getElementById("librarySearch").addEventListener("input", event => renderLibrary(event.target.value));
document.getElementById("notificationsButton").addEventListener("click", () => showToast("You are on a 7-day learning streak"));
document.getElementById("courseGrid").addEventListener("click", event => {
  const card = event.target.closest(".course-card");
  if (card) {
    switchView("practice");
    showToast(`${card.dataset.course} practice selected`);
  }
});

const now = new Date();
document.getElementById("todayDate").textContent = now.toLocaleDateString("en-US", {
  weekday: "long", month: "long", day: "numeric"
});

renderCourses();
renderLibrary();
renderQuestion();
renderProgress();
updateTimer();
