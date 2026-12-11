// Drop-in client for the Bondhu frontend. Set API_BASE to the deployed backend URL.
const API_BASE = window.BONDHU_API || "http://127.0.0.1:8000";

async function api(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = localStorage.getItem("bondhu_token");
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers["Content-Type"] = "application/json";
  const res = await fetch(API_BASE + path, { method, headers, body: form || (body && JSON.stringify(body)) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Error ${res.status}`);
  return data;
}

export const bondhu = {
  async register(phone, pin, name, klass = 10) {
    const r = await api("/auth/register", { method: "POST", body: { phone, pin, name, klass } });
    localStorage.setItem("bondhu_token", r.token); return r.user;
  },
  async login(phone, pin) {
    const r = await api("/auth/login", { method: "POST", body: { phone, pin } });
    localStorage.setItem("bondhu_token", r.token); return r.user;
  },
  me: () => api("/me"),
  startCheck: () => api("/check/start", { method: "POST" }),
  answerCheck: (sessionId, questionId, answer, dontKnow = false, seconds = 0) =>
    api(`/check/${sessionId}/answer`, { method: "POST", body: { question_id: questionId, answer, dont_know: dontKnow, seconds } }),
  mastery: () => api("/mastery"),
  todayPlan: () => api("/plan/today"),
  planQuestions: (i) => api(`/plan/today/${i}/questions`),
  completePlanItem: (i) => api(`/plan/today/${i}/complete`, { method: "POST" }),
  practiceAnswer: (questionId, answer, attemptNo = 1, extra = {}) =>
    api("/practice/answer", { method: "POST", body: { question_id: questionId, answer, attempt_no: attemptNo, ...extra } }),
  variation: (questionId) => api(`/practice/variation/${questionId}`),
  ask: (text) => api("/ask", { method: "POST", body: { text } }),
  askPhoto(file) { const f = new FormData(); f.append("image", file); return api("/ask/photo", { method: "POST", form: f }); },
  report: (doubtId) => api(`/ask/${doubtId}/report`, { method: "POST" }),
  weekly: () => api("/report/weekly"),
  mathTypes: () => api("/math/types"),
};

// Guided steps: show the hint, then reveal one step per tap.
export function revealSteps(answer, container) {
  let shown = 0;
  container.innerHTML = `<p class="hint">💡 ${answer.hint}</p><ol class="steps"></ol><button class="next-step">পরের ধাপ</button>`;
  const list = container.querySelector(".steps"), btn = container.querySelector(".next-step");
  btn.onclick = () => {
    if (shown < answer.steps.length) list.insertAdjacentHTML("beforeend", `<li>${answer.steps[shown++]}</li>`);
    if (shown >= answer.steps.length) { btn.remove(); container.insertAdjacentHTML("beforeend", `<p class="answer">✅ ${answer.answer}</p>`); }
  };
}
