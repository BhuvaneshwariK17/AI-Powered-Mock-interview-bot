import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
USERS_FILE = BASE_DIR / "data" / "users_store.json"

hr_session = {
    "id": "mock-hr-105",
    "timestamp": "2026-11-02T14:15:08.604Z",
    "interview_type": "HR",
    "domain": "General HR",
    "round": "Round 3: HR & Behavioral Assessment",
    "duration_seconds": 344,
    "questions_count": 5,
    "average_score": 8.8,
    "rating": "Very Good",
    "scores": [8, 9, 9, 9, 9],
    "summary": "General HR & Behavioral mock interview covering Problem Solving, Technology Adoption, Overlapping Deadlines, Company Evaluation, and Urgent Prioritization.",
    "questions_detail": [
        {
            "index": 1,
            "question": "Describe a difficult problem you solved.",
            "concept": "Describe a difficult problem you solved.",
            "keywords": [
                "identified root cause",
                "systematic debugging",
                "evaluated trade-offs",
                "implemented fix",
                "tested thoroughly",
                "measurable impact"
            ],
            "answer": "One difficult problem I faced was while developing my AI-Powered Mock Interview Bot project.\nI encountered errors in connecting the AI model and retrieving relevant interview questions.\nInitially, I struggled to identify the cause of the errors and improve the response time.\nI researched the issue, tested different solutions, and fixed the problems step by step.\nThis experience taught me the importance of patience, problem-solving, and continuous learning.",
            "evaluation": {
                "score": 8,
                "rating": "Very Good",
                "covered_concepts": [
                    "identified root cause",
                    "systematic debugging",
                    "implemented fix",
                    "tested thoroughly"
                ],
                "missing_concepts": [
                    "evaluated trade-offs",
                    "measurable impact"
                ],
                "strengths": [
                    "You demonstrated key answer concepts: identified root cause, systematic debugging, implemented fix.",
                    "Your answer contains a clear practical project example and step-by-step resolution."
                ],
                "suggestions": [
                    "Quantify the performance gain or speedup achieved (measurable impact).",
                    "Use the STAR method (Situation → Task → Action → Result) with concrete metrics."
                ],
                "feedback": "Strong answer demonstrating real-world problem solving, debugging patience, and root-cause analysis.",
                "interview_tip": "Use the STAR method: Situation → Task → Action → Result."
            }
        },
        {
            "index": 2,
            "question": "How do you decide what to learn when a technology is new to you?",
            "concept": "How do you decide what to learn when a technology is new to you",
            "keywords": [
                "official documentation",
                "build hands-on mini projects",
                "read open-source code",
                "practice coding exercises",
                "core concepts first",
                "iterative development"
            ],
            "answer": "When I come across a new technology, I first understand its purpose and basic concepts.\nI refer to official documentation, tutorials, and online learning resources.\nThen, I practise by writing small programs or building simple projects.\nIf I face difficulties, I research and learn from my mistakes.\nI focus on continuous learning and applying the knowledge practically.",
            "evaluation": {
                "score": 9,
                "rating": "Very Good",
                "covered_concepts": [
                    "official documentation",
                    "build hands-on mini projects",
                    "core concepts first",
                    "practice coding exercises",
                    "iterative development"
                ],
                "missing_concepts": [
                    "read open-source code"
                ],
                "strengths": [
                    "You demonstrated key answer concepts: official documentation, build hands-on mini projects, core concepts first.",
                    "Well-structured explanation emphasizing continuous learning and hands-on practice."
                ],
                "suggestions": [
                    "Mention exploring open-source repositories or reading community GitHub discussions.",
                    "Use the STAR method (Situation → Task → Action → Result) with concrete examples."
                ],
                "feedback": "Outstanding learning strategy highlighting documentation, practical implementation, and debugging.",
                "interview_tip": "Use the STAR method: Situation → Task → Action → Result."
            }
        },
        {
            "index": 3,
            "question": "How do you stay productive when several deadlines overlap?",
            "concept": "How do you stay productive when several deadlines overlap",
            "keywords": [
                "Eisenhower matrix",
                "urgent vs important",
                "negotiate scope if needed",
                "deep work blocks",
                "organized checklist",
                "executed systematically"
            ],
            "answer": "How I stay productive when several deadlines overlap is as follows:\n\n1. Planning: I list all my tasks and note their deadlines.\n2. Prioritization: I focus on urgent and important tasks first.\n3. Organization: I divide bigger tasks into smaller, manageable steps.\n4. Concentration: I avoid distractions and focus on one task at a time.\n5. Progress: I regularly track my work to complete everything on time.",
            "evaluation": {
                "score": 9,
                "rating": "Very Good",
                "covered_concepts": [
                    "urgent vs important",
                    "deep work blocks",
                    "organized checklist",
                    "executed systematically"
                ],
                "missing_concepts": [
                    "Eisenhower matrix",
                    "negotiate scope if needed"
                ],
                "strengths": [
                    "You addressed: urgent vs important, deep work blocks, organized checklist.",
                    "Clean 5-point structure demonstrating disciplined time management and focus."
                ],
                "suggestions": [
                    "Explicitly reference the Eisenhower Matrix or calendar time-boxing.",
                    "Highlight practical examples and measurable impact."
                ],
                "feedback": "Clear, systematic approach to managing high-pressure situations and competing priorities.",
                "interview_tip": "Use the STAR method: Situation → Task → Action → Result."
            }
        },
        {
            "index": 4,
            "question": "What factors do you consider when evaluating a company?",
            "concept": "What factors do you consider when evaluating a company",
            "keywords": [
                "engineering culture and excellence",
                "steep learning curve",
                "talented and supportive teammates",
                "impactful product mission",
                "work-life balance and ethical standards"
            ],
            "answer": "When evaluating a company, I consider:\n1. Work Environment: I look for a positive, supportive, and collaborative workplace.\n2. Learning Opportunities: I prefer companies that encourage employees to master new technologies and skills.\n3. Career Growth: I look for structured opportunities for mentorship and professional advancement.\n4. Company Culture: I value teamwork, transparency, and open communication.\n5. Job Stability: I look for a company with a strong reputation and impactful long-term product vision.",
            "evaluation": {
                "score": 9,
                "rating": "Very Good",
                "covered_concepts": [
                    "engineering culture and excellence",
                    "steep learning curve",
                    "talented and supportive teammates",
                    "impactful product mission",
                    "work-life balance and ethical standards"
                ],
                "missing_concepts": [],
                "strengths": [
                    "You addressed: engineering culture, steep learning curve, talented teammates.",
                    "Covered all critical dimensions of company evaluation thoughtfully."
                ],
                "suggestions": [
                    "Connect these factors to your enthusiasm for this specific engineering team.",
                    "Highlight practical examples and measurable impact."
                ],
                "feedback": "Mature and comprehensive criteria demonstrating high alignment with positive engineering cultures.",
                "interview_tip": "Use the STAR method: Situation → Task → Action → Result."
            }
        },
        {
            "index": 5,
            "question": "What do you do when you receive an urgent task unexpectedly?",
            "concept": "What do you do when you receive an urgent task unexpectedly",
            "keywords": [
                "assess urgency and business impact",
                "re-prioritize current task queue",
                "inform stakeholders proactively",
                "execute swiftly without panic",
                "maintain quality",
                "resume planned work"
            ],
            "answer": "When I receive an urgent task unexpectedly:\n1. Understanding: I first analyze the task requirements and expected business outcome.\n2. Prioritization: I evaluate urgency against current tasks and adjust my schedule.\n3. Planning: I quickly outline a step-by-step plan to resolve it efficiently.\n4. Execution: I maintain calm focus and complete the highest-impact elements first.\n5. Delivery: I verify quality through testing and deliver within the deadline, then resume normal workflow.",
            "evaluation": {
                "score": 9,
                "rating": "Very Good",
                "covered_concepts": [
                    "assess urgency and business impact",
                    "re-prioritize current task queue",
                    "execute swiftly without panic",
                    "maintain quality",
                    "resume planned work"
                ],
                "missing_concepts": [
                    "inform stakeholders proactively"
                ],
                "strengths": [
                    "You addressed: assess urgency, re-prioritize, execute swiftly without panic, maintain quality.",
                    "Excellent composure and methodical execution under unexpected workload."
                ],
                "suggestions": [
                    "Mention proactively notifying stakeholders or manager about timeline adjustments.",
                    "Use the STAR method (Situation → Task → Action → Result) with concrete examples."
                ],
                "feedback": "Strong behavioral answer showcasing composure, rapid prioritization, and quality assurance.",
                "interview_tip": "Use the STAR method: Situation → Task → Action → Result."
            }
        }
    ]
}

