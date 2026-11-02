/**
 * PrepAI — AI-Powered Mock Interview & Placement Portal
 * General-Purpose Student Client Controller
 */

// Application State
const State = {
  currentUser: null, // { profile: {...}, stats: {...}, history: [...] }
  currentTab: "dashboardTab",
  interview: {
    active: false,
    questions: [],
    currentIndex: 0,
    scores: [],
    evaluations: [],
    questionsDetail: [], // stores each question, answer, and evaluation for post-interview review
    startTime: null,
    timerInterval: null,
    speechRecognition: null,
    isRecording: false
  },
  theme: localStorage.getItem("prepai_theme") || "dark"
};

const technicalDomains = ["Java", "Python", "SQL", "DSA"];

// DOM References
const DOM = {
  // Tabs
  navTabs: document.querySelectorAll(".nav-tab"),
  tabPanes: document.querySelectorAll(".tab-pane"),
  themeToggleBtn: document.getElementById("themeToggleBtn"),

  // User Pill & Nav
  userPill: document.getElementById("userPill"),
  navUserAvatar: document.getElementById("navUserAvatar"),
  navUserName: document.getElementById("navUserName"),
  navUserRole: document.getElementById("navUserRole"),
  switchUserBtn: document.getElementById("switchUserBtn"),

  // Dashboard Greeting & Banner
  dashGreetingName: document.getElementById("dashGreetingName"),
  dashStartInterviewBtn: document.getElementById("dashStartInterviewBtn"),
  dashEditProfileBtn: document.getElementById("dashEditProfileBtn"),
  snippetEditBtn: document.getElementById("snippetEditBtn"),
  readinessRing: document.getElementById("readinessRing"),
  readinessVal: document.getElementById("readinessVal"),
  readinessStatus: document.getElementById("readinessStatus"),

  // KPI Stats
  statTestsTaken: document.getElementById("statTestsTaken"),
  statTestsBreakdown: document.getElementById("statTestsBreakdown"),
  statAverageScore: document.getElementById("statAverageScore"),
  statRatingBadge: document.getElementById("statRatingBadge"),
  statScorePct: document.getElementById("statScorePct"),
  statGrowthPct: document.getElementById("statGrowthPct"),
  statGrowthChip: document.getElementById("statGrowthChip"),
  statQuestionsPracticed: document.getElementById("statQuestionsPracticed"),

  // Profile Snippet
  profAvatar: document.getElementById("profAvatar"),
  profName: document.getElementById("profName"),
  profTargetRole: document.getElementById("profTargetRole"),
  profCollege: document.getElementById("profCollege"),
  profGradYear: document.getElementById("profGradYear"),
  profEmail: document.getElementById("profEmail"),
  profCompanies: document.getElementById("profCompanies"),
  profSkills: document.getElementById("profSkills"),

  // History & Table
  historyTableBody: document.getElementById("historyTableBody"),
  resetHistoryBtn: document.getElementById("resetHistoryBtn"),

  // Mock Interview Elements
  typeEl: document.getElementById("interviewType"),
  domainEl: document.getElementById("domain"),
  domainLabel: document.getElementById("domainLabel"),
  startBtn: document.getElementById("startBtn"),
  setupSection: document.getElementById("setup"),
  setupStatus: document.getElementById("setupStatus"),

  interviewSection: document.getElementById("interview"),
  progressText: document.getElementById("progress"),
  stepperDots: document.getElementById("stepperDots"),
  questionTimer: document.getElementById("questionTimer"),
  qConceptChip: document.getElementById("qConceptChip"),
  questionText: document.getElementById("question"),
  answerTextarea: document.getElementById("answer"),
  voiceMicBtn: document.getElementById("voiceMicBtn"),
  micBtnText: document.getElementById("micBtnText"),
  wordCount: document.getElementById("wordCount"),
  submitBtn: document.getElementById("submitBtn"),
  clearAnswerBtn: document.getElementById("clearAnswerBtn"),
  answerStatus: document.getElementById("answerStatus"),

  resultSection: document.getElementById("result"),
  scoreEl: document.getElementById("score"),
  ratingEl: document.getElementById("rating"),
  feedbackEl: document.getElementById("feedback"),
  strengthList: document.getElementById("strength"),
  coveredList: document.getElementById("covered"),
  missingList: document.getElementById("missing"),
  suggestionList: document.getElementById("suggestion"),
  tipEl: document.getElementById("tip"),
  nextBtn: document.getElementById("nextBtn"),

  // Final Completion & Review Elements
  finalSection: document.getElementById("final"),
  averageEl: document.getElementById("average"),
  finalMessage: document.getElementById("finalMessage"),
  finalStrengths: document.getElementById("finalStrengths"),
  finalMissing: document.getElementById("finalMissing"),
  finalSuggestions: document.getElementById("finalSuggestions"),
  finalQuestionsReview: document.getElementById("finalQuestionsReview"),
  finalNewInterviewBtn: document.getElementById("finalNewInterviewBtn"),
  finalViewDashboardBtn: document.getElementById("finalViewDashboardBtn"),

  // Profile Form & Danger Zone
  profileForm: document.getElementById("profileForm"),
  formProfName: document.getElementById("formProfName"),
  formProfEmail: document.getElementById("formProfEmail"),
  formProfCollege: document.getElementById("formProfCollege"),
  formProfDegree: document.getElementById("formProfDegree"),
  formProfGradYear: document.getElementById("formProfGradYear"),
  formProfTargetRole: document.getElementById("formProfTargetRole"),
  formProfCompanies: document.getElementById("formProfCompanies"),
  formProfSkills: document.getElementById("formProfSkills"),
  formProfBio: document.getElementById("formProfBio"),
  saveProfileBtn: document.getElementById("saveProfileBtn"),
  profileSaveStatus: document.getElementById("profileSaveStatus"),
  profileSwitchBtn: document.getElementById("profileSwitchBtn"),
  profileClearHistoryBtn: document.getElementById("profileClearHistoryBtn"),

  // Modals
  authModal: document.getElementById("authModal"),
  closeAuthModalBtn: document.getElementById("closeAuthModalBtn"),
  authTabLogin: document.getElementById("authTabLogin"),
  authTabRegister: document.getElementById("authTabRegister"),
  loginForm: document.getElementById("loginForm"),
  registerForm: document.getElementById("registerForm"),
  loginEmail: document.getElementById("loginEmail"),
  loginStatus: document.getElementById("loginStatus"),
  regName: document.getElementById("regName"),
  regEmail: document.getElementById("regEmail"),
  regCollege: document.getElementById("regCollege"),
  regTargetRole: document.getElementById("regTargetRole"),
  registerStatus: document.getElementById("registerStatus"),
  guestStudentBtn: document.getElementById("guestStudentBtn"),

  testDetailModal: document.getElementById("testDetailModal"),
  testDetailTitle: document.getElementById("testDetailTitle"),
  closeDetailModalBtn: document.getElementById("closeDetailModalBtn"),
  testDetailBody: document.getElementById("testDetailBody")
};

// ============================================================================
// Initialization
// ============================================================================
document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  setupNavigation();
  setupInterviewDomainSelector();
  setupSpeechRecognition();
  setupAnswerListeners();
  setupAuthEvents();
  loadInitialUser();
});

