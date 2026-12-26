"""Builds 'Fully Dressed Use Cases.docx' from the drawn Use Case Diagram.mdj.  Run: python make_use_cases.py"""
import os

import dochelpers as d
from dochelpers import BUL, H, KV, P, TABLE

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Fully Dressed Use Cases.docx"))
d.new_doc()
d.title_page("FULLY DRESSED USE CASES", "Based on the Use Case Diagram",
             ["Version 1.0", "Final Year Project", "December 2026"])
d.toc()

# ------------------------------------------------------------------ 1
H("1. Introduction", 1)
P("This document describes every use case in the Use Case Diagram of the Automated Exam Proctoring System in the "
  "**fully dressed** format. A fully dressed use case is the most detailed way to write a use case. It shows who "
  "uses the system, what they want, what must be true before and after, the normal steps, and what happens when "
  "something goes differently.")
P("Each use case uses the same template:")
TABLE(["Field", "Meaning"],
      [["Use case ID and name", "Unique number and a short verb-phrase name, exactly as in the diagram"],
       ["Scope / Level", "The system being described / user goal (main task) or subfunction (part of a task)"],
       ["Primary actor", "The actor who starts the use case to reach a goal"],
       ["Stakeholders and interests", "Everyone who cares about the result and what they want from it"],
       ["Preconditions", "What must already be true before the use case starts"],
       ["Trigger", "The event that starts the use case"],
       ["Main success scenario", "The normal, step-by-step path when everything goes right"],
       ["Extensions", "Other paths. '3a' means 'at step 3, if condition a happens'"],
       ["Postconditions", "What is guaranteed to be true when the use case ends successfully"],
       ["Relationships", "«include» (always runs as part of this use case) and «extend» (optional extra "
                         "behaviour)"],
       ["Special requirements", "Related quality requirements (speed, security, usability)"],
       ["Frequency", "How often the use case happens"],
       ["Related requirements", "Functional (FR) and non-functional (NFR) requirements from the Requirement "
                                "Analysis"]],
      [4.4, 12])

H("2. Actors", 1)
TABLE(["Actor", "Type", "Description"],
      [["Student", "Primary, human", "Registers, enters an Exam ID, requests to join, takes the examination and "
                                     "reviews the report"],
       ["Examiner", "Primary, human", "Registers, creates and publishes examinations, accepts or rejects join "
                                      "requests, reviews flagged events and generates reports"],
       ["Computer Vision Monitoring Module", "Secondary, system", "Analyses webcam frames and audio during the "
                                                                   "examination and reports violations"]],
      [4, 3.4, 9])

H("3. Use Case Summary", 1)
TABLE(["ID", "Use case", "Primary actor", "Relationships in the diagram", "Requirements"],
      [["UC-01", "Register", "Student, Examiner", "-", "FR-01, FR-02"],
       ["UC-02", "Create Examination", "Examiner", "«include» Add Questions, Set Time and Availability",
        "FR-03, FR-04"],
       ["UC-03", "Publish Examination", "Examiner", "«include» Generate Exam ID", "FR-03, FR-05"],
       ["UC-04", "Enter Exam ID", "Student", "«include» Verify Exam ID", "FR-06"],
       ["UC-05", "Request to Join", "Student", "-", "FR-07"],
       ["UC-06", "Accept or Reject Requests", "Examiner", "-", "FR-08"],
       ["UC-07", "Enter Exam", "Student", "«include» Display Questions, Monitor Exam Session", "FR-08, NFR-02, NFR-13"],
       ["UC-08", "Monitor Exam Session", "CV Monitoring Module", "«include» Detect Violations; Record Event "
                                                                 "Timestamp and Snapshot «extend» Detect Violations",
        "FR-09 to FR-17"],
       ["UC-09", "Review Flagged Events", "Examiner", "«include» View Snapshots; Give Feedback «extend» Review "
                                                      "Flagged Events", "FR-17 to FR-19"],
       ["UC-10", "Generate Report", "Examiner", "-", "FR-20"],
       ["UC-11", "Review Report", "Student", "-", "FR-20, NFR-12"]],
      [1.4, 3.4, 2.8, 6.2, 2.6], size=9)

# ------------------------------------------------------------------ 4 fully dressed
H("4. Fully Dressed Use Cases", 1)
STD = "Automated Exam Proctoring System"

