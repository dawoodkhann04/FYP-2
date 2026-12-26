"""System Sequence Diagram: 2 actors + the 3 tiers of the Architecture Diagram.

Lifelines: Student, Examiner, Presentation Tier, Application Tier, Data Tier
(coloured like the architecture: blue, green, yellow). The Computer Vision module and all
managers are inside the Application Tier, so their work appears as self-calls there.
Run:  python sd3_ssd_blackbox.py
"""
import os

import seqgen
from seqgen import (Diagram, Note, Section, alt, async_, build, call, loop, opt, par, reply)

seqgen.COL = 250
seqgen.BOX_W = 170
seqgen.X0 = 100

S, E, PT, AT, DT = "S", "E", "PT", "AT", "DT"
lifelines = [
    (S, "Student", "actor"),
    (E, "Examiner", "actor"),
    (PT, "«tier»\n:Presentation Tier", "box", ("#dae8fc", "#6c8ebf")),
    (AT, "«tier»\n:Application Tier", "box", ("#d5e8d4", "#82b366")),
    (DT, "«tier»\n:Data Tier", "box", ("#fff2cc", "#d6b656")),
]

items = [
    Section("1. Register and Login  (UC-01, FR-01, FR-02)"),
    call(S, PT, "register(name, email, password, role)"),
    call(PT, AT, "registerRequest(userData)"),
    call(AT, AT, "validateInput()"),
    call(AT, DT, "findUserByEmail(email)"),
    reply(DT, AT, "user / null"),
    alt(("input invalid OR email already used", [
        reply(AT, PT, "error"),
        reply(PT, S, "display error message"),
    ]), ("valid", [
        call(AT, AT, "hashPassword()"),
        call(AT, DT, "saveUser(user)"),
        reply(AT, PT, "account created"),
        reply(PT, S, "show success, go to login"),
    ])),
    call(S, PT, "login(email, password)"),
    call(PT, AT, "loginRequest(credentials)"),
    call(AT, DT, "getUser(email)"),
    reply(DT, AT, "user record"),
    call(AT, AT, "verifyPassword() + createToken(role)"),
    reply(AT, PT, "token, role"),
    reply(PT, S, "show student dashboard"),
    Note(S, AT, "The Examiner registers and logs in the same way\nand gets the examiner dashboard"),

    Section("2. Create and Publish Examination  (UC-02, UC-03, FR-03 to FR-05)"),
    call(E, PT, "createExam(title, instructions)"),
    call(PT, AT, "createExamRequest(examData)"),
    call(AT, DT, "saveExam(status = draft)"),
    reply(AT, PT, "examId"),
    loop("for each question", [
        call(E, PT, "addQuestion(text, options, answer, marks)"),
        call(PT, AT, "addQuestionRequest(examId, question)"),
        call(AT, DT, "saveQuestion(question)"),
        reply(AT, PT, "question saved"),
    ]),
    call(E, PT, "setTimeAndAvailability(duration, start, end)"),
    call(PT, AT, "updateExamRequest(settings)"),
    call(AT, DT, "updateExam(settings)"),
    call(E, PT, "publishExam(examId)"),
    call(PT, AT, "publishRequest(examId)"),
    call(AT, AT, "validateExam() + generateUniqueExamID()"),
    call(AT, DT, "updateExam(status = published, examCode)"),
    reply(AT, PT, "examCode"),
    reply(PT, E, "display Exam ID"),

    Section("3. Enter Exam ID and Request to Join  (UC-04 to UC-06, FR-06 to FR-08)"),
    call(S, PT, "enterExamID(examCode)"),
    call(PT, AT, "verifyExamIDRequest(examCode)"),
    call(AT, DT, "findExamByCode(examCode)"),
    reply(DT, AT, "exam / null"),
    call(AT, AT, "checkPublishedAndAvailable()"),
    alt(("ID invalid OR exam not available", [
        reply(AT, PT, "error"),
        reply(PT, S, "display error message"),
    ]), ("ID valid", [
        reply(AT, PT, "exam details"),
        reply(PT, S, "show exam details + Request to Join"),
        call(S, PT, "requestToJoin(examId)"),
        call(PT, AT, "joinRequest(studentId, examId)"),
        call(AT, DT, "saveJoinRequest(status = pending)"),
        reply(AT, PT, "request pending"),
        reply(PT, S, "show 'waiting for approval'"),
        call(E, PT, "viewJoinRequests(examId)"),
        call(PT, AT, "getPendingRequests(examId)"),
        call(AT, DT, "findPendingRequests(examId)"),
        reply(DT, AT, "pending requests"),
        reply(AT, PT, "pending requests"),
        reply(PT, E, "display join requests"),
        call(E, PT, "decide(requestId, accept | reject)"),
        call(PT, AT, "decisionRequest(requestId, decision)"),
        call(AT, DT, "updateJoinRequest(decision) + saveAuditLog()"),
        alt(("accepted", [
            reply(AT, PT, "access granted"),
            reply(PT, S, "enable Start Exam"),
        ]), ("rejected", [
            reply(AT, PT, "access denied"),
            reply(PT, S, "show 'request rejected'"),
        ])),
    ])),

    Section("4. Enter Exam with Monitoring  (UC-07, UC-08, FR-09 to FR-17)"),
    call(S, PT, "startExam(examId)"),
    call(PT, AT, "startSessionRequest(examId)"),
    call(AT, DT, "checkAccepted() + saveAttempt(in-progress)"),
    reply(DT, AT, "attemptId"),
    call(AT, AT, "startMonitoring(attemptId)"),
    reply(AT, PT, "questions, end time"),
    reply(PT, S, "display questions, start timer"),
    par(("answering", [
        loop("until submitted OR time is up", [
            call(S, PT, "selectAnswer(questionId, answer)"),
            call(PT, AT, "saveAnswerRequest(answer)"),
            call(AT, DT, "saveAnswer(attemptId, answer)"),
            reply(AT, PT, "saved (autosave)"),
        ]),
    ]), ("webcam and microphone (monitor capture module)", [
        loop("every sampling interval", [
            async_(PT, AT, "sendFrame(webcamFrame, audio)"),
            call(AT, AT, "detectViolations() - CV module"),
            opt("rule triggered", [
                call(AT, DT, "saveEvent(type, timestamp) + saveSnapshot()"),
            ]),
        ]),
    ]), ("browser activity", [
        opt("tab switched OR window minimized", [
            async_(PT, AT, "browserEvent(type, timestamp)"),
            call(AT, DT, "saveEvent(type, timestamp)"),
        ]),
    ])),
    alt(("student submits", [
        call(S, PT, "submitExam()"),
    ]), ("time is up", [
        call(PT, PT, "autoSubmit()"),
    ])),
    call(PT, AT, "submitRequest(attemptId)"),
    call(AT, DT, "finalizeAttempt(submitted)"),
    call(AT, AT, "stopMonitoring() + generateMonitoringReport()"),
    reply(AT, PT, "submission confirmed"),
    reply(PT, S, "display confirmation"),

    Section("5. Review Flagged Events and Reports  (UC-09 to UC-11, FR-18 to FR-20)"),
    call(E, PT, "openReview(examId)"),
    call(PT, AT, "getFlaggedEvents(examId)"),
    call(AT, AT, "authorize(examiner owns exam)"),
    call(AT, DT, "findEvents(examId) + getSnapshots()"),
    reply(DT, AT, "events + snapshots"),
    reply(AT, PT, "flagged events"),
    reply(PT, E, "display events with snapshots"),
    loop("for each flagged event", [
        opt("examiner gives feedback", [
            call(E, PT, "giveFeedback(eventId, verdict, comment)"),
            call(PT, AT, "feedbackRequest(eventId, feedback)"),
            call(AT, DT, "saveReview() + saveAuditLog()"),
            reply(AT, PT, "feedback saved"),
        ]),
    ]),
    call(E, PT, "generateReport(examId)"),
    call(PT, AT, "reportRequest(examId)"),
    call(AT, DT, "getAttempts() + getEventsAndReviews()"),
    reply(DT, AT, "report data"),
    call(AT, AT, "compileReport()"),
    reply(AT, PT, "monitoring report"),
    reply(PT, E, "display report"),
    call(S, PT, "viewReport(examId)"),
    call(PT, AT, "getOwnReport(studentId, examId)"),
    call(AT, DT, "getReport(studentId, examId)"),
    reply(DT, AT, "report"),
    reply(AT, PT, "own report"),
    reply(PT, S, "display own report"),
]

INTRO = ("This prompt reproduces the **System Sequence Diagram** of the Automated Exam Proctoring System: "
         "2 actors (Student, Examiner) and the 3 tiers of the architecture (Presentation, Application, Data), "
         "coloured like the Architecture Diagram. For an identical copy, open `System Sequence Diagram.drawio` "
         "directly in draw.io.")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03 - System Sequence Diagram (SSD)")
    d = build(Diagram("Automated Exam Proctoring System - System Sequence Diagram", lifelines, items),
              os.path.normpath(out), "System Sequence Diagram", INTRO)
    print("messages:", len(d.msgs), "size:", d.width, "x", d.height)