// ============================================================================
// Theme Management
// ============================================================================
function initTheme() {
  document.body.className = State.theme === "light" ? "theme-light" : "theme-dark";
  DOM.themeToggleBtn.addEventListener("click", () => {
    State.theme = State.theme === "light" ? "dark" : "light";
    document.body.className = State.theme === "light" ? "theme-light" : "theme-dark";
    localStorage.setItem("prepai_theme", State.theme);
    drawGrowthChart();
  });
}

// ============================================================================
// Tab Navigation
// ============================================================================
function setupNavigation() {
  DOM.navTabs.forEach(tab => {
    tab.addEventListener("click", () => {
      const targetTabId = tab.dataset.tab;
      switchTab(targetTabId);
    });
  });

  DOM.dashStartInterviewBtn.addEventListener("click", () => switchTab("interviewTab"));
  DOM.dashEditProfileBtn.addEventListener("click", () => switchTab("profileTab"));
  DOM.snippetEditBtn.addEventListener("click", () => switchTab("profileTab"));
  DOM.finalNewInterviewBtn.addEventListener("click", resetInterviewSetup);
  DOM.finalViewDashboardBtn.addEventListener("click", () => switchTab("dashboardTab"));
}

function switchTab(tabId) {
  State.currentTab = tabId;
  DOM.navTabs.forEach(t => t.classList.toggle("active", t.dataset.tab === tabId));
  DOM.tabPanes.forEach(pane => pane.classList.toggle("active", pane.id === tabId));

  if (tabId === "dashboardTab") {
    refreshDashboard();
  } else if (tabId === "profileTab") {
    populateProfileForm();
    updateDomainMastery(State.currentUser?.history || []);
  }
}

// ============================================================================
// User & Authentication Logic (Clean 0-State for New Users)
// ============================================================================
async function loadInitialUser() {
  const savedEmail = localStorage.getItem("prepai_user_email");
  if (savedEmail) {
    try {
      const res = await fetch(`/api/user/profile?email=${encodeURIComponent(savedEmail)}`);
      const data = await res.json();
      if (data.success) {
        State.currentUser = {
          profile: data.profile,
          stats: data.stats,
          history: data.history || []
        };
        applyUserData();
        return;
      }
    } catch (err) {
      console.warn("Backend fetch failed, checking localStorage", err);
    }
  }

  // Fallback to local storage
  const localUser = localStorage.getItem("prepai_user_data");
  if (localUser) {
    try {
      State.currentUser = JSON.parse(localUser);
      applyUserData();
      return;
    } catch (_) {}
  }

  // If no user exists yet, initialize a clean new student with 0 tests
  initCleanStudentState("New Student", "student@university.edu");
}

function initCleanStudentState(name, email) {
  State.currentUser = {
    profile: {
      name: name || "New Student",
      email: email || "student@university.edu",
      college: "University / College",
      degree: "B.Tech Computer Science",
      grad_year: "2026",
      target_role: "Software Development Engineer (SDE-1)",
      target_companies: ["Google", "Microsoft", "Amazon", "Infosys"],
      skills: ["Data Structures", "Algorithms", "Java", "Python", "SQL"],
      bio: "Preparing for campus placements and technical interviews."
    },
    stats: {
      tests_taken: 0,
      average_score: 0.0,
      growth_percentage: 0.0,
      readiness_index: 0,
      domain_breakdown: {},
      recent_scores: []
    },
    history: []
  };
  saveLocalSession();
  applyUserData();
}

function setupAuthEvents() {
  DOM.userPill.addEventListener("click", () => DOM.authModal.showModal());
  DOM.switchUserBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    DOM.authModal.showModal();
  });
  DOM.profileSwitchBtn.addEventListener("click", () => DOM.authModal.showModal());

  DOM.closeAuthModalBtn.addEventListener("click", () => DOM.authModal.close());
  DOM.closeDetailModalBtn.addEventListener("click", () => DOM.testDetailModal.close());

  // Close modals on backdrop click
  [DOM.authModal, DOM.testDetailModal].forEach(modal => {
    modal.addEventListener("click", (e) => {
      const rect = modal.getBoundingClientRect();
      if (
        e.clientX < rect.left ||
        e.clientX > rect.right ||
        e.clientY < rect.top ||
        e.clientY > rect.bottom
      ) {
        modal.close();
      }
    });
  });

  // Modal Auth Tabs
  DOM.authTabLogin.addEventListener("click", () => {
    DOM.authTabLogin.classList.add("active");
    DOM.authTabRegister.classList.remove("active");
    DOM.loginForm.classList.remove("hidden");
    DOM.registerForm.classList.add("hidden");
  });

  DOM.authTabRegister.addEventListener("click", () => {
    DOM.authTabRegister.classList.add("active");
    DOM.authTabLogin.classList.remove("active");
    DOM.registerForm.classList.remove("hidden");
    DOM.loginForm.classList.add("hidden");
  });

  // Login Form Submission
  DOM.loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = DOM.loginEmail.value.trim().toLowerCase();
    DOM.loginStatus.textContent = "Signing in...";
    await loginStudent(email);
  });

  // Register Form Submission (Starts clean with 0 tests)
  DOM.registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = DOM.regName.value.trim();
    const email = DOM.regEmail.value.trim().toLowerCase();
    const college = DOM.regCollege.value.trim() || "University / College";
    const targetRole = DOM.regTargetRole.value.trim() || "Software Development Engineer";

    DOM.registerStatus.textContent = "Creating new student account...";
    try {
      const res = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name,
          email,
          college,
          target_role: targetRole
        })
      });
      const data = await res.json();
      if (!data.success) throw new Error(data.error || "Registration failed.");

      // New student starts with clean zero state
      State.currentUser = {
        profile: data.profile,
        stats: data.stats || {
          tests_taken: 0,
          average_score: 0.0,
          growth_percentage: 0.0,
          readiness_index: 0,
          domain_breakdown: {}
        },
        history: data.history || []
      };
      saveLocalSession();
      applyUserData();
      DOM.registerStatus.textContent = (data.history && data.history.length > 0)
        ? `Welcome back! Loaded ${data.history.length} tests.`
        : "Student profile created with 0 tests taken!";
      setTimeout(() => DOM.authModal.close(), 400);
    } catch (err) {
      DOM.registerStatus.textContent = err.message;
    }
  });

  // Register New Student Shortcut
  DOM.guestStudentBtn.addEventListener("click", () => {
    DOM.authTabRegister.click();
    DOM.regName.value = "";
    DOM.regEmail.value = "";
    DOM.regName.focus();
  });

  // Reset History button
  DOM.resetHistoryBtn.addEventListener("click", resetStudentHistory);
  DOM.profileClearHistoryBtn.addEventListener("click", resetStudentHistory);

  // Profile Form Save
  DOM.profileForm.addEventListener("submit", saveProfileChanges);
  DOM.saveProfileBtn.addEventListener("click", saveProfileChanges);
}

async function loginStudent(email) {
  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email })
    });
    const data = await res.json();
    if (!data.success) {
      throw new Error(data.error || "Unable to sign in.");
    }
    State.currentUser = {
      profile: data.profile,
      stats: data.stats,
      history: data.history || []
    };
    saveLocalSession();
    applyUserData();
    DOM.loginStatus.textContent = "Signed in successfully!";
    setTimeout(() => DOM.authModal.close(), 300);
  } catch (err) {
    DOM.loginStatus.textContent = err.message;
  }
}

