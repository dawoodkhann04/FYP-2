"""Task 1 - UML Sequence Diagram (Boundary / Control / Entity analysis objects).

Sources: Use Case Diagram.mdj, Flow Chart Diagram.mdj, Requirement Analysis.docx (FR-01..FR-20).
Run:  python sd1_sequence.py
"""
import os

from seqgen import (Diagram, Note, Ref, Section, alt, async_, build, call, loop, opt, par, reply)

S, E, UI, AC, EC, SC, PC, CV, U, EX, JR, AT, ME = (
    "S", "E", "UI", "AC", "EC", "SC", "PC", "CV", "U", "EX", "JR", "AT", "ME")

lifelines = [
    (S, "Student", "actor"),
    (E, "Examiner", "actor"),
    (UI, ":Web Interface", "boundary"),
    (AC, ":Auth Controller", "control"),
    (EC, ":Exam Controller", "control"),
    (SC, ":Exam Session Controller", "control"),
    (PC, ":Proctoring Controller", "control"),
    (CV, "«subsystem»\n:CV Monitoring Service", "box"),
    (U, ":User", "entity"),
    (EX, ":Exam", "entity"),
    (JR, ":Join Request", "entity"),
    (AT, ":Exam Attempt", "entity"),
    (ME, ":Monitoring Event", "entity"),
]

