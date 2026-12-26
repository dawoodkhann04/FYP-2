"""Builds 'Test Plan.docx' (test levels, techniques, sample test cases).  Run: python make_test_plan.py"""
import os

import dochelpers as d
from dochelpers import BUL, H, KV, P, TABLE

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Test Plan.docx"))
d.new_doc()
d.title_page("TEST PLAN", "Test levels, testing techniques and test cases",
             ["Version 1.0", "Final Year Project", "December 2026"])
d.toc()

# ------------------------------------------------------------------ 1
H("1. Introduction", 1)
P("This test plan explains **what** will be tested in the Automated Exam Proctoring System, **at which level**, "
  "**with which technique**, and **how we decide that testing is finished**. It is based on the Software "
  "Requirements Specification (FR-01 to FR-20, NFR-01 to NFR-27) and the fully dressed use cases (UC-01 to UC-11).")
P("**Objectives**")
BUL(["Check that every functional requirement works as written.",
     "Check the important quality requirements: security, reliability, performance and usability.",
     "Measure the accuracy of the computer vision detections.",
     "Find and fix defects before the final demonstration."])

H("2. Scope", 1)
TABLE(["In scope", "Out of scope"],
      [[["Registration, login and role-based access",
         "Examination creation, questions, time settings and publishing",
         "Exam ID check, join requests and examiner decisions",
         "Taking the examination: questions, timer, autosave, submit",
         "Monitoring: CV detections, browser activity, event recording with snapshots",
         "Reviewing flagged events, feedback, reports",
         "Security, performance, reliability and usability checks"],
        ["Training of the CV models (only their results are tested)",
         "Browsers other than Chrome, Edge and Firefox",
         "Mobile phones and tablets",
         "Very large-scale load (thousands of users at once)",
         "Hosting provider infrastructure"]]],
      [8.2, 8.2])

# ------------------------------------------------------------------ 3
H("3. Test Approach (V-Model)", 1)
P("Testing follows the **V-Model**: each development stage has a matching test level. Lower levels are run first; "
  "a level starts only when the level below it has passed.")
TABLE(["Development stage", "Matching test level", "Checks against"],
      [["Code (functions, components)", "Unit testing", "Detailed design"],
       ["Architecture (tiers, managers, CV module)", "Integration testing", "Architecture Diagram and sequence "
                                                                            "diagrams"],
       ["Requirements (SRS)", "System testing", "FR and NFR in the SRS"],
       ["User needs (use cases)", "Acceptance testing", "Fully dressed use cases"]],
      [5.6, 4.4, 6.4])