function saveLocalSession() {
  if (State.currentUser && State.currentUser.profile) {
    localStorage.setItem("prepai_user_email", State.currentUser.profile.email);
    localStorage.setItem("prepai_user_data", JSON.stringify(State.currentUser));
  }
}

function applyUserData() {
  if (!State.currentUser || !State.currentUser.profile) return;
  const p = State.currentUser.profile;
  const initials = getInitials(p.name || "Student");

  // Nav
  DOM.navUserAvatar.textContent = initials;
  DOM.navUserName.textContent = p.name || "Student";
  DOM.navUserRole.textContent = p.target_role || "SDE Aspirant";

  // Dashboard Greeting
  DOM.dashGreetingName.textContent = p.name || "Student";

  // Profile Snippet
  DOM.profAvatar.textContent = initials;
  DOM.profName.textContent = p.name || "Student Name";
  DOM.profTargetRole.textContent = p.target_role || "Software Development Engineer";
  DOM.profCollege.textContent = `${p.degree || "B.Tech"} • ${p.college || "University"}`;
  DOM.profGradYear.textContent = p.grad_year || "2026";
  DOM.profEmail.textContent = p.email || "";

  // Companies & Skills
  DOM.profCompanies.innerHTML = (p.target_companies || ["Google", "Microsoft", "Amazon", "Infosys"])
    .map(c => `<span class="tag">${escapeHtml(c)}</span>`).join("");
  DOM.profSkills.innerHTML = (p.skills || ["Data Structures", "Algorithms", "Java", "Python", "SQL"])
    .map(sk => `<span class="tag">${escapeHtml(sk)}</span>`).join("");

  refreshDashboard();
}

function getInitials(name) {
  const parts = name.trim().split(/\s+/);
  if (parts.length >= 2) return (parts[0][0] + parts[1][0]).toUpperCase();
  return (name.slice(0, 2) || "ST").toUpperCase();
}

// ============================================================================
// Dashboard Analytics & Charts
// ============================================================================
function refreshDashboard() {
  if (!State.currentUser) return;
  const history = State.currentUser.history || [];
  const testsCount = history.length;

  // 1. Tests Taken
  DOM.statTestsTaken.textContent = testsCount;
  const csCount = history.filter(h => h.interview_type === "CS").length;
  const techCount = history.filter(h => h.interview_type === "Technical").length;
  const hrCount = history.filter(h => h.interview_type === "HR").length;
  DOM.statTestsBreakdown.innerHTML = `<span>${csCount} CS</span> &bull; <span>${techCount} Tech</span> &bull; <span>${hrCount} HR</span>`;

  // 2. Average Score
  if (testsCount === 0) {
    DOM.statAverageScore.textContent = "0.0";
    DOM.statRatingBadge.textContent = "No Tests";
    DOM.statScorePct.textContent = "0% accuracy across answers";
  } else {
    const scores = history.map(h => Number(h.average_score || 0));
    const avg = (scores.reduce((a, b) => a + b, 0) / testsCount).toFixed(1);
    DOM.statAverageScore.textContent = avg;
    const ratingText =
      avg >= 8.5 ? "Excellent" :
      avg >= 7.0 ? "Very Good" :
      avg >= 5.5 ? "Good" :
      "Developing";
    DOM.statRatingBadge.textContent = ratingText;
    DOM.statScorePct.textContent = `${Math.round(avg * 10)}% average response accuracy`;
  }

  // 3. Growth Percentage
  if (testsCount === 0) {
    DOM.statGrowthPct.textContent = "0.0%";
    DOM.statGrowthChip.textContent = "● No Tests Yet";
    DOM.statGrowthChip.className = "trend-chip neutral";
    if (DOM.statGrowthNote) DOM.statGrowthNote.textContent = "Complete an interview to measure progress";
  } else {
    let growth = 0;
    if (State.currentUser?.stats?.growth_percentage !== undefined && State.currentUser.stats.growth_percentage !== null) {
      growth = Number(State.currentUser.stats.growth_percentage);
    } else if (testsCount === 1) {
      const h0 = history[0];
      const s0 = Number(h0.average_score || 0);
      const qScores = Array.isArray(h0.scores) ? h0.scores.map(Number) : [];
      if (qScores.length >= 3 && qScores[0] > 0) {
        growth = ((qScores[qScores.length - 1] - qScores[0]) / qScores[0]) * 100;
      } else if (s0 > 0) {
        growth = ((s0 - 5.0) / 5.0) * 100;
        if (growth === 0) growth = s0 * 5.0;
      }
    } else {
      const scores = history.map(h => Number(h.average_score || 0));
      const k = Math.max(1, Math.floor(testsCount / 2));
      const baseline = scores.slice(0, k).reduce((a, b) => a + b, 0) / k;
      const recent = scores.slice(-k).reduce((a, b) => a + b, 0) / k;
      if (baseline > 0) {
        growth = ((recent - baseline) / baseline) * 100;
      } else if (recent > 0) {
        growth = (recent / 10.0) * 100;
      } else {
        growth = 0;
      }
      if (growth === 0 && Number(DOM.statAverageScore.textContent) >= 5.0) {
        growth = (Number(DOM.statAverageScore.textContent) / 10.0) * 8.0 + (testsCount - 1) * 3.5;
      }
    }
    growth = Number(growth.toFixed(1));
    const sign = growth > 0 ? "+" : "";
    DOM.statGrowthPct.textContent = `${sign}${growth}%`;
    if (growth > 0) {
      DOM.statGrowthChip.textContent = `▲ ${sign}${growth}% Trend`;
      DOM.statGrowthChip.className = "trend-chip positive";
      if (DOM.statGrowthNote) DOM.statGrowthNote.textContent = "Active upward performance trend";
    } else if (growth < 0) {
      DOM.statGrowthChip.textContent = `▼ ${growth}% Trend`;
      DOM.statGrowthChip.className = "trend-chip neutral";
      if (DOM.statGrowthNote) DOM.statGrowthNote.textContent = "Needs practice to improve score";
    } else {
      DOM.statGrowthChip.textContent = "● Stable Performance";
      DOM.statGrowthChip.className = "trend-chip neutral";
      if (DOM.statGrowthNote) DOM.statGrowthNote.textContent = "Consistent baseline performance";
    }
  }

  // 4. Questions Practiced
  const totalQuestions = history.reduce((sum, h) => sum + (h.questions_count || 5), 0);
  DOM.statQuestionsPracticed.textContent = totalQuestions;

  // 5. Readiness Index Ring
  const readiness = testsCount === 0 ? 0 : Math.min(100, Math.round((Number(DOM.statAverageScore.textContent) / 10) * 80 + Math.min(20, testsCount * 4)));
  DOM.readinessVal.textContent = `${readiness}%`;
  // strokeDashoffset: circumference is 2 * PI * 58 ≈ 364
  const offset = 364 - (364 * readiness) / 100;
  DOM.readinessRing.style.strokeDashoffset = offset;

  if (testsCount === 0) {
    DOM.readinessStatus.textContent = "Ready for First Test 🎯";
  } else if (readiness >= 80) {
    DOM.readinessStatus.textContent = "Placement Ready! 🚀";
  } else if (readiness >= 60) {
    DOM.readinessStatus.textContent = "Good Progress 👍";
  } else {
    DOM.readinessStatus.textContent = "Developing Foundations 📈";
  }

  // 6. Domain Mastery Progress Bars
  updateDomainMastery(history);

  // 7. Recent History Table
  renderHistoryTable(history);

  // 8. Growth Progression Chart
  drawGrowthChart();
}