def update():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        store = json.load(f)

    # Base profile for Aarav Sharma
    profile = {
        "name": "Aarav Sharma",
        "email": "demo@student.edu",
        "college": "National Institute of Technology",
        "degree": "B.Tech in Computer Science & Engineering",
        "grad_year": "2026",
        "target_role": "Software Development Engineer (SDE-1)",
        "target_companies": [
            "Google",
            "Microsoft",
            "Amazon",
            "Infosys",
            "Adobe"
        ],
        "skills": [
            "Data Structures",
            "Algorithms",
            "Java",
            "Python",
            "SQL",
            "DBMS",
            "Operating Systems",
            "System Design"
        ],
        "bio": "Final-year Computer Science undergraduate actively training for campus placements and top tech company technical interviews."
    }

    # Ensure demo@student.edu exists and has all 5 sessions
    demo_user = store.get("demo@student.edu")
    if not demo_user:
        demo_user = {"profile": profile, "history": []}
        store["demo@student.edu"] = demo_user

    demo_user["profile"] = dict(profile)
    demo_user["profile"]["email"] = "demo@student.edu"

    # Filter out any old mock-274 or mock-hr-105 so we don't have duplicate HR sessions
    existing_history = [h for h in demo_user.get("history", []) if h.get("id") not in ("mock-hr-105", "mock-274")]
    # If the standard 4 tests aren't present in demo, copy from sample
    sample_user = store.get("sample@student.edu", {})
    if len(existing_history) < 4 and sample_user.get("history"):
        existing_history = [h for h in sample_user.get("history", []) if h.get("id") in ("mock-cs-101", "mock-dsa-102", "mock-sql-103", "mock-java-104")]

    demo_user["history"] = existing_history + [hr_session]

    # Also update sample@student.edu so it matches
    if "sample@student.edu" in store:
        sample_hist = [h for h in store["sample@student.edu"].get("history", []) if h.get("id") not in ("mock-hr-105", "mock-274")]
        store["sample@student.edu"]["history"] = sample_hist + [hr_session]

    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)

    print("Successfully updated demo student with all details and additional HR interview status!")
    print(f"Total tests in demo@student.edu: {len(demo_user['history'])}")

if __name__ == "__main__":
    update()