# ------------------------------------------------------------------ 4 levels
H("4. Test Levels", 1)
LEVELS = [
    ("4.1 Unit Testing", [
        ("Goal", "Test the smallest parts of the code on their own."),
        ("What is tested", ["Backend: validation functions, password hashing, Exam ID generator, business logic "
                            "of each manager (for example 'can this student start the exam?').",
                            "Frontend: React components such as the login form, timer and question view.",
                            "CV service: each detector function on single sample images."]),
        ("Who / when", "Developers, while writing the code"),
        ("Techniques", "White-box (statement and branch coverage), equivalence partitioning, boundary value "
                       "analysis"),
        ("Tools", "Vitest (frontend and backend), React Testing Library, pytest (CV service)"),
        ("Exit criteria", "All unit tests pass; at least 70% branch coverage of the business logic layer"),
    ]),
    ("4.2 Integration Testing", [
        ("Goal", "Test that the parts work together, following the architecture."),
        ("What is tested", ["Application Controller → managers → data access → MongoDB (real test database).",
                            "REST API endpoints with real requests (for example POST /auth/register).",
                            "Exam Session Manager ↔ CV module (start and stop monitoring).",
                            "CV module → Monitoring Event Manager → Evidence Storage.",
                            "Frontend ↔ backend API (with the real backend running)."]),
        ("Who / when", "Developers, after the related units pass"),
        ("Approach", "Incremental, bottom-up: data access first, then managers, then the controller and the "
                     "frontend. A mock CV service is used until the real one is ready."),
        ("Techniques", "Interface testing, equivalence partitioning, decision tables, state transition testing"),
        ("Tools", "Vitest + Supertest, Postman, a mock CV service"),
        ("Exit criteria", "All API endpoints return the expected data and status codes; no open critical defects"),
    ]),
    ("4.3 System Testing", [
        ("Goal", "Test the complete system end-to-end against the SRS."),
        ("What is tested", ["All functional requirements FR-01 to FR-20 through the user interface.",
                            "Non-functional requirements: security, performance, reliability, usability, "
                            "compatibility.",
                            "Evaluation of CV accuracy (NFR-04, NFR-05)."]),
        ("Who / when", "Project team (tester role), when all modules are integrated"),
        ("Techniques", "Black-box: use case testing, equivalence partitioning, boundary value analysis, decision "
                       "tables, state transition; plus non-functional testing"),
        ("Tools", "Playwright (automated browser tests), k6 (load), OWASP ZAP (security scan), Chrome DevTools "
                  "(network throttling)"),
        ("Exit criteria", "All Must-priority requirements pass; no open critical or major defects"),
    ]),
    ("4.4 Acceptance Testing", [
        ("Goal", "Confirm that the system is ready and useful for real students and examiners."),
        ("What is tested", "A complete mock examination: an examiner creates and publishes it, students join and "
                           "take it under monitoring, the examiner reviews events and generates the report."),
        ("Who / when", "Supervisor plus a small group of student and examiner volunteers (about 5-10 people), "
                       "before the final demonstration"),
        ("Techniques", "User acceptance testing (UAT) based on the fully dressed use cases; short usability "
                       "questionnaire"),
        ("Exit criteria", "All use cases UC-01 to UC-11 completed successfully; supervisor sign-off"),
    ]),
]
for title, pairs in LEVELS:
    H(title, 2)
    KV(pairs)

# ------------------------------------------------------------------ 5 techniques
H("5. Testing Techniques", 1)
P("A testing technique is a method for choosing good test cases. The techniques below were chosen because they "
  "fit this system. Each one has an example from the project.")
H("5.1 Black-Box Techniques (based on requirements)", 2)
TABLE(["Technique", "Idea", "Where it is used in this system"],
      [["Equivalence partitioning", "Split inputs into groups that behave the same and test one value from each "
                                    "group", "Email (valid / invalid format / already used), role (student / "
                                             "examiner / anything else)"],
       ["Boundary value analysis", "Bugs hide at the edges, so test just below, on and just above each limit",
        "Password length, exam duration, availability start and end time, timer reaching zero"],
       ["Decision table", "List all combinations of conditions and the expected result for each",
        "Can a student start the examination? (section 5.4)"],
       ["State transition", "Test every allowed and not-allowed change of state",
        "Join request and exam attempt states (section 5.5)"],
       ["Use case testing", "Turn each main scenario and each extension into a test",
        "UC-01 to UC-11 (system and acceptance testing)"],
       ["Error guessing", "Use experience to try likely mistakes",
        "Double-clicking Submit, refreshing during the exam, two tabs open, very long text"]],
      [3.6, 5.6, 7.2])
H("5.2 White-Box Techniques (based on the code)", 2)
TABLE(["Technique", "Idea", "Where it is used in this system"],
      [["Statement coverage", "Every line of code runs at least once in a test", "All business logic managers"],
       ["Branch coverage", "Every 'if' runs both its true and its false path",
        "Access checks, exam window checks, detection rule thresholds"]],
      [3.6, 5.6, 7.2])
H("5.3 Non-Functional Testing", 2)
TABLE(["Type", "How it is tested", "Requirement"],
      [["Performance / load", "k6 script with 50 simulated students answering at the same time; measure answer "
                              "save time and frame processing time", "NFR-01, NFR-02, NFR-21"],
       ["Security", "Try to open another user's data, call examiner APIs as a student, use an expired token; "
                    "OWASP ZAP scan for injection and XSS", "NFR-07 to NFR-09, NFR-12"],
       ["Reliability", "Turn off the network during an exam; stop the CV service during an exam",
        "NFR-13, NFR-14, NFR-16"],
       ["Usability", "Volunteers complete tasks without help; short questionnaire (1-5 scale)",
        "NFR-17 to NFR-20"],
       ["Compatibility", "Run the main flows on Chrome, Edge and Firefox", "Section 2.4 of the SRS"],
       ["CV accuracy", "Run each detector on a labelled test set (different lighting, angles and people) and "
                       "compute precision, recall and F1 score", "NFR-04, NFR-05"],
       ["Regression", "Re-run the automated unit, integration and Playwright tests after every change",
        "All"]],
      [3.2, 9.6, 3.6])