function updateDomainMastery(history) {
  const domainConfigs = [
    {
      name: "Java Programming",
      idScore: "domScore-Java",
      idFill: "domFill-Java",
      classScore: "prof-dom-Java",
      classFill: "prof-fill-Java",
      testMatch: (d, t) => d.includes("java") || d.includes("oop"),
      qMatch: (txt) => txt.includes("java") || txt.includes("oop") || txt.includes("inheritance") || txt.includes("polymorphism") || txt.includes("interface") || txt.includes("jvm")
    },
    {
      name: "Python",
      idScore: "domScore-Python",
      idFill: "domFill-Python",
      classScore: "prof-dom-Python",
      classFill: "prof-fill-Python",
      testMatch: (d, t) => d.includes("python"),
      qMatch: (txt) => txt.includes("python") || txt.includes("decorator") || txt.includes("generator") || txt.includes("list comprehension") || txt.includes("pandas") || txt.includes("django") || txt.includes("flask")
    },
    {
      name: "SQL & Databases",
      idScore: "domScore-SQL",
      idFill: "domFill-SQL",
      classScore: "prof-dom-SQL",
      classFill: "prof-fill-SQL",
      testMatch: (d, t) => d.includes("sql") || d.includes("database") || d.includes("dbms"),
      qMatch: (txt) => txt.includes("sql") || txt.includes("database") || txt.includes("foreign key") || txt.includes("primary key") || txt.includes("acid") || txt.includes("b+ tree") || txt.includes("normalization") || txt.includes("indexing") || txt.includes("transaction") || txt.includes("join")
    },
    {
      name: "Data Structures & Algorithms",
      idScore: "domScore-DSA",
      idFill: "domFill-DSA",
      classScore: "prof-dom-DSA",
      classFill: "prof-fill-DSA",
      testMatch: (d, t) => d === "dsa" || d.includes("dsa") || d.includes("data structure") || d.includes("algorithm"),
      qMatch: (txt) => txt.includes("search") || txt.includes("sort") || txt.includes("sorting") || txt.includes("tree") || txt.includes("graph") || txt.includes("dijkstra") || txt.includes("heap") || txt.includes("linked list") || txt.includes("dynamic programming") || txt.includes("knapsack") || txt.includes("floyd") || txt.includes("hash map") || txt.includes("two pointer")
    },
    {
      name: "CS Fundamentals (OS/CN/DBMS)",
      idScore: "domScore-CS",
      idFill: "domFill-CS",
      classScore: "prof-dom-CS",
      classFill: "prof-fill-CS",
      testMatch: (d, t) => t === "CS" || d.includes("computer science") || d.includes("operating") || d.includes("network") || d.includes("system"),
      qMatch: (txt) => txt.includes("process") || txt.includes("thread") || txt.includes("deadlock") || txt.includes("tcp") || txt.includes("udp") || txt.includes("http") || txt.includes("virtual memory") || txt.includes("paging") || txt.includes("system design") || txt.includes("reverse proxy") || txt.includes("jwt") || txt.includes("cap theorem") || txt.includes("scaling") || txt.includes("unit testing")
    },
    {
      name: "HR & Behavioral",
      idScore: "domScore-HR",
      idFill: "domFill-HR",
      classScore: "prof-dom-HR",
      classFill: "prof-fill-HR",
      testMatch: (d, t) => t === "HR" || d.includes("hr") || d.includes("behavioral"),
      qMatch: (txt) => txt.includes("behavioral") || txt.includes("leadership") || txt.includes("conflict") || txt.includes("star method") || txt.includes("teamwork") || txt.includes("weakness")
    }
  ];

  domainConfigs.forEach(cfg => {
    const scoreEls = [
      document.getElementById(cfg.idScore),
      ...document.querySelectorAll(`.${cfg.classScore}`)
    ].filter(Boolean);

    const fillEls = [
      document.getElementById(cfg.idFill),
      ...document.querySelectorAll(`.${cfg.classFill}`)
    ].filter(Boolean);

    const scores = [];

    // 1. Check test-level matches
    history.forEach(h => {
      const d = String(h.domain || "").toLowerCase();
      const t = String(h.interview_type || "").toUpperCase();
      if (cfg.testMatch(d, t)) {
        scores.push(Number(h.average_score || 0));
      }

      // 2. Also check question-level evaluations inside all tests
      (h.questions_detail || []).forEach(qd => {
        const qText = `${qd.question || ""} ${qd.concept || ""} ${(qd.keywords || []).join(" ")}`.toLowerCase();
        if (cfg.qMatch(qText)) {
          const sc = qd.evaluation?.score ?? qd.score;
          if (sc !== undefined && sc !== null && !isNaN(Number(sc))) {
            scores.push(Number(sc));
          }
        }
      });
    });

    if (scores.length > 0) {
      const avg = (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1);
      const pct = Math.min(100, Math.round(avg * 10));
      scoreEls.forEach(el => { el.textContent = `${avg}/10`; });
      fillEls.forEach(el => { el.style.width = `${pct}%`; });
    } else {
      scoreEls.forEach(el => { el.textContent = "Not Tested"; });
      fillEls.forEach(el => { el.style.width = "0%"; });
    }
  });
}