UC = [
    ("UC-01: Register", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Student or Examiner (new user)"),
        ("Stakeholders and interests", ["**User:** wants to create an account quickly with the correct role.",
                                        "**Institution:** wants only valid, unique accounts and safely stored "
                                        "passwords."]),
        ("Preconditions", "The user is not logged in and does not have an account with this email."),
        ("Trigger", "The user opens the web app and selects Register."),
        ("Main success scenario", ["1. The user opens the registration form.",
                                   "2. The user enters name, email, password and selects a role (Student or "
                                   "Examiner).",
                                   "3. The system validates the input.",
                                   "4. The system checks that the email is not already registered.",
                                   "5. The system saves the account with a securely hashed password.",
                                   "6. The system shows a success message and opens the login page."]),
        ("Extensions", ["3a. A field is empty or invalid (for example a weak password): the system highlights the "
                        "field and shows an error message. Return to step 2.",
                        "4a. The email is already registered: the system shows 'email already in use'. Return to "
                        "step 2.",
                        "5a. The server or database is unavailable: the system shows 'please try again later'. "
                        "No account is created."]),
        ("Postconditions", "A new account exists with the selected role, and the user can log in."),
        ("Relationships", "None"),
        ("Special requirements", "Passwords are never stored in plain text (NFR-08); input is validated on the "
                                 "server (NFR-09); error messages are clear (NFR-19)."),
        ("Frequency", "Once per user"),
        ("Related requirements", "FR-01, FR-02, NFR-08, NFR-09, NFR-19"),
    ]),
    ("UC-02: Create Examination", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Examiner"),
        ("Stakeholders and interests", ["**Examiner:** wants to set up an examination with its questions, "
                                        "duration and time window.",
                                        "**Student:** wants clear questions and a fair time limit."]),
        ("Preconditions", "The examiner is logged in."),
        ("Trigger", "The examiner selects Create Examination on the dashboard."),
        ("Main success scenario", ["1. The examiner enters the examination title and instructions.",
                                   "2. The system saves the examination as a draft.",
                                   "3. The examiner adds a question with its options, correct answer and marks "
                                   "(**include: Add Questions**).",
                                   "4. The system saves the question.",
                                   "Steps 3-4 repeat for each question.",
                                   "5. The examiner sets the duration and the availability start and end time "
                                   "(**include: Set Time and Availability**).",
                                   "6. The system validates and saves the settings.",
                                   "7. The system shows the draft examination ready to publish."]),
        ("Extensions", ["1a. The title is empty: the system asks for a title.",
                        "3a. A question is incomplete (no options or no correct answer): the system shows what is "
                        "missing and does not save it.",
                        "3b. The examiner edits or deletes a question: the system updates the draft.",
                        "6a. The end time is before the start time or the duration is not positive: the system "
                        "shows an error. Return to step 5."]),
        ("Postconditions", "A draft examination with questions, duration and availability window is saved."),
        ("Relationships", "«include» Add Questions; «include» Set Time and Availability"),
        ("Special requirements", "Only examiners can create examinations (FR-02)."),
        ("Frequency", "A few times per course"),
        ("Related requirements", "FR-03, FR-04"),
    ]),
    ("UC-03: Publish Examination", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Examiner"),
        ("Stakeholders and interests", ["**Examiner:** wants a unique Exam ID to share with students.",
                                        "**Student:** wants to find the right examination."]),
        ("Preconditions", "A complete draft examination exists (UC-02)."),
        ("Trigger", "The examiner selects Publish."),
        ("Main success scenario", ["1. The examiner selects Publish for a draft examination.",
                                   "2. The system checks that the examination has at least one question and a "
                                   "valid time window.",
                                   "3. The system generates a unique Exam ID (**include: Generate Exam ID**).",
                                   "4. The system marks the examination as published.",
                                   "5. The system displays the Exam ID so the examiner can share it."]),
        ("Extensions", ["2a. The examination is incomplete: the system lists what is missing and does not publish.",
                        "3a. The generated ID already exists: the system generates a new one."]),
        ("Postconditions", "The examination is published and can be found with its unique Exam ID."),
        ("Relationships", "«include» Generate Exam ID"),
        ("Special requirements", "The Exam ID never changes after publishing."),
        ("Frequency", "Once per examination"),
        ("Related requirements", "FR-03, FR-05"),
    ]),
    ("UC-04: Enter Exam ID", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Student"),
        ("Stakeholders and interests", ["**Student:** wants to find the examination quickly.",
                                        "**Examiner:** wants only valid, available examinations to be reachable."]),
        ("Preconditions", "The student is logged in and has received an Exam ID from the examiner."),
        ("Trigger", "The student types an Exam ID on the Student Dashboard."),
        ("Main success scenario", ["1. The student enters the Exam ID.",
                                   "2. The system verifies the ID (**include: Verify Exam ID**): it exists, the "
                                   "examination is published and it is inside its availability window.",
                                   "3. The system shows the examination title, duration and time window with a "
                                   "Request to Join button."]),
        ("Extensions", ["2a. The ID does not exist: the system shows 'invalid Exam ID'. Return to step 1.",
                        "2b. The examination is not yet open or has ended: the system shows the availability "
                        "window and does not allow joining."]),
        ("Postconditions", "The student sees a valid examination and can request to join."),
        ("Relationships", "«include» Verify Exam ID"),
        ("Special requirements", "Clear error messages (NFR-19)."),
        ("Frequency", "Once per student per examination"),
        ("Related requirements", "FR-06"),
    ]),
    ("UC-05: Request to Join", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Student"),
        ("Secondary actor", "Examiner (receives the request)"),
        ("Stakeholders and interests", ["**Student:** wants permission to take the examination.",
                                        "**Examiner:** wants to control who enters the examination."]),
        ("Preconditions", "UC-04 completed with a valid Exam ID."),
        ("Trigger", "The student selects Request to Join."),
        ("Main success scenario", ["1. The student selects Request to Join.",
                                   "2. The system creates a join request with status 'pending'.",
                                   "3. The system shows the request on the examiner's dashboard.",
                                   "4. The system shows the student 'waiting for examiner approval'."]),
        ("Extensions", ["2a. The student already has a request for this examination: the system shows the current "
                        "status instead of creating a new one."]),
        ("Postconditions", "One pending join request exists for this student and examination."),
        ("Relationships", "None"),
        ("Special requirements", "-"),
        ("Frequency", "Once per student per examination"),
        ("Related requirements", "FR-07"),
    ]),
    ("UC-06: Accept or Reject Requests", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Examiner"),
        ("Secondary actor", "Student (receives the decision)"),
        ("Stakeholders and interests", ["**Examiner:** wants to let in only the right students.",
                                        "**Student:** wants a quick decision.",
                                        "**Institution:** wants decisions recorded for audit."]),
        ("Preconditions", "The examiner is logged in and has pending join requests."),
        ("Trigger", "The examiner opens the pending join requests."),
        ("Main success scenario", ["1. The examiner opens the list of pending requests for an examination.",
                                   "2. The system shows each student's name and request time.",
                                   "3. The examiner selects Accept for a request.",
                                   "4. The system updates the request to 'accepted' and records the decision in the "
                                   "audit log.",
                                   "5. The system informs the student that access is granted and enables Start Exam."]),
        ("Extensions", ["3a. The examiner selects Reject: the system updates the request to 'rejected', records it, "
                        "and tells the student. The student cannot start the examination.",
                        "1a. There are no pending requests: the system shows an empty list."]),
        ("Postconditions", "Each handled request is accepted (access granted) or rejected (access restricted)."),
        ("Relationships", "None"),
        ("Special requirements", "Only the examiner who owns the examination can decide (FR-02); decisions are "
                                 "audited (NFR-23)."),
        ("Frequency", "Once per student per examination"),
        ("Related requirements", "FR-08, NFR-23"),
    ]),
    ("UC-07: Enter Exam", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Student"),
        ("Secondary actor", "Computer Vision Monitoring Module"),
        ("Stakeholders and interests", ["**Student:** wants to answer the questions without losing work.",
                                        "**Examiner:** wants a fair, monitored examination.",
                                        "**Institution:** wants reliable records of answers and events."]),
        ("Preconditions", ["The student's join request is accepted (UC-06).",
                           "The examination is inside its availability window.",
                           "The student allows camera and microphone access."]),
        ("Trigger", "The student selects Start Exam."),
        ("Main success scenario", ["1. The system shows the exam rules and checks the camera and microphone.",
                                   "2. The student starts the examination.",
                                   "3. The system creates the exam attempt and starts monitoring (**include: "
                                   "Monitor Exam Session**, UC-08).",
                                   "4. The system displays the questions and starts the timer (**include: Display "
                                   "Questions**).",
                                   "5. The student answers a question.",
                                   "6. The system saves the answer automatically.",
                                   "Steps 5-6 repeat until the student finishes.",
                                   "7. The student selects Submit and confirms.",
                                   "8. The system saves the final answers, stops monitoring and shows a submission "
                                   "confirmation."]),
        ("Extensions", ["1a. Camera or microphone permission is denied: the system explains how to allow it and "
                        "does not start the examination.",
                        "6a. The internet connection is lost: the system keeps the answer on the device and sends "
                        "it when the connection returns.",
                        "*a. The timer reaches zero: the system submits the examination automatically (go to step 8).",
                        "*b. The browser is closed by mistake: when the student returns within the time window, the "
                        "attempt continues with the saved answers."]),
        ("Postconditions", "The attempt is submitted with all saved answers and monitoring is stopped."),
        ("Relationships", "«include» Display Questions; «include» Monitor Exam Session"),
        ("Special requirements", "Fast question loading and answer saving (NFR-02); answers survive short "
                                 "disconnections (NFR-13); timer always visible."),
        ("Frequency", "Once per student per examination"),
        ("Related requirements", "FR-08, NFR-02, NFR-13, NFR-16, NFR-18"),
    ]),
    ("UC-08: Monitor Exam Session", [
        ("Scope / Level", f"{STD} / Subfunction (included by UC-07)"),
        ("Primary actor", "Computer Vision Monitoring Module (system)"),
        ("Secondary actor", "Student (being monitored)"),
        ("Stakeholders and interests", ["**Examiner:** wants suspicious behaviour detected with evidence.",
                                        "**Student:** wants fair detection that does not interrupt the "
                                        "examination and keeps their images private."]),
        ("Preconditions", "An exam attempt is in progress (UC-07, step 3)."),
        ("Trigger", "The examination starts."),
        ("Main success scenario", ["1. The system captures webcam frames and audio at a fixed sampling interval.",
                                   "2. The CV module analyses each sample (**include: Detect Violations**) for: no "
                                   "face, multiple faces, head or gaze turned away, a prohibited object such as a "
                                   "mobile phone, and speech or noise.",
                                   "3. The system watches browser activity: tab switch, new tab, minimize or "
                                   "leaving the exam page.",
                                   "4. When a detection rule is triggered, the system creates a monitoring event and "
                                   "records its timestamp and snapshot (**extend: Record Event Timestamp and "
                                   "Snapshot**).",
                                   "5. Steps 1-4 continue until the examination is submitted."]),
        ("Extensions", ["2a. No rule is triggered: no event is created; monitoring continues.",
                        "2b. The CV module is not responding: the examination continues, the failure is logged, and "
                        "existing records are not changed.",
                        "4a. No snapshot is available (for example for audio or browser events): the event is "
                        "stored without a snapshot."]),
        ("Postconditions", "Every triggered rule is stored as an event linked to the attempt, with timestamp and "
                           "available evidence."),
        ("Relationships", "«include» Detect Violations; Record Event Timestamp and Snapshot «extend» Detect "
                          "Violations"),
        ("Special requirements", "Frames processed within the agreed time (NFR-01); no interruption of the exam "
                                 "(NFR-03); CV failure does not corrupt records (NFR-14); detections are only "
                                 "suggestions for human review (NFR-06)."),
        ("Frequency", "Continuous during every examination"),
        ("Related requirements", "FR-09 to FR-17, NFR-01, NFR-03, NFR-06, NFR-14, NFR-22"),
    ]),
    ("UC-09: Review Flagged Events", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Examiner"),
        ("Stakeholders and interests", ["**Examiner:** wants to check each flagged event quickly with its "
                                        "evidence.",
                                        "**Student:** wants a fair human decision, not an automatic penalty.",
                                        "**Institution:** wants reviewer actions recorded."]),
        ("Preconditions", "The examiner owns the examination and monitoring events exist."),
        ("Trigger", "The examiner opens the review screen of an examination."),
        ("Main success scenario", ["1. The examiner selects an examination to review.",
                                   "2. The system lists the flagged events per student with type and timestamp.",
                                   "3. The examiner opens an event.",
                                   "4. The system shows the event details and its snapshot (**include: View "
                                   "Snapshots**).",
                                   "5. The examiner decides whether to give feedback.",
                                   "Steps 3-5 repeat for each event."]),
        ("Extensions", ["5a. The examiner gives feedback (**extend: Give Feedback**): the examiner selects a verdict "
                        "(confirmed violation, false alarm or needs follow-up) and writes a comment; the system "
                        "saves it with the reviewer and time, and records it in the audit log.",
                        "2a. There are no flagged events: the system shows 'no events for this examination'.",
                        "4a. The event has no snapshot: the system shows the details only.",
                        "1a. The examiner does not own the examination: the system denies access."]),
        ("Postconditions", "Reviewed events carry the examiner's verdict; all reviewer actions are audited."),
        ("Relationships", "«include» View Snapshots; Give Feedback «extend» Review Flagged Events"),
        ("Special requirements", "Only authorized examiners see evidence (FR-18, NFR-12); events are easy to "
                                 "filter and review (NFR-20)."),
        ("Frequency", "After each examination"),
        ("Related requirements", "FR-17, FR-18, FR-19, NFR-06, NFR-12, NFR-20, NFR-23"),
    ]),
    ("UC-10: Generate Report", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Examiner"),
        ("Stakeholders and interests", ["**Examiner:** wants a clear summary of each student's attempt and "
                                        "events.",
                                        "**Institution:** wants a record for academic decisions."]),
        ("Preconditions", "At least one attempt of the examination has been submitted."),
        ("Trigger", "The examiner selects Generate Report."),
        ("Main success scenario", ["1. The examiner selects an examination and chooses Generate Report.",
                                   "2. The system collects the attempts, monitoring events and review verdicts.",
                                   "3. The system builds the monitoring report: per student, start and submit time, "
                                   "number of events by type and the verdicts.",
                                   "4. The system displays the report."]),
        ("Extensions", ["2a. No attempts were submitted: the system shows 'no data to report'.",
                        "3a. Some events are not reviewed yet: the report marks them as 'pending review'."]),
        ("Postconditions", "The monitoring report is available to the examiner."),
        ("Relationships", "None"),
        ("Special requirements", "Only authorized users can open the report (FR-20, NFR-12)."),
        ("Frequency", "Once or twice per examination"),
        ("Related requirements", "FR-20, NFR-12, NFR-20"),
    ]),
    ("UC-11: Review Report", [
        ("Scope / Level", f"{STD} / User goal"),
        ("Primary actor", "Student"),
        ("Stakeholders and interests", ["**Student:** wants to see the outcome of their own attempt.",
                                        "**Institution:** wants students to see only their own data."]),
        ("Preconditions", "The student has submitted the examination and the examiner has generated the report."),
        ("Trigger", "The student opens the report from the Student Dashboard."),
        ("Main success scenario", ["1. The student selects a completed examination.",
                                   "2. The system checks that the report belongs to this student.",
                                   "3. The system shows the student's own report: submission time, monitoring "
                                   "summary and the examiner's final verdicts."]),
        ("Extensions", ["2a. The report is not available yet: the system shows 'report not yet published'.",
                        "2b. The student tries to open another student's report: the system denies access."]),
        ("Postconditions", "The student has seen only their own report."),
        ("Relationships", "None"),
        ("Special requirements", "Privacy of other students' data and evidence (NFR-12)."),
        ("Frequency", "Once per examination"),
        ("Related requirements", "FR-20, NFR-10, NFR-12"),
    ]),
]
for title, pairs in UC:
    H(title, 2)
    num, name = title.split(": ", 1)
    KV([("Use case ID", num), ("Use case name", name)] + pairs)