H("5.4 Example: Decision Table - Can the student start the examination?", 2)
TABLE(["Condition / Action", "R1", "R2", "R3", "R4", "R5"],
      [["Exam ID exists", "No", "Yes", "Yes", "Yes", "Yes"],
       ["Exam is published and inside its time window", "-", "No", "Yes", "Yes", "Yes"],
       ["Join request status", "-", "-", "Pending", "Rejected", "Accepted"],
       ["**Result**", "Invalid ID error", "Not available message", "Wait for approval", "Access denied",
        "**Exam starts**"]],
      [5.6, 2.1, 2.2, 2.2, 2.1, 2.2])

H("5.5 Example: State Transition - Join request and exam attempt", 2)
P("States: **No request → Pending → Accepted / Rejected**, then **Accepted → In progress → Submitted**.")
TABLE(["Current state", "Event", "Expected next state", "Valid?"],
      [["No request", "Student requests to join", "Pending", "Valid"],
       ["Pending", "Examiner accepts", "Accepted", "Valid"],
       ["Pending", "Examiner rejects", "Rejected", "Valid"],
       ["Accepted", "Student starts exam", "In progress", "Valid"],
       ["In progress", "Student submits or timer ends", "Submitted", "Valid"],
       ["Pending", "Student starts exam", "Stays Pending (start refused)", "Invalid"],
       ["Rejected", "Student starts exam", "Stays Rejected (start refused)", "Invalid"],
       ["Submitted", "Student saves an answer", "Stays Submitted (change refused)", "Invalid"]],
      [3.6, 4.6, 5.6, 2.6])

H("5.6 Example: Boundary Values", 2)
TABLE(["Input", "Rule", "Test values", "Expected"],
      [["Password length", "Minimum 8 characters", "7 / 8 / 9", "Reject / Accept / Accept"],
       ["Exam duration (minutes)", "1 to 300 [limit to be confirmed]", "0 / 1 / 300 / 301",
        "Reject / Accept / Accept / Reject"],
       ["Joining time", "Between start and end time", "1 min before start / at start / 1 min before end / at end",
        "Not allowed / Allowed / Allowed / Not allowed"],
       ["Face absence", "Event after 5 s without a face [to be confirmed]", "4 s / 5 s / 6 s",
        "No event / Event / Event"]],
      [3.6, 4.4, 4.8, 3.6])

# ------------------------------------------------------------------ 6 environment
H("6. Test Environment and Tools", 1)
TABLE(["Item", "Details"],
      [["Hardware", "Laptops with a built-in webcam and microphone (Windows and macOS)"],
       ["Browsers", "Latest Google Chrome, Microsoft Edge and Mozilla Firefox"],
       ["Software", "Node.js LTS, MongoDB test database (separate from development data), Python CV service, "
                    "mock CV service"],
       ["Test data", "Seeded test accounts (students and examiners), sample examinations, labelled image and "
                     "audio set for CV evaluation"],
       ["Tools", "Vitest, React Testing Library, Supertest, pytest, Playwright, Postman, k6, OWASP ZAP"],
       ["Defect tracking", "GitHub Issues (or a shared spreadsheet) with severity labels"]],
      [3.6, 12.8])

# ------------------------------------------------------------------ 7 test cases
H("7. Test Cases", 1)
P("These are the main test cases. Each one names its level, technique and the requirement it checks. "
  "More cases are added during development using the same format.")