items = [
    # ------------------------------------------------------------------ 1
    Section("1. Registration and Login  (FR-01, FR-02) - same flow for Student and Examiner"),
    call(E, UI, "register(name, email, password, role)"),
    call(UI, AC, "register(userData)"),
    call(AC, AC, "validateInput(userData)"),
    call(AC, U, "findByEmail(email)"),
    reply(U, AC, "existingUser / null"),
    alt(("input invalid OR email already registered", [
        reply(AC, UI, "registrationError"),
        reply(UI, E, "display error message"),
    ]), ("valid new user", [
        call(AC, AC, "hashPassword(password)"),
        call(AC, U, "create(name, email, hash, role)"),
        reply(U, AC, "userCreated"),
        reply(AC, UI, "registrationSuccess"),
        reply(UI, E, "show success, go to login"),
    ])),
    call(E, UI, "login(email, password)"),
    call(UI, AC, "authenticate(email, password)"),
    call(AC, U, "verifyCredentials(email, password)"),
    reply(U, AC, "user(id, role) / null"),
    alt(("credentials invalid", [
        reply(AC, UI, "authError"),
        reply(UI, E, "display 'invalid credentials'"),
    ]), ("credentials valid", [
        reply(AC, UI, "sessionToken, role"),
        reply(UI, E, "show role-based dashboard"),
    ])),
    # ------------------------------------------------------------------ 2
    Section("2. Create and Publish Examination  (FR-03, FR-04, FR-05)"),
    call(E, UI, "createExam(title, instructions)"),
    call(UI, EC, "createExam(examData)"),
    call(EC, EX, "create(status = draft)"),
    reply(EX, EC, "examId"),
    reply(EC, UI, "examCreated"),
    loop("for each question", [
        call(E, UI, "addQuestion(text, options, answer, marks)"),
        call(UI, EC, "addQuestion(examId, question)"),
        call(EC, EX, "saveQuestion(question)"),
        reply(EC, UI, "questionSaved"),
    ]),
    call(E, UI, "configure(duration, startTime, endTime)"),
    call(UI, EC, "setDurationAndAvailability(examId, settings)"),
    call(EC, EX, "update(duration, availabilityWindow)"),
    call(E, UI, "publishExam(examId)"),
    call(UI, EC, "publish(examId)"),
    call(EC, EC, "generateUniqueExamID()"),
    call(EC, EX, "update(status = published, examCode)"),
    reply(EX, EC, "published"),
    reply(EC, UI, "examCode"),
    reply(UI, E, "display Exam ID to share with students"),
    # ------------------------------------------------------------------ 3
    Section("3. Exam Access - Enter Exam ID and Request to Join  (FR-06, FR-07, FR-08)"),
    Ref(S, AC, "Student Registration and Login (same as section 1)"),
    call(S, UI, "enterExamID(examCode)"),
    call(UI, EC, "verifyExamID(examCode)"),
    call(EC, EX, "findByCode(examCode)"),
    reply(EX, EC, "exam / null"),
    alt(("ID invalid OR exam not available", [
        reply(EC, UI, "invalidExamID"),
        reply(UI, S, "display error, re-enter Exam ID"),
    ]), ("ID valid", [
        reply(EC, UI, "examDetails"),
        reply(UI, S, "show exam details + 'Request to Join'"),
        call(S, UI, "requestToJoin(examId)"),
        call(UI, EC, "createJoinRequest(studentId, examId)"),
        call(EC, JR, "create(status = pending)"),
        reply(JR, EC, "requestId"),
        reply(EC, UI, "requestPending"),
        reply(UI, S, "show 'waiting for examiner approval'"),
        call(E, UI, "viewJoinRequests(examId)"),
        call(UI, EC, "getPendingRequests(examId)"),
        call(EC, JR, "findPending(examId)"),
        reply(JR, EC, "pendingRequests"),
        reply(EC, UI, "pendingRequests"),
        reply(UI, E, "display join requests"),
        call(E, UI, "decide(requestId, accept | reject)"),
        call(UI, EC, "processDecision(requestId, decision)"),
        call(EC, JR, "updateStatus(decision)"),
        alt(("rejected", [
            reply(EC, UI, "accessDenied"),
            reply(UI, S, "'request rejected', back to dashboard"),
        ]), ("accepted", [
            reply(EC, UI, "accessGranted"),
            reply(UI, S, "'access granted', enable Start Exam"),
        ])),
    ])),
    # ------------------------------------------------------------------ 4
    Section("4. Attempt Examination with Computer Vision Monitoring  (FR-09 to FR-16, NFR-13, NFR-14)"),
    call(S, UI, "startExam(examId)"),
    call(UI, SC, "startSession(examId, studentId)"),
    call(SC, JR, "checkAccepted(studentId, examId)"),
    reply(JR, SC, "accepted"),
    call(SC, AT, "create(startTime, status = in-progress)"),
    reply(AT, SC, "attemptId"),
    call(SC, PC, "startMonitoring(attemptId)"),
    async_(PC, CV, "startMonitoring(attemptId)"),
    reply(SC, UI, "questions, duration"),
    reply(UI, S, "display questions, start timer"),
    par(("answering questions", [
        loop("until submitted OR time is up", [
            call(S, UI, "selectAnswer(questionId, answer)"),
            call(UI, SC, "saveAnswer(attemptId, questionId, answer)"),
            call(SC, AT, "updateAnswer(questionId, answer)"),
            reply(SC, UI, "saved (autosave)"),
        ]),
    ]), ("webcam and microphone monitoring", [
        loop("every sampling interval", [
            async_(UI, CV, "sendFrame(webcamFrame, audioChunk)"),
            call(CV, CV, "analyze(face, faces count, gaze, object, audio)"),
            opt("detection rule triggered", [
                async_(CV, PC, "reportViolation(type, time, snapshot)"),
                call(PC, ME, "create(attemptId, type, timestamp, snapshot)"),
            ]),
        ]),
    ]), ("browser activity monitoring", [
        opt("tab switched / minimized / new tab", [
            async_(UI, PC, "reportBrowserEvent(type, timestamp)"),
            call(PC, ME, "create(attemptId, type, timestamp)"),
        ]),
    ])),
    Note(PC, CV, "If the CV service fails, the exam continues\nand saved records are not corrupted (NFR-14)"),
    alt(("student clicks Submit", [
        call(S, UI, "submitExam()"),
    ]), ("timer expires", [
        call(UI, UI, "autoSubmit()"),
    ])),
    call(UI, SC, "submit(attemptId)"),
    call(SC, AT, "finalize(answers, submittedAt, status = submitted)"),
    call(SC, PC, "stopMonitoring(attemptId)"),
    async_(PC, CV, "stopMonitoring(attemptId)"),
    call(PC, ME, "getEvents(attemptId)"),
    reply(ME, PC, "events"),
    call(PC, PC, "generateMonitoringReport(attemptId)"),
    reply(SC, UI, "submissionConfirmed"),
    reply(UI, S, "display submission confirmation"),
    # ------------------------------------------------------------------ 5
    Section("5. Review Flagged Events, Feedback and Monitoring Report  (FR-17 to FR-20, NFR-23)"),
    call(E, UI, "openReview(examId)"),
    call(UI, PC, "getFlaggedEvents(examId)"),
    call(PC, ME, "findFlagged(examId)"),
    reply(ME, PC, "events + snapshots"),
    reply(PC, UI, "flaggedEvents"),
    reply(UI, E, "display events with timestamp and snapshot"),
    loop("for each flagged event", [
        opt("examiner gives feedback", [
            call(E, UI, "giveFeedback(eventId, verdict, comment)"),
            call(UI, PC, "submitFeedback(eventId, feedback)"),
            call(PC, ME, "addReview(verdict, comment, reviewerId, time)"),
            call(PC, PC, "logReviewerAction() - audit"),
            reply(PC, UI, "feedbackSaved"),
        ]),
    ]),
    call(E, UI, "generateReport(examId)"),
    call(UI, PC, "generateReport(examId)"),
    call(PC, AT, "getSubmissions(examId)"),
    reply(AT, PC, "attempts"),
    call(PC, ME, "getReviewedEvents(examId)"),
    reply(ME, PC, "events"),
    reply(PC, UI, "monitoringReport"),
    reply(UI, E, "display monitoring report"),
]

INTRO = ("This prompt reproduces the **Sequence Diagram** of the Automated Exam Proctoring System. "
         "It uses standard UML 2.5 sequence notation with Boundary / Control / Entity analysis objects. "
         "For a 100% identical copy, open `Sequence Diagram.drawio` directly in draw.io (File → Open).")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "01 - Sequence Diagram")
    d = build(Diagram("Automated Exam Proctoring System - Sequence Diagram", lifelines, items),
              os.path.normpath(out), "Sequence Diagram", INTRO)
    print("messages:", len(d.msgs), "size:", d.width, "x", d.height)
