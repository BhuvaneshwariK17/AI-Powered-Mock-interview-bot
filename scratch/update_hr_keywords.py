import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = BASE_DIR / "data" / "questions.json"

HR_ANSWER_KEYWORDS = {
    # Introduction
    "HR-001": ["background", "degree", "projects", "skills", "passion", "career goals"],
    "HR-021": ["experience", "technical stack", "college background", "achievements", "interests", "career aspirations"],
    "HR-041": ["collaborative team", "continuous learning", "open communication", "psychological safety", "ownership", "constructive feedback"],
    "HR-061": ["problem-solving agility", "adaptability", "consistency", "team collaboration", "curiosity", "ownership mindset"],
    "HR-081": ["dependable and punctual", "collaborative and supportive", "organized and systematic", "calm under pressure", "detail-oriented", "approachable team member"],

    # Motivation
    "HR-002": ["passion", "growth", "impact", "innovative technologies", "culture", "contribute"],
    "HR-022": ["aligns with goals", "learning opportunity", "challenging problems", "engineering excellence", "career development", "company mission"],
    "HR-042": ["scalable systems", "hands-on responsibilities", "mentorship opportunities", "innovative tech stack", "real-world user impact", "career alignment"],
    "HR-062": ["solving difficult technical problems", "seeing real user impact", "continuous skill mastery", "team collaboration and camaraderie", "delivering high quality code"],
    "HR-082": ["strong engineering-first culture", "innovative products at scale", "clear career growth path", "talented teammates to learn from", "collaborative and inclusive environment"],

    # Strengths
    "HR-003": ["problem-solving", "fast learner", "consistency", "clean code", "collaboration", "perseverance"],
    "HR-023": ["analytical thinking", "adaptability", "debugging skills", "communication", "time management", "reliability"],
    "HR-043": ["analytical mindset", "logical reasoning", "quick grasping", "structured debugging", "attention to detail", "consistency"],
    "HR-063": ["proactive initiative", "systematic problem breakdown", "resolved critical bottleneck", "positive measurable outcome", "milestone achieved", "team recognition"],
    "HR-083": ["reliability and follow-through", "always willing to help", "clear communication", "staying calm during outages", "hardworking dedication", "solution-oriented mindset"],

    # Weaknesses
    "HR-004": ["self-awareness", "public speaking", "delegation", "active steps", "practice", "measurable progress"],
    "HR-024": ["perfectionism", "time allocation", "asking for help earlier", "feedback loop", "gradual improvement", "conscious effort"],
    "HR-044": ["system design", "cloud technologies", "active listening", "practice routine", "mentorship guidance", "practical projects"],
    "HR-064": ["overcoming procrastination", "daily planning and prioritization", "Pomodoro focus sessions", "calendar time-blocking", "increased productivity", "consistent discipline"],
    "HR-084": ["use checklists and templates", "seek peer code review early", "set automated calendar reminders", "ask clarifying questions early", "maintain accountability", "track progress systematically"],

    # Teamwork
    "HR-005": ["collaboration", "shared goal", "divided tasks", "open communication", "mutual support", "successful outcome"],
    "HR-025": ["hackathon collaboration", "group project", "role clarity", "active participation", "peer feedback", "delivered on time"],
    "HR-045": ["objective evaluation", "pros and cons analysis", "listening to viewpoints", "data-driven tests", "finding compromise", "consensus building"],
    "HR-065": ["empathetic approach", "pair programming session", "clarifying complex concepts", "sharing workload during crunch", "encouragement and patience", "project delivered together"],
    "HR-085": ["regular daily standups", "documented decisions in Notion or Jira", "concise Slack updates", "active listening", "clear milestone tracking", "complete transparency"],

    # Conflict
    "HR-006": ["stay calm", "active listening", "understand perspectives", "focus on facts", "healthy debate", "mutual resolution"],
    "HR-026": ["private discussion", "empathy", "finding common ground", "professionalism", "win-win solution", "aligned on goals"],
    "HR-046": ["benchmarks and evidence", "technical proof of concept", "trade-offs analysis", "respectful discussion", "team lead guidance", "commit once decided"],
    "HR-066": ["clarify intent respectfully", "speak one-on-one", "take responsibility for communication gap", "constructive and supportive tone", "reassurance", "strengthen working relationship"],
    "HR-086": ["timebox technical discussion", "focus on MVP requirements", "consult senior tech lead for tie-breaker", "reach pragmatic compromise", "keep momentum moving forward", "iterate post-launch"],

    # Leadership
    "HR-007": ["took initiative", "defined vision", "delegated responsibilities", "motivated team", "removed blockers", "delivered results"],
    "HR-027": ["organized project roadmap", "led technical design", "encouraged peers", "stepped up during crunch", "successful delivery", "team confidence"],
    "HR-047": ["celebrate small wins", "break down complexity", "reassure strengths", "lead by example", "open retrospective", "refocus on core goals"],
    "HR-067": ["servant leadership", "empowering teammates", "clear vision and expectations", "accountability", "empathy and listening", "fostering team growth"],
    "HR-087": ["spotted an unhandled bug or gap", "proactive initiative to resolve", "wrote missing documentation", "automated manual repetitive step", "prevented downstream delay", "saved team valuable hours"],

    # Failure
    "HR-008": ["owned mistake", "analyzed root cause", "corrective action", "key takeaway", "growth mindset", "applied in next project"],
    "HR-028": ["missed edge case", "transparent communication", "rapid fix", "implemented testing", "resilience", "long-term improvement"],
    "HR-048": ["underestimated scope", "better estimation techniques", "early escalation", "thorough validation", "maturity", "stronger development process"],
    "HR-068": ["acknowledge mistake immediately", "mitigate immediate impact", "post-mortem analysis", "implement safeguards to prevent recurrence", "regain focus", "learn and adapt"],
    "HR-088": ["conduct blameless retrospective", "review objective metrics and data", "identify key failure points", "extract constructive takeaways", "formulate actionable improvements", "pivot strategically"],

    # Pressure
    "HR-009": ["prioritize tasks", "stay calm", "break into milestones", "time management", "clear focus", "timely delivery"],
    "HR-029": ["triage issues", "manage stress", "consistent pacing", "proactive updates", "eliminated distractions", "high quality output"],
    "HR-049": ["Eisenhower matrix", "urgent vs important", "negotiate scope if needed", "deep work blocks", "organized checklist", "executed systematically"],
    "HR-069": ["assess urgency and business impact", "re-prioritize current task queue", "inform stakeholders proactively", "execute swiftly without panic", "maintain quality", "resume planned work"],
    "HR-089": ["run automated test suites", "follow strict deployment checklist", "avoid hasty shortcuts", "double-check critical calculations and queries", "maintain methodical calm process"],

    # Adaptability
    "HR-010": ["open mindset", "quick learning curve", "positive attitude", "embrace new tools", "pivot smoothly", "continuous progress"],
    "HR-030": ["framework shift", "adjust to new requirements", "resilience", "proactive upskilling", "maintained momentum", "team flexibility"],
    "HR-050": ["understand underlying business need", "assess technical impact", "refactor code cleanly", "re-estimate timeline", "collaborate with stakeholders", "agile mindset"],
    "HR-070": ["read official documentation", "built working proof of concept", "troubleshot errors independently", "rapid comprehension", "successfully integrated into project", "shared knowledge with team"],
    "HR-090": ["analyze new constraints calmly", "brainstorm viable alternative plans", "adopt agile mindset", "consult team for input", "execute new path decisively", "document lessons learned"],

    # Problem Solving
    "HR-011": ["identified root cause", "systematic debugging", "evaluated trade-offs", "implemented fix", "tested thoroughly", "measurable impact"],
    "HR-031": ["performance bottleneck", "data anomaly", "algorithmic optimization", "reproduced issue", "optimized solution", "verified results"],
    "HR-051": ["break into smaller components", "first principles thinking", "research documentation and GitHub", "prototype simplest case", "iterative refinement", "verify assumptions"],
    "HR-071": ["examine error logs and stack traces", "search documentation and StackOverflow", "isolate reproducible minimal test case", "prepare specific questions and tried solutions", "respect colleague's time"],
    "HR-091": ["benchmarked latency and memory", "compared time and space complexity", "evaluated code maintainability", "built decision matrix", "justified chosen architecture with trade-offs"],

    # Communication
    "HR-012": ["real-world analogies", "avoid technical jargon", "focus on business value", "visual diagrams", "checked comprehension", "patient explanation"],
    "HR-032": ["relatable metaphors", "high-level summary", "interactive questions", "tailored to listener", "clarity over complexity", "empathetic tone"],
    "HR-052": ["early transparent notification", "state clear root cause", "present mitigation options", "revised realistic timeline", "reassurance on quality and testing"],
    "HR-072": ["structured bullet points", "clear PR descriptions with screenshots", "reproduction steps", "concise and polite language", "context before details", "proofread for clarity"],
    "HR-092": ["pause and read listener engagement", "ask where confusion began", "switch to a simple diagram or analogy", "eliminate jargon terms", "confirm understanding before proceeding"],

    # Career
    "HR-013": ["technical domain expertise", "senior engineering role", "mentoring junior developers", "architectural decisions", "driving business impact", "continuous growth"],
    "HR-033": ["deep technical mastery", "leading key modules", "end-to-end ownership", "contributing to tech community", "expanded responsibilities", "thought leadership"],
    "HR-053": ["full-stack or backend specialist", "tech lead path", "system architect", "solving scalable challenges", "impactful leadership", "technical stewardship"],
    "HR-073": ["production code standards", "CI/CD automated pipelines", "cloud infrastructure and Docker", "collaborative code reviews", "scalable system design", "domain business knowledge"],
    "HR-093": ["provides deep practical engineering exposure", "mentorship from experienced engineers", "aligns with backend and system interests", "strong career foundation", "long-term commitment to company mission"],

    # Company
    "HR-014": ["strong CS fundamentals", "quick learner", "hands-on project experience", "work ethic", "cultural alignment", "eager to add value"],
    "HR-034": ["adaptable problem solver", "ownership mindset", "positive energy", "fast turnaround", "dedicated to excellence", "strong culture fit"],
    "HR-054": ["core products and architecture", "engineering blog and GitHub", "company mission and values", "recent tech announcements", "interview role requirements", "business model"],
    "HR-074": ["engineering culture and excellence", "steep learning curve", "talented and supportive teammates", "impactful product mission", "work-life balance and ethical standards"],
    "HR-094": ["clear goal expectations", "regular constructive feedback", "unblocking obstacles", "long-term career mentorship", "trust and psychological safety", "autonomy to solve problems"],

    # Ethics
    "HR-015": ["integrity", "company policy compliance", "objective facts", "escalate to manager", "protect user trust", "confidentiality"],
    "HR-035": ["refuse unethical shortcut", "transparent reporting", "data privacy adherence", "moral responsibility", "whistleblower protocols", "adhere to standards"],
    "HR-055": ["private conversation to understand", "remind of security or policy risk", "escalate if unresolved or critical", "protect company assets", "maintain professionalism", "avoid gossip"],
    "HR-075": ["prioritize core stability and security", "transparent discussion on scope reduction", "negotiate non-critical features", "prevent technical debt", "agree on MVP release with fast follow-up"],
    "HR-095": ["stand firmly by honesty and ethics", "explain technical and business risks of hiding", "document issue factually and transparently", "escalate to appropriate leadership", "collaborate to fix the issue proactively"],

    # Learning
    "HR-016": ["official documentation", "build hands-on mini projects", "read open-source code", "practice coding exercises", "core concepts first", "iterative development"],
    "HR-036": ["structured tutorials", "reproduce examples", "build end-to-end app", "debug errors independently", "write notes or blog", "deepen understanding"],
    "HR-056": ["project requirements", "industry adoption and community", "fundamental architecture", "official quickstart", "practical utility", "learning roadmap"],
    "HR-076": ["apply knowledge to real project", "encounter and debug edge cases", "request code review feedback", "benchmark performance", "write reusable libraries or modules"],
    "HR-096": ["learning by building projects", "hands-on coding and debugging", "explaining concepts to peers", "reading official documentation", "active experimentation and trial"],

    # Time Management
    "HR-017": ["Eisenhower matrix", "impact assessment", "break into subtasks", "calendar time-boxing", "tackle high priority first", "regular progress review"],
    "HR-037": ["identify dependencies", "to-do list management", "focus on blocking items", "clear deadline targets", "avoid multitasking", "efficient execution"],
    "HR-057": ["break into atomic tasks", "reference past similar work", "buffer for testing and edge cases", "consult senior engineer", "iterative estimation", "track velocity"],
    "HR-077": ["communicate delay proactively", "re-assess bottlenecks and root causes", "request senior guidance or pair program", "cut non-essential complexity", "focused sprint to completion"],
    "HR-097": ["align with sprint and business objectives", "evaluate blocker and customer impact", "tackle highest impact tasks first", "clarify priorities with manager", "execute in organized sequence"],

    # Feedback
    "HR-018": ["receptive without being defensive", "listen actively", "ask clarifying questions", "create action plan", "implement changes", "follow up with progress"],
    "HR-038": ["growth mindset", "thank the reviewer", "reflect on suggestions", "code quality improvement", "tangible progress shown", "professional maturity"],
    "HR-058": ["pause and self-reflect", "seek specific examples", "understand reviewer perspective", "identify blind spots", "welcome opportunity to improve", "adjust habits"],
    "HR-078": ["received feedback on code modularity", "adopted unit testing and TDD habits", "improved documentation practices", "measurable code quality gain", "grateful for constructive guidance"],
    "HR-098": ["schedule dedicated 1-on-1 check-in", "ask specific targeted questions on performance", "request concrete areas for improvement", "take notes with open mind", "create action plan and follow up"],

    # Achievement
    "HR-019": ["challenging project", "consistent hard work", "overcame obstacles", "delivered on time", "positive user feedback", "lasting impact and pride"],
    "HR-039": ["hackathon win or ranking", "open source contribution", "complex feature completed", "academic milestone", "team recognition", "perseverance"],
    "HR-059": ["built app in unfamiliar tech stack", "rapid prototyping under deadline", "solved tough architectural bug", "self-taught framework", "successful deployment", "high performance"],
    "HR-079": ["capstone project completion", "solved real-world problem", "clean scalable software architecture", "high grade or faculty recognition", "invaluable teamwork experience"],
    "HR-099": ["mastered core algorithms and data structures", "maintained daily problem-solving habit", "built portfolio of full-stack projects", "significant improvement in code quality", "interview readiness and confidence"],

    # Projects
    "HR-020": ["project problem statement", "tech stack choices", "individual contribution", "technical challenges overcome", "testing and deployment", "key learnings and results"],
    "HR-040": ["full-stack application", "REST API integration", "database design", "user authentication", "responsive frontend", "live hosted demo"],
    "HR-060": ["complex async bugs or state management", "database performance optimization", "third-party API integration", "systematic debugging", "successful resolution", "lessons learned"],
    "HR-080": ["mapped tasks to member strengths", "defined clear module interfaces", "agreed on API contracts early", "scheduled regular sync check-ins", "seamless integration with fewer merge conflicts"],
    "HR-100": ["modular decoupled architecture", "comprehensive unit and integration tests", "database indexing and Redis caching", "robust error handling and logging", "strict security and auth best practices"],
}

def update():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        questions = json.load(f)

    updated_count = 0
    for q in questions:
        qid = q.get("id")
        if qid in HR_ANSWER_KEYWORDS:
            q["keywords"] = HR_ANSWER_KEYWORDS[qid]
            updated_count += 1

    with open(QUESTIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(questions, f, indent=2)

    print(f"Successfully updated {updated_count} HR questions with high-quality answer keywords.")

if __name__ == "__main__":
    update()