TC = [
    ["TC-01", "UC-01 / FR-01", "System", "EP", "Register with valid name, new email, 8+ char password, role "
                                               "Student", "Account created; login page shown"],
    ["TC-02", "UC-01 / FR-01", "System", "EP", "Register with an email that already exists", "Error 'email already "
                                                                                             "in use'; no account"],
    ["TC-03", "UC-01 / FR-01", "Unit", "BVA", "Password of 7, 8 and 9 characters", "7 rejected; 8 and 9 accepted"],
    ["TC-04", "FR-02", "Integration", "EP", "Student token calls POST /exams", "403 Forbidden"],
    ["TC-05", "FR-02 / NFR-08", "Integration", "Error guessing", "Request with expired or edited token",
     "401 Unauthorized"],
    ["TC-06", "UC-02 / FR-04", "System", "Use case", "Create exam, add 3 questions, set duration and window",
     "Draft saved with 3 questions and settings"],
    ["TC-07", "UC-02 / FR-04", "Unit", "BVA", "Duration 0, 1, 300, 301 minutes", "0 and 301 rejected; 1 and 300 "
                                                                                 "accepted"],
    ["TC-08", "UC-03 / FR-05", "Unit", "Branch coverage", "Publish 1000 exams", "All Exam IDs are unique"],
    ["TC-09", "UC-03 / FR-03", "System", "Use case", "Publish an exam with no questions", "Publishing refused; "
                                                                                          "missing items listed"],
    ["TC-10", "UC-04 / FR-06", "System", "Decision table (R1)", "Enter a non-existing Exam ID", "'Invalid Exam ID' "
                                                                                                "message"],
    ["TC-11", "UC-04 / FR-06", "System", "BVA", "Enter a valid ID 1 minute before the start time",
     "'Not available yet' with the time window"],
    ["TC-12", "UC-05 / FR-07", "Integration", "State transition", "Send join request twice", "Only one pending "
                                                                                             "request exists"],
    ["TC-13", "UC-06 / FR-08", "System", "Decision table (R4)", "Examiner rejects; student tries to start",
     "Start refused; 'request rejected' shown"],
    ["TC-14", "UC-06 / FR-08", "System", "Decision table (R5)", "Examiner accepts; student starts", "Exam starts "
                                                                                                    "with timer"],
    ["TC-15", "UC-07 / NFR-13", "System", "Use case (6a)", "Turn off network, answer 2 questions, turn on again",
     "Both answers saved on the server"],
    ["TC-16", "UC-07", "System", "BVA / use case (*a)", "Let the timer reach zero", "Exam submitted "
                                                                                    "automatically"],
    ["TC-17", "UC-07 / NFR-25", "Integration", "State transition", "Save an answer after submission",
     "Change refused; answers unchanged"],
    ["TC-18", "UC-08 / FR-09", "System", "BVA", "Leave the camera view for 4 s and for 6 s", "No event for 4 s; "
                                                                                             "FACE_ABSENT event for 6 s"],
    ["TC-19", "UC-08 / FR-10, FR-12", "System", "EP", "Second person in view; then show a mobile phone",
     "MULTIPLE_FACES and PROHIBITED_OBJECT events with snapshots"],
    ["TC-20", "UC-08 / FR-14", "System", "EP", "Switch tab, then minimize the window", "TAB_SWITCH and "
                                                                                       "WINDOW_BLUR events recorded"],
    ["TC-21", "UC-08 / FR-16, FR-17", "Integration", "Interface", "CV module raises an event with a snapshot",
     "Event stored with timestamp; snapshot linked in Evidence Storage"],
    ["TC-22", "UC-08 / NFR-14", "System", "Reliability", "Stop the CV service during an exam",
     "Exam continues; existing events unchanged; failure logged"],
    ["TC-23", "UC-09 / FR-18", "Integration", "EP", "Another examiner opens this exam's events",
     "403 Forbidden"],
    ["TC-24", "UC-09 / FR-19", "System", "Use case (5a)", "Give feedback 'false alarm' with a comment",
     "Verdict saved; audit log entry created"],
    ["TC-25", "UC-10 / FR-20", "System", "Use case", "Generate report after 3 submitted attempts",
     "Report shows 3 students with event counts and verdicts"],
    ["TC-26", "UC-11 / NFR-12", "System", "Security", "Student opens another student's report", "Access denied"],
    ["TC-27", "NFR-02 / NFR-21", "System", "Load", "50 simulated students save answers together",
     "95% of saves under 1 s"],
    ["TC-28", "NFR-04 / NFR-05", "System", "CV evaluation", "Run detectors on the labelled test set",
     "Precision, recall and F1 reported per detector and condition"],
]
TABLE(["ID", "Use case / Req.", "Level", "Technique", "Test steps / input", "Expected result"], TC,
      [1.3, 2.6, 1.9, 2.4, 4.4, 3.8], size=8.5)

