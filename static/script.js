const typeEl = document.getElementById("interviewType");
const domainEl = document.getElementById("domain");
const startBtn = document.getElementById("startBtn");
const submitBtn = document.getElementById("submitBtn");
const nextBtn = document.getElementById("nextBtn");

let questions = [];
let current = 0;
let scores = [];
let evaluations = [];

const technicalDomains = ["Java", "Python", "SQL", "DSA"];

function updateDomains() {
  const type = typeEl.value;
  domainEl.innerHTML = "";
  if (type === "Technical") {
    technicalDomains.forEach(d => {
      const option = document.createElement("option");
      option.value = d;
      option.textContent = d;
      domainEl.appendChild(option);
    });
  } else {
    const option = document.createElement("option");
    option.value = type === "CS" ? "General Computer Science" : "General HR";
    option.textContent = option.value;
    domainEl.appendChild(option);
  }
}

typeEl.addEventListener("change", updateDomains);
updateDomains();

function listHTML(items, emptyText = "None identified.") {
  if (!items || !items.length) return `<li>${emptyText}</li>`;
  return items.map(x => `<li>${escapeHtml(x)}</li>`).join("");
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function startInterview() {
  startBtn.disabled = true;
  document.getElementById("setupStatus").textContent = "Retrieving 5 relevant interview questions...";
  try {
    const response = await fetch("/start-interview", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ interview_type: typeEl.value, domain: domainEl.value })
    });
    const data = await response.json();
    if (!data.success) throw new Error(data.error || "Unable to start interview.");

    questions = data.questions;
    current = 0;
    scores = [];
    evaluations = [];

    document.getElementById("setup").classList.add("hidden");
    document.getElementById("interview").classList.remove("hidden");
    showQuestion();
  } catch (err) {
    document.getElementById("setupStatus").textContent = err.message;
    startBtn.disabled = false;
  }
}

function showQuestion() {
  const q = questions[current];
  document.getElementById("progress").textContent = `Question ${current + 1} of ${questions.length}`;
  document.getElementById("question").textContent = q.question;
  document.getElementById("answer").value = "";
  document.getElementById("answerStatus").textContent = "";
  document.getElementById("result").classList.add("hidden");
  submitBtn.disabled = false;
}

async function submitAnswer() {
  const q = questions[current];
  const answer = document.getElementById("answer").value.trim();
  if (!answer) {
    document.getElementById("answerStatus").textContent = "Please enter your answer.";
    return;
  }

  submitBtn.disabled = true;
  document.getElementById("answerStatus").textContent = "AI evaluating your answer in detail...";

  try {
    const response = await fetch("/evaluate-answer", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        question: q.question,
        concept: q.concept,
        keywords: q.keywords,
        answer
      })
    });
    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
      const raw = await response.text();
      throw new Error(`Server returned ${response.status} instead of JSON. ${raw.slice(0, 120)}`);
    }
    const data = await response.json();
    if (!data.success) throw new Error(data.error || "Evaluation failed.");

    const r = data.result;
    scores.push(Number(r.score));
    evaluations.push(r);
    const evaluationIndex = evaluations.length - 1;
    const thisQuestion = current;

    document.getElementById("score").textContent = r.score;
    document.getElementById("rating").textContent = r.rating || "Developing";
    document.getElementById("feedback").textContent = r.feedback;
    document.getElementById("strength").innerHTML = listHTML(r.strengths, "No specific strength identified.");
    document.getElementById("covered").innerHTML = listHTML(r.covered_concepts, "No concept was clearly demonstrated.");
    document.getElementById("missing").innerHTML = listHTML(r.missing_concepts, "No important missing concept identified.");
    document.getElementById("suggestion").innerHTML = listHTML(r.suggestions, "Keep practicing with clear explanations and examples.");
    document.getElementById("tip").textContent = r.interview_tip || "Use a clear structure: definition → key points → example.";
    document.getElementById("answerStatus").textContent = "Instant feedback ready. AI detailed analysis is running...";
    document.getElementById("result").classList.remove("hidden");

    // Upgrade the instant result when Gemma 4 finishes in the background.
    if (data.job_id) {
      const poll = async () => {
        try {
          const statusResponse = await fetch(`/evaluation-status/${data.job_id}`, { cache: "no-store" });
          const status = await statusResponse.json();
          if (status.status === "done" && thisQuestion === current) {
            const ai = status.result;
            const oldScore = Number(scores[evaluationIndex]);
            scores[evaluationIndex] = Number(ai.score);
            evaluations[evaluationIndex] = ai;
            document.getElementById("score").textContent = ai.score;
            document.getElementById("rating").textContent = ai.rating || "Developing";
            document.getElementById("feedback").textContent = ai.feedback || "";
            document.getElementById("strength").innerHTML = listHTML(ai.strengths, "No specific strength identified.");
            document.getElementById("covered").innerHTML = listHTML(ai.covered_concepts, "No concept was clearly demonstrated.");
            document.getElementById("missing").innerHTML = listHTML(ai.missing_concepts, "No important missing concept identified.");
            document.getElementById("suggestion").innerHTML = listHTML(ai.suggestions, "Keep practicing with clear explanations and examples.");
            document.getElementById("tip").textContent = ai.interview_tip || "Use a clear structure: definition → key points → example.";
            document.getElementById("answerStatus").textContent = "Detailed AI analysis ready.";
            return;
          }
          if (status.status === "processing" && thisQuestion === current) {
            setTimeout(poll, 800);
          }
        } catch (_) {
          // Keep the instant evaluation visible if polling fails.
        }
      };
      setTimeout(poll, 500);
    }
  } catch (err) {
    document.getElementById("answerStatus").textContent = err.message;
    submitBtn.disabled = false;
  }
}

function nextQuestion() {
  current++;
  if (current >= questions.length) {
    const avg = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(2) : "0.00";
    document.getElementById("interview").classList.add("hidden");
    document.getElementById("final").classList.remove("hidden");
    document.getElementById("average").textContent = avg;
    document.getElementById("finalMessage").textContent =
      avg >= 8 ? "Excellent performance. Your answers were generally interview-ready." :
      avg >= 6 ? "Good performance. Focus on the missing concepts and make your explanations more specific." :
      avg >= 4 ? "Developing performance. Review the highlighted gaps and practice explaining concepts with examples." :
      "Keep practicing. Use the feedback and missing-concept list to improve each answer.";

    const strengths = [];
    const missing = [];
    const suggestions = [];
    evaluations.forEach(e => {
      (e.strengths || []).forEach(x => strengths.push(x));
      (e.missing_concepts || []).forEach(x => missing.push(x));
      (e.suggestions || []).forEach(x => suggestions.push(x));
    });

    const unique = arr => [...new Set(arr.map(x => String(x).trim()).filter(Boolean))];
    document.getElementById("finalStrengths").innerHTML = listHTML(unique(strengths).slice(0, 8), "No repeated strength pattern identified.");
    document.getElementById("finalMissing").innerHTML = listHTML(unique(missing).slice(0, 8), "No major repeated gaps identified.");
    document.getElementById("finalSuggestions").innerHTML = listHTML(unique(suggestions).slice(0, 8), "Continue practicing with the same structured approach.");
  } else {
    showQuestion();
  }
}

startBtn.addEventListener("click", startInterview);
submitBtn.addEventListener("click", submitAnswer);
nextBtn.addEventListener("click", nextQuestion);