d.page_break()
H("5. Included and Extending Use Cases", 1)
P("These smaller use cases appear in the diagram as «include» or «extend». They are described inside the steps "
  "of their base use case above; this table summarises them.")
TABLE(["Use case", "Type", "Base use case", "What it does"],
      [["Add Questions", "«include»", "UC-02 Create Examination", "Adds a question with options, correct answer "
                                                                  "and marks"],
       ["Set Time and Availability", "«include»", "UC-02 Create Examination", "Sets the duration and the start "
                                                                              "and end time"],
       ["Generate Exam ID", "«include»", "UC-03 Publish Examination", "Creates a unique Exam ID"],
       ["Verify Exam ID", "«include»", "UC-04 Enter Exam ID", "Checks the ID exists, is published and is "
                                                              "available"],
       ["Display Questions", "«include»", "UC-07 Enter Exam", "Shows the questions and the timer"],
       ["Monitor Exam Session", "«include»", "UC-07 Enter Exam", "Runs monitoring for the whole attempt (UC-08)"],
       ["Detect Violations", "«include»", "UC-08 Monitor Exam Session", "Checks face, multiple faces, gaze, "
                                                                        "objects, audio and browser activity"],
       ["Record Event Timestamp and Snapshot", "«extend»", "Detect Violations", "Only when a rule is triggered: "
                                                                                "stores the event with time and "
                                                                                "snapshot"],
       ["View Snapshots", "«include»", "UC-09 Review Flagged Events", "Shows the evidence image of an event"],
       ["Give Feedback", "«extend»", "UC-09 Review Flagged Events", "Optional: examiner adds a verdict and "
                                                                    "comment"]],
      [4, 2, 4.4, 6])

d.finish(OUT, "Automated Exam Proctoring System - Fully Dressed Use Cases")