# ------------------------------------------------------------------ 8-12
H("8. Entry and Exit Criteria", 1)
TABLE(["", "Criteria"],
      [["**Entry** (testing can start)", ["The feature is finished and builds without errors.",
                                         "The test environment and test data are ready.",
                                         "The lower test level has passed."]],
       ["**Exit** (testing is finished)", ["All planned test cases have been run.",
                                          "All Must-priority requirements pass.",
                                          "No open critical or major defects.",
                                          "Unit test branch coverage of the business logic is at least 70%.",
                                          "Supervisor accepts the acceptance test results."]],
       ["**Suspend** (pause testing)", ["A critical defect blocks most tests (for example, login is broken). "
                                       "Resume after the fix."]]],
      [4.4, 12])

H("9. Defect Management", 1)
P("Every defect is logged with: ID, title, steps to reproduce, expected and actual result, severity, screenshot, "
  "and status (Open → In progress → Fixed → Retested → Closed).")
TABLE(["Severity", "Meaning", "Example", "Fix before"],
      [["Critical", "System cannot be used or data is lost", "Answers lost after submit", "Next test cycle"],
       ["Major", "A main function does not work, no workaround", "Examiner cannot accept requests",
        "Exit of the level"],
       ["Minor", "Function works but with a problem or workaround", "Wrong message text on error", "Final release"],
       ["Trivial", "Cosmetic issue", "Button slightly misaligned", "If time allows"]],
      [2.4, 5.4, 5, 3.6])

H("10. Roles and Responsibilities", 1)
TABLE(["Role", "Responsibility"],
      [["Developers (project team)", "Write and run unit and integration tests; fix defects"],
       ["Tester (team member in tester role)", "Prepare and run system test cases; log and retest defects"],
       ["CV developer", "Provide the labelled test set and CV accuracy results"],
       ["Supervisor", "Review the test plan; take part in and sign off acceptance testing"],
       ["Volunteers (students / examiners)", "Take part in acceptance and usability testing"]],
      [5, 11.4])

H("11. Test Schedule", 1)
TABLE(["Phase", "Test activities", "When"],
      [["Development of each module", "Unit tests written with the code", "Throughout development"],
       ["Module integration", "Integration tests (API, database, mock CV)", "After each module is finished"],
       ["CV integration", "Integration with the real CV service; CV accuracy evaluation", "When the CV service is "
                                                                                         "ready"],
       ["Feature complete", "System testing (functional and non-functional), regression", "After integration"],
       ["Before final demo", "Acceptance testing with supervisor and volunteers", "Final 2 weeks"]],
      [4, 8, 4.4])

H("12. Risks and Mitigation", 1)
TABLE(["Risk", "Impact", "Mitigation"],
      [["CV service is ready late", "Monitoring cannot be tested end-to-end", "Use a mock CV service with the same "
                                                                             "API; test the real one when ready"],
       ["Not enough varied test images", "CV accuracy results are not reliable", "Collect images in different "
                                                                                 "lighting, angles and people early"],
       ["Limited time before the deadline", "Some tests are skipped", "Test Must-priority requirements first; "
                                                                      "automate regression tests"],
       ["Webcam or browser differences", "Features work on one laptop only", "Test on 3 browsers and at least 2 "
                                                                             "different laptops"],
       ["Privacy of test recordings", "Personal data exposure", "Use volunteers' consent; delete test snapshots "
                                                                "after evaluation"]],
      [4.4, 4.8, 7.2])

H("13. Test Deliverables", 1)
BUL(["This test plan",
     "Test case document (section 7, extended during development)",
     "Automated test scripts (Vitest, Supertest, Playwright, pytest)",
     "Defect log",
     "CV accuracy evaluation report (precision, recall, F1)",
     "Test summary report with results and sign-off"])

d.finish(OUT, "Automated Exam Proctoring System - Test Plan")