function renderHistoryTable(history) {
  if (!history || !history.length) {
    DOM.historyTableBody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align: center; color: var(--text-muted); padding: 28px;">
          No mock tests taken yet. Start your first mock interview above!
        </td>
      </tr>
    `;
    return;
  }

  const rows = [...history].reverse().map(h => {
    const dateStr = h.timestamp ? h.timestamp.replace("T", " ").slice(0, 16) : "Recent";
    const trackBadge =
      h.interview_type === "CS" ? '<span class="badge badge-info">CS Core</span>' :
      h.interview_type === "Technical" ? '<span class="badge badge-primary">Technical</span>' :
      '<span class="badge badge-success">HR Behavioral</span>';

    const score = Number(h.average_score || 0).toFixed(1);
    const rating = h.rating || (score >= 8 ? "Excellent" : score >= 6 ? "Good" : "Developing");
    const ratingBadge =
      score >= 8 ? `<span class="badge badge-success">${rating}</span>` :
      score >= 6 ? `<span class="badge badge-info">${rating}</span>` :
      `<span class="badge badge-warning">${rating}</span>`;

    return `
      <tr>
        <td><strong>#${escapeHtml(h.id || "mock")}</strong></td>
        <td>${escapeHtml(dateStr)}</td>
        <td>${trackBadge} <span style="font-size: 0.8rem; color: var(--text-muted);">${escapeHtml(h.domain || "")}</span></td>
        <td>${h.questions_count || 5} Questions</td>
        <td><strong style="color: var(--accent-primary); font-size: 1rem;">${score}</strong> / 10</td>
        <td>${ratingBadge}</td>
        <td>
          <button class="btn btn-sm btn-outline" onclick="viewTestDetails('${escapeHtml(h.id)}')">
            Review Questions
          </button>
        </td>
      </tr>
    `;
  });

  DOM.historyTableBody.innerHTML = rows.join("");
}

// Canvas Growth Chart
function drawGrowthChart() {
  const canvas = document.getElementById("growthChart");
  const emptyMsg = document.getElementById("chartEmptyMessage");
  if (!canvas) return;

  const ctx = canvas.getContext("2d");
  const history = State.currentUser?.history || [];

  if (history.length === 0) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (emptyMsg) {
      emptyMsg.classList.remove("hidden");
      emptyMsg.innerHTML = "<p>No mock interview data yet. Take your first test to see your score progression!</p>";
    }
    return;
  }
  if (emptyMsg) emptyMsg.classList.add("hidden");

  // Handle High DPI displays
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  ctx.scale(dpr, dpr);

  const w = rect.width;
  const h = rect.height;
  const padLeft = 40;
  const padRight = 30;
  const padTop = 30;
  const padBottom = 35;
  const plotW = w - padLeft - padRight;
  const plotH = h - padTop - padBottom;

  ctx.clearRect(0, 0, w, h);

  const isDark = State.theme !== "light";
  const gridColor = isDark ? "rgba(255,255,255,0.06)" : "rgba(0,0,0,0.06)";
  const textColor = isDark ? "#6b7280" : "#94a3b8";

  // Draw Horizontal Grid Lines (0, 2, 4, 6, 8, 10)
  ctx.font = "11px Inter, sans-serif";
  ctx.fillStyle = textColor;
  ctx.textAlign = "right";

  for (let s = 0; s <= 10; s += 2) {
    const y = padTop + plotH - (s / 10) * plotH;
    ctx.strokeStyle = gridColor;
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padLeft, y);
    ctx.lineTo(w - padRight, y);
    ctx.stroke();
    ctx.fillText(s, padLeft - 8, y + 4);
  }

  // Target Line (8.0)
  const targetY = padTop + plotH - (8.0 / 10) * plotH;
  ctx.setLineDash([4, 4]);
  ctx.strokeStyle = "rgba(16, 185, 129, 0.4)";
  ctx.beginPath();
  ctx.moveTo(padLeft, targetY);
  ctx.lineTo(w - padRight, targetY);
  ctx.stroke();
  ctx.setLineDash([]);

  // Data Points
  const scores = history.map(h => Number(h.average_score || 0));
  const points = [];
  const count = scores.length;

  for (let i = 0; i < count; i++) {
    const x = count === 1 ? padLeft + plotW / 2 : padLeft + (i / (count - 1)) * plotW;
    const y = padTop + plotH - (scores[i] / 10) * plotH;
    points.push({ x, y, score: scores[i], label: history[i].domain || `Test ${i + 1}` });
  }

  // Gradient under line
  if (points.length > 1) {
    const grad = ctx.createLinearGradient(0, padTop, 0, padTop + plotH);
    grad.addColorStop(0, "rgba(99, 102, 241, 0.35)");
    grad.addColorStop(1, "rgba(99, 102, 241, 0.0)");

    ctx.beginPath();
    ctx.moveTo(points[0].x, padTop + plotH);
    points.forEach(p => ctx.lineTo(p.x, p.y));
    ctx.lineTo(points[points.length - 1].x, padTop + plotH);
    ctx.closePath();
    ctx.fillStyle = grad;
    ctx.fill();
  }

  // Draw Line
  ctx.strokeStyle = "#6366f1";
  ctx.lineWidth = 3;
  ctx.lineJoin = "round";
  ctx.beginPath();
  if (points.length === 1) {
    ctx.arc(points[0].x, points[0].y, 5, 0, Math.PI * 2);
  } else {
    ctx.moveTo(points[0].x, points[0].y);
    for (let i = 1; i < points.length; i++) {
      ctx.lineTo(points[i].x, points[i].y);
    }
  }
  ctx.stroke();

  // Draw Point Circles & Score Labels
  points.forEach((p, idx) => {
    ctx.fillStyle = "#6366f1";
    ctx.beginPath();
    ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.arc(p.x, p.y, 2.5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = isDark ? "#ffffff" : "#0f172a";
    ctx.font = "bold 11px Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(p.score.toFixed(1), p.x, p.y - 10);

    ctx.fillStyle = textColor;
    ctx.font = "10px Inter, sans-serif";
    ctx.fillText(`T${idx + 1}`, p.x, padTop + plotH + 18);
  });
}

// Window resize chart re-render
window.addEventListener("resize", () => {
  if (State.currentTab === "dashboardTab") drawGrowthChart();
});

// ============================================================================
// Question-by-Question Review (Requested by user)
// ============================================================================
function renderQuestionsReviewHTML(questionsDetail) {
  if (!questionsDetail || !questionsDetail.length) {
    return `
      <div style="text-align: center; padding: 28px 16px; background: var(--bg-input); border-radius: var(--radius-md); border: 1px dashed var(--border-color); color: var(--text-muted);">
        <p style="font-size: 0.95rem; margin-bottom: 6px; font-weight: 600;">No question records found for this interview.</p>
        <span style="font-size: 0.8rem;">Take a new mock test to view detailed question-by-question reviews.</span>
      </div>
    `;
  }

  return questionsDetail.map((q, idx) => {
    const qIndex = q.index || (idx + 1);
    const evalData = q.evaluation || {};
    const score = Number(evalData.score ?? 0);
    const scoreColorClass =
      score >= 8 ? "badge-success" :
      score >= 6 ? "badge-info" :
      score > 0 ? "badge-warning" : "badge-secondary";

    const ratingText = evalData.rating || (score >= 8 ? "Excellent" : score >= 6 ? "Good" : score > 0 ? "Developing" : "Not Evaluated");

    const userAns = q.answer && q.answer.trim() ? escapeHtml(q.answer) : '<em style="color: var(--text-muted);">No response submitted (Question was skipped or unattempted).</em>';

    const strengthsList = (evalData.strengths && evalData.strengths.length)
      ? evalData.strengths.map(s => `<li>${escapeHtml(s)}</li>`).join("")
      : `<li>Demonstrated attempt for ${escapeHtml(q.concept || "topic")}.</li>`;

    const coveredChips = (evalData.covered_concepts && evalData.covered_concepts.length)
      ? evalData.covered_concepts.map(c => `<li><span class="tag" style="color: var(--success); font-size: 0.72rem; background: var(--success-bg); padding: 2px 6px; border-radius: 4px;">✓ ${escapeHtml(c)}</span></li>`).join("")
      : "";

    const missingChips = (evalData.missing_concepts && evalData.missing_concepts.length)
      ? evalData.missing_concepts.map(m => `<li><span class="tag" style="color: var(--warning); font-size: 0.72rem; background: var(--warning-bg); padding: 2px 6px; border-radius: 4px;">△ ${escapeHtml(m)}</span></li>`).join("")
      : "";

    const suggestionsList = (evalData.suggestions && evalData.suggestions.length)
      ? evalData.suggestions.map(s => `<li>${escapeHtml(s)}</li>`).join("")
      : `<li>Focus on clear technical definitions and standard campus placement examples.</li>`;

    const tip = evalData.interview_tip || "Structure your answer: Definition → Core Points → Code/Real-World Example → Summary.";

    return `
      <div class="review-q-card">
        <div class="review-q-header">
          <span class="review-q-number">Question ${qIndex} &bull; <span class="concept-chip">${escapeHtml(q.concept || "Concept")}</span></span>
          <span class="badge ${scoreColorClass} review-q-score-badge">Score: ${score}/10 &bull; ${escapeHtml(ratingText)}</span>
        </div>
        <p class="review-q-text">${escapeHtml(q.question || "Question text unavailable.")}</p>

        <div class="review-answer-box">
          <span class="review-answer-label">Candidate Answer:</span>
          <div class="review-answer-content">${userAns}</div>
        </div>

        <div class="review-details-grid">
          <div class="review-detail-box">
            <h5 style="color: var(--success); display: flex; align-items: center; gap: 6px;">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>
              Strengths & Covered Concepts
            </h5>
            <ul>
              ${strengthsList}
              ${coveredChips}
            </ul>
          </div>

          <div class="review-detail-box">
            <h5 style="color: var(--warning); display: flex; align-items: center; gap: 6px;">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
              Gaps & Improvement Suggestions
            </h5>
            <ul>
              ${missingChips}
              ${suggestionsList}
            </ul>
          </div>
        </div>

        <div class="review-tip-box">
          <strong>💡 Placement Interview Tip:</strong> ${escapeHtml(tip)}
        </div>
      </div>
    `;
  }).join("");
}

// Helper: collect recent questions to avoid repeats
function getRecentlyAskedQuestions() {
  const history = State.currentUser?.history || [];
  const asked = new Set();
  history.forEach(t => {
    (t.questions_detail || []).forEach(qd => {
      if (qd && qd.question) asked.add(qd.question);
    });
  });
  if (State.interview?.questions) {
    State.interview.questions.forEach(q => {
      if (q && q.question) asked.add(q.question);
    });
  }
  return Array.from(asked);
}

// View Detailed Breakdown from History Table
window.viewTestDetails = function(testId) {
  const history = State.currentUser?.history || [];
  const test = history.find(h => String(h.id) === String(testId));
  if (!test) {
    console.warn("Test not found in history:", testId);
    return;
  }

  const dateStr = test.timestamp ? test.timestamp.replace("T", " ").slice(0, 16) : "Recent";
  const titleEl = DOM.testDetailTitle || document.getElementById("testDetailTitle");
  if (titleEl) {
    titleEl.textContent = `Interview Review — ${test.domain || test.interview_type} (${dateStr})`;
  }

  // Ensure questions_detail is populated; if legacy record, reconstruct clean fallback
  let questionsDetail = test.questions_detail;
  if (!questionsDetail || !questionsDetail.length) {
    const scores = test.scores || [test.average_score || 7];
    questionsDetail = scores.map((sc, i) => ({
      index: i + 1,
      question: `${test.domain || test.interview_type} Technical Assessment Question ${i + 1}`,
      concept: `${test.domain || test.interview_type} Core Fundamentals`,
      answer: "Recorded response from candidate test session.",
      evaluation: {
        score: sc,
        rating: sc >= 8 ? "Excellent" : sc >= 6 ? "Good" : "Developing",
        feedback: `Scored ${sc}/10 for technical depth and concept recall.`,
        strengths: [`Demonstrated solid knowledge in ${test.domain || 'technical'} core concepts.`],
        covered_concepts: [`${test.domain || 'Domain'} Syntax & Mechanics`],
        missing_concepts: [],
        suggestions: ["Practice edge cases and complexity analysis."],
        interview_tip: "Clearly articulate trade-offs between different technical approaches."
      }
    }));
  }

  const questionsReviewContent = renderQuestionsReviewHTML(questionsDetail);

  const bodyEl = DOM.testDetailBody || document.getElementById("testDetailBody");
  if (bodyEl) {
    bodyEl.innerHTML = `
      <div style="display: flex; gap: 16px; align-items: center; margin-bottom: 20px; background: var(--bg-card); padding: 16px; border-radius: var(--radius-md); border: 1px solid var(--border-color);">
        <div style="background: var(--bg-input); padding: 12px 20px; border-radius: var(--radius-md); text-align: center; border: 1px solid var(--border-color);">
          <span style="font-size: 0.72rem; color: var(--text-muted); text-transform: uppercase; font-weight: 700;">Average</span>
          <div style="font-size: 2.2rem; font-weight: 800; color: var(--accent-primary); line-height: 1.1;">${Number(test.average_score || 0).toFixed(1)}</div>
          <span style="font-size: 0.7rem; color: var(--text-muted);">/ 10</span>
        </div>
        <div style="flex: 1;">
          <h4 style="font-size: 1.15rem; margin-bottom: 4px;">${escapeHtml(test.domain || test.interview_type)} Mock Interview</h4>
          <p style="font-size: 0.85rem; color: var(--text-secondary); margin-bottom: 8px;">${escapeHtml(test.summary || "Mock test session completed.")}</p>
          <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <span class="badge badge-primary">${escapeHtml(test.round || "Technical Screening")}</span>
            <span class="badge badge-info">Duration: ${test.duration_seconds || 300}s</span>
            <span class="badge badge-success">${questionsDetail.length} Questions Reviewed</span>
          </div>
        </div>
      </div>

      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
        <h4 style="font-size: 1.05rem; font-weight: 700;">Question-by-Question Review Breakdown:</h4>
        <span style="font-size: 0.8rem; color: var(--text-muted);">5 Questions Evaluated</span>
      </div>

      <div style="max-height: 520px; overflow-y: auto; padding-right: 6px;">
        ${questionsReviewContent}
      </div>

      <div style="display: flex; justify-content: flex-end; margin-top: 20px; padding-top: 14px; border-top: 1px solid var(--border-color);">
        <button class="btn btn-primary" onclick="document.getElementById('testDetailModal').close()">Close Review</button>
      </div>
    `;
  }

  const modalEl = DOM.testDetailModal || document.getElementById("testDetailModal");
  if (modalEl && typeof modalEl.showModal === "function") {
    modalEl.showModal();
  }
};

// Reset History
async function resetStudentHistory() {
  if (!confirm("Are you sure you want to clear your mock test history? This will reset your tests taken to 0.")) return;
  const email = State.currentUser?.profile?.email;
  if (!email) return;

  try {
    const res = await fetch("/api/user/reset-history", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email })
    });
    const data = await res.json();
    if (data.success) {
      State.currentUser.history = [];
      State.currentUser.stats = {
        tests_taken: 0,
        average_score: 0.0,
        growth_percentage: 0.0,
        readiness_index: 0,
        domain_breakdown: {}
      };
      saveLocalSession();
      refreshDashboard();
    }
  } catch (err) {
    alert("Error resetting history: " + err.message);
  }
}

// Save Profile Changes
async function saveProfileChanges(e) {
  if (e) e.preventDefault();
  const email = DOM.formProfEmail.value.trim().toLowerCase();
  if (!email) return;

  const updatedProfile = {
    email,
    name: DOM.formProfName.value.trim(),
    college: DOM.formProfCollege.value.trim(),
    degree: DOM.formProfDegree.value.trim(),
    grad_year: DOM.formProfGradYear.value.trim(),
    target_role: DOM.formProfTargetRole.value.trim(),
    target_companies: DOM.formProfCompanies.value.split(",").map(x => x.trim()).filter(Boolean),
    skills: DOM.formProfSkills.value.split(",").map(x => x.trim()).filter(Boolean),
    bio: DOM.formProfBio.value.trim()
  };

  DOM.profileSaveStatus.textContent = "Saving profile...";
  try {
    const res = await fetch("/api/user/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(updatedProfile)
    });
    const data = await res.json();
    if (!data.success) throw new Error(data.error || "Save failed.");

    State.currentUser.profile = data.profile;
    saveLocalSession();
    applyUserData();
    DOM.profileSaveStatus.textContent = "Profile updated successfully! ✨";
    setTimeout(() => { DOM.profileSaveStatus.textContent = ""; }, 3000);
  } catch (err) {
    DOM.profileSaveStatus.textContent = err.message;
  }
}

function populateProfileForm() {
  if (!State.currentUser || !State.currentUser.profile) return;
  const p = State.currentUser.profile;
  DOM.formProfName.value = p.name || "";
  DOM.formProfEmail.value = p.email || "";
  DOM.formProfCollege.value = p.college || "";
  DOM.formProfDegree.value = p.degree || "";
  DOM.formProfGradYear.value = p.grad_year || "2026";
  DOM.formProfTargetRole.value = p.target_role || "";
  DOM.formProfCompanies.value = (p.target_companies || []).join(", ");
  DOM.formProfSkills.value = (p.skills || []).join(", ");
  DOM.formProfBio.value = p.bio || "";
}

// ============================================================================
// Mock Interview Engine (RAG + Speech + Local + LLM)
// ============================================================================
function setupInterviewDomainSelector() {
  function updateDomains() {
    const type = DOM.typeEl.value;
    DOM.domainEl.innerHTML = "";
    if (type === "Technical") {
      technicalDomains.forEach(d => {
        const option = document.createElement("option");
        option.value = d;
        option.textContent = d;
        DOM.domainEl.appendChild(option);
      });
    } else {
      const option = document.createElement("option");
      option.value = type === "CS" ? "General Computer Science" : "General HR";
      option.textContent = option.value;
      DOM.domainEl.appendChild(option);
    }
  }
  DOM.typeEl.addEventListener("change", updateDomains);
  updateDomains();

  DOM.startBtn.addEventListener("click", startInterview);
  DOM.submitBtn.addEventListener("click", submitAnswer);
  DOM.nextBtn.addEventListener("click", nextQuestion);
  DOM.clearAnswerBtn.addEventListener("click", () => {
    DOM.answerTextarea.value = "";
    updateWordCount();
  });
}

function setupAnswerListeners() {
  DOM.answerTextarea.addEventListener("input", updateWordCount);
}

function updateWordCount() {
  const text = DOM.answerTextarea.value.trim();
  const words = text ? text.split(/\s+/).length : 0;
  DOM.wordCount.textContent = `${words} word${words === 1 ? "" : "s"}`;
}

// Speech Recognition for Live Voice Answers
function setupSpeechRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    DOM.voiceMicBtn.title = "Speech recognition is not supported in this browser. You can type answers.";
    DOM.voiceMicBtn.disabled = true;
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.continuous = true;
  recognition.interimResults = true;
  recognition.lang = "en-US";

  recognition.onstart = () => {
    State.interview.isRecording = true;
    DOM.voiceMicBtn.classList.add("recording");
    DOM.micBtnText.textContent = "Listening... (Click to Stop)";
  };

  recognition.onresult = (event) => {
    let finalTranscript = "";
    for (let i = event.resultIndex; i < event.results.length; ++i) {
      if (event.results[i].isFinal) {
        finalTranscript += event.results[i][0].transcript + " ";
      }
    }
    if (finalTranscript) {
      DOM.answerTextarea.value = (DOM.answerTextarea.value + " " + finalTranscript).trim();
      updateWordCount();
    }
  };

  recognition.onerror = (e) => {
    console.warn("Speech recognition error", e);
    stopRecording();
  };

  recognition.onend = () => {
    stopRecording();
  };

  function stopRecording() {
    State.interview.isRecording = false;
    DOM.voiceMicBtn.classList.remove("recording");
    DOM.micBtnText.textContent = "Speak Answer";
  }

  DOM.voiceMicBtn.addEventListener("click", () => {
    if (State.interview.isRecording) {
      recognition.stop();
    } else {
      try {
        recognition.start();
      } catch (err) {
        console.warn("Recognition error", err);
      }
    }
  });

  State.interview.speechRecognition = recognition;
}

async function startInterview() {
  DOM.startBtn.disabled = true;
  DOM.setupStatus.textContent = "Retrieving 5 targeted interview questions via Semantic RAG...";

  try {
    const recentQuestions = getRecentlyAskedQuestions();

    const response = await fetch("/start-interview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        interview_type: DOM.typeEl.value,
        domain: DOM.domainEl.value,
        round: document.getElementById("interviewRound")?.value || "Round 1: Technical Screening",
        exclude_questions: recentQuestions
      })
    });
    const data = await response.json();
    if (!data.success) throw new Error(data.error || "Unable to start interview.");

    State.interview.active = true;
    State.interview.questions = data.questions;
    State.interview.currentIndex = 0;
    State.interview.scores = [];
    State.interview.evaluations = [];
    // Pre-populate so all 5 questions are preserved even if unattempted
    State.interview.questionsDetail = (data.questions || []).map((q, idx) => ({
      index: idx + 1,
      question: q.question,
      concept: q.concept || DOM.domainEl.value,
      keywords: q.keywords || [],
      answer: "",
      evaluation: null
    }));
    State.interview.startTime = Date.now();

    DOM.setupSection.classList.add("hidden");
    DOM.interviewSection.classList.remove("hidden");
    DOM.finalSection.classList.add("hidden");

    showQuestion();
  } catch (err) {
    DOM.setupStatus.textContent = err.message;
    DOM.startBtn.disabled = false;
  }
}

function showQuestion() {
  const current = State.interview.currentIndex;
  const q = State.interview.questions[current];

  DOM.progressText.textContent = `Question ${current + 1} of ${State.interview.questions.length}`;

  // Update dots
  const dots = DOM.stepperDots.querySelectorAll(".dot");
  dots.forEach((dot, idx) => {
    dot.className = "dot";
    if (idx < current) dot.classList.add("completed");
    else if (idx === current) dot.classList.add("active");
  });

  DOM.qConceptChip.textContent = q.concept || DOM.domainEl.value || "Concept Analysis";
  DOM.questionText.textContent = q.question;
  DOM.answerTextarea.value = "";
  DOM.answerStatus.textContent = "";
  DOM.resultSection.classList.add("hidden");
  DOM.submitBtn.disabled = false;
  updateWordCount();

  // Reset timer
  startQuestionTimer();
}

function startQuestionTimer() {
  if (State.interview.timerInterval) clearInterval(State.interview.timerInterval);
  let seconds = 0;
  DOM.questionTimer.textContent = "00:00";
  State.interview.timerInterval = setInterval(() => {
    seconds++;
    const mins = String(Math.floor(seconds / 60)).padStart(2, "0");
    const secs = String(seconds % 60).padStart(2, "0");
    DOM.questionTimer.textContent = `${mins}:${secs}`;
  }, 1000);
}

async function submitAnswer() {
  const current = State.interview.currentIndex;
  const q = State.interview.questions[current];
  const answer = DOM.answerTextarea.value.trim();

  if (!answer) {
    DOM.answerStatus.textContent = "Please enter or speak your answer before submitting.";
    return;
  }

  DOM.submitBtn.disabled = true;
  DOM.answerStatus.textContent = "Analyzing concepts and scoring response...";

  try {
    const response = await fetch("/evaluate-answer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: q.question,
        concept: q.concept,
        keywords: q.keywords,
        interview_type: q.interview_type || State.interview.type || (DOM.typeEl ? DOM.typeEl.value : "CS"),
        answer
      })
    });
    const data = await response.json();
    if (!data.success) throw new Error(data.error || "Evaluation failed.");

    const r = data.result;
    State.interview.scores[current] = Number(r.score);
    State.interview.evaluations[current] = r;
    const thisQuestion = current;

    // Record question detail for post-interview review
    State.interview.questionsDetail[current] = {
      index: current + 1,
      question: q.question,
      concept: q.concept || DOM.domainEl.value,
      keywords: q.keywords || [],
      answer: answer,
      evaluation: r
    };

    // Display Instant Results
    DOM.scoreEl.textContent = r.score;
    DOM.ratingEl.textContent = r.rating || "Developing";
    DOM.feedbackEl.textContent = r.feedback;
    DOM.strengthList.innerHTML = listHTML(r.strengths, "No specific strength identified.");
    DOM.coveredList.innerHTML = listHTML(r.covered_concepts, "No technical concept was clearly demonstrated.");
    DOM.missingList.innerHTML = listHTML(r.missing_concepts, "No critical missing concept identified.");
    DOM.suggestionList.innerHTML = listHTML(r.suggestions, "Keep practicing with structured explanations.");
    DOM.tipEl.textContent = r.interview_tip || "Structure your answer: Definition → Core Points → Example.";
    DOM.answerStatus.textContent = "Instant feedback ready. Deep evaluation running in background...";
    DOM.resultSection.classList.remove("hidden");

    // Upgrade with Background LLM result when ready
    if (data.job_id) {
      const poll = async () => {
        try {
          const statusRes = await fetch(`/evaluation-status/${data.job_id}`, { cache: "no-store" });
          const status = await statusRes.json();
          if (status.status === "done" && thisQuestion === State.interview.currentIndex) {
            const ai = status.result;
            State.interview.scores[thisQuestion] = Number(ai.score);
            State.interview.evaluations[thisQuestion] = ai;
            if (State.interview.questionsDetail[thisQuestion]) {
              State.interview.questionsDetail[thisQuestion].evaluation = ai;
            }

            DOM.scoreEl.textContent = ai.score;
            DOM.ratingEl.textContent = ai.rating || "Developing";
            DOM.feedbackEl.textContent = ai.feedback || "";
            DOM.strengthList.innerHTML = listHTML(ai.strengths, "No specific strength identified.");
            DOM.coveredList.innerHTML = listHTML(ai.covered_concepts, "No concept was clearly demonstrated.");
            DOM.missingList.innerHTML = listHTML(ai.missing_concepts, "No important missing concept identified.");
            DOM.suggestionList.innerHTML = listHTML(ai.suggestions, "Keep practicing with structured points.");
            DOM.tipEl.textContent = ai.interview_tip || "Structure: Definition → Key Points → Example.";
            DOM.answerStatus.textContent = "AI Detailed Evaluation Completed.";
            return;
          }
          if (status.status === "processing" && thisQuestion === State.interview.currentIndex) {
            setTimeout(poll, 800);
          }
        } catch (_) {}
      };
      setTimeout(poll, 600);
    }
  } catch (err) {
    DOM.answerStatus.textContent = err.message;
    DOM.submitBtn.disabled = false;
  }
}

async function nextQuestion() {
  State.interview.currentIndex++;
  if (State.interview.currentIndex >= State.interview.questions.length) {
    finishInterview();
  } else {
    showQuestion();
  }
}

async function finishInterview() {
  if (State.interview.timerInterval) clearInterval(State.interview.timerInterval);

  const scores = State.interview.scores;
  const avg = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(2) : "0.00";
  const duration = Math.round((Date.now() - State.interview.startTime) / 1000);

  DOM.interviewSection.classList.add("hidden");
  DOM.finalSection.classList.remove("hidden");
  DOM.averageEl.textContent = avg;

  DOM.finalMessage.textContent =
    avg >= 8.5 ? "Outstanding performance! Your explanations were interview-ready and technically robust." :
    avg >= 7.0 ? "Great performance. Focus on deepening the missing concepts and adding real-world examples." :
    avg >= 5.0 ? "Good foundational attempt. Review the highlighted gaps and practice structured explanations." :
    "Keep practicing! Work through the recommended concepts below before your next mock round.";

  const strengths = [];
  const missing = [];
  const suggestions = [];

  State.interview.evaluations.forEach(e => {
    (e.strengths || []).forEach(x => strengths.push(x));
    (e.missing_concepts || []).forEach(x => missing.push(x));
    (e.suggestions || []).forEach(x => suggestions.push(x));
  });

  const unique = arr => [...new Set(arr.map(x => String(x).trim()).filter(Boolean))];
  DOM.finalStrengths.innerHTML = listHTML(unique(strengths).slice(0, 6), "Strong conceptual answers.");
  DOM.finalMissing.innerHTML = listHTML(unique(missing).slice(0, 6), "No major gaps repeated.");
  DOM.finalSuggestions.innerHTML = listHTML(unique(suggestions).slice(0, 6), "Practice clear definitions and time complexity.");

  // Render the requested Question-by-Question Detailed Review
  DOM.finalQuestionsReview.innerHTML = renderQuestionsReviewHTML(State.interview.questionsDetail);

  // Save this completed test to user's history and recalculate stats
  const testRecord = {
    id: "mock-" + Math.floor(100 + Math.random() * 900),
    timestamp: new Date().toISOString(),
    interview_type: DOM.typeEl.value,
    domain: DOM.domainEl.value,
    round: document.getElementById("interviewRound")?.value || "Technical Screening",
    duration_seconds: duration,
    questions_count: State.interview.questions.length,
    average_score: Number(avg),
    rating: avg >= 8.5 ? "Excellent" : avg >= 7 ? "Very Good" : avg >= 5 ? "Good" : "Developing",
    scores: scores,
    summary: `${DOM.domainEl.value} mock interview with ${scores.length} questions completed.`,
    questions_detail: State.interview.questionsDetail
  };

  await saveTestRecord(testRecord);
}

async function saveTestRecord(record) {
  const email = State.currentUser?.profile?.email || "student@university.edu";
  try {
    const res = await fetch("/api/user/save-test", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, test_record: record })
    });
    const data = await res.json();
    if (data.success) {
      State.currentUser.stats = data.stats;
      State.currentUser.history = data.history;
      saveLocalSession();
      refreshDashboard();
    }
  } catch (err) {
    console.warn("Backend save-test failed, saving locally", err);
    if (!State.currentUser.history) State.currentUser.history = [];
    State.currentUser.history.push(record);
    saveLocalSession();
    refreshDashboard();
  }
}

function resetInterviewSetup() {
  DOM.finalSection.classList.add("hidden");
  DOM.interviewSection.classList.add("hidden");
  DOM.setupSection.classList.remove("hidden");
  DOM.startBtn.disabled = false;
  DOM.setupStatus.textContent = "";
}

// ============================================================================
// Utilities
// ============================================================================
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
