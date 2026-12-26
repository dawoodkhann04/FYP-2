"""Builds 'Software Requirements Specification.docx' for the Automated Exam Proctoring System.

Sources: Requirement Analysis.docx (FR/NFR wording and IDs), Use Case Diagram.mdj, Flow Chart Diagram.mdj,
Architecture Diagram.drawio, and the two generated sequence diagrams.
Run:  python make_srs.py
"""
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Software Requirements Specification.docx")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2.3))

st = doc.styles
st["Normal"].font.name = "Calibri"
st["Normal"].font.size = Pt(11)
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st["Normal"].paragraph_format.space_after = Pt(6)
st["Normal"].paragraph_format.line_spacing = 1.15
for lvl, size in ((1, 16), (2, 13), (3, 11.5)):
    s = st[f"Heading {lvl}"]
    s.font.name, s.font.size, s.font.bold, s.font.color.rgb = "Calibri", Pt(size), True, NAVY
    s.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = s.element.rPr.rFonts
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Calibri")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    s.paragraph_format.space_before = Pt(16 if lvl == 1 else 12)
    s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True


# ------------------------------------------------------------------ helpers
def H(text, level=1):
    return doc.add_heading(text, level)


def P(text="", bold=False, italic=False, align=None, size=None, after=None):
    p = doc.add_paragraph()
    _runs(p, text, bold, italic, size)
    if align:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def _runs(p, text, bold=False, italic=False, size=None):
    """**bold** segments supported inside text."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold or (i % 2 == 1)
        r.italic = italic
        if size:
            r.font.size = Pt(size)


def BUL(items, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        _runs(p, it)
        p.paragraph_format.space_after = Pt(2)


def NUM(items):
    BUL(items, "List Number")


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def TABLE(headers, rows, widths, size=9.5, header_fill="1F3A5F"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size = True, Pt(size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, header_fill)
    repeat_header(t.rows[0])
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            lines = val if isinstance(val, list) else [val]
            for li, line in enumerate(lines):
                para = cells[i].paragraphs[0] if li == 0 else cells[i].add_paragraph()
                para.paragraph_format.space_after = Pt(1)
                _runs(para, line, size=size)
            if ri % 2 == 1:
                shade(cells[i], "EEF3F8")
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def KV(pairs, w1=4.2, w2=12.2):
    """Two-column specification table (use-case template)."""
    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, v in pairs:
        cells = t.add_row().cells
        cells[0].text = ""
        r = cells[0].paragraphs[0].add_run(k)
        r.bold, r.font.size = True, Pt(9.5)
        shade(cells[0], "DCE6F1")
        cells[1].text = ""
        lines = v if isinstance(v, list) else [v]
        for li, line in enumerate(lines):
            para = cells[1].paragraphs[0] if li == 0 else cells[1].add_paragraph()
            para.paragraph_format.space_after = Pt(1)
            _runs(para, line, size=9.5)
        cells[0].width, cells[1].width = Cm(w1), Cm(w2)
    t.columns[0].width, t.columns[1].width = Cm(w1), Cm(w2)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def field(paragraph, instr):
    r = paragraph.add_run()
    b = OxmlElement("w:fldChar")
    b.set(qn("w:fldCharType"), "begin")
    i = OxmlElement("w:instrText")
    i.set(qn("xml:space"), "preserve")
    i.text = instr
    s = OxmlElement("w:fldChar")
    s.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "Right-click and choose Update Field to build the table of contents." if "TOC" in instr else "1"
    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    for el in (b, i, s):
        r._r.append(el)
    r2 = paragraph.add_run()
    r2._r.append(t)
    r3 = paragraph.add_run()
    r3._r.append(e)


# ------------------------------------------------------------------ title page
for _ in range(5):
    P()
P("SOFTWARE REQUIREMENTS SPECIFICATION", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=24, after=6)
P("for", align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
P("Automated Exam Proctoring System", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=20, after=4)
P("A web-based examination platform with computer-vision-based monitoring", italic=True,
  align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for _ in range(4):
    P()
P("Version 1.0", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
P("Final Year Project", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
P("December 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
for _ in range(5):
    P()
KV([("Prepared by", "[Student name(s) and registration number(s)]"),
    ("Supervisor", "[Supervisor name]"),
    ("Department / Institution", "[Department, University]"),
    ("Standard followed", "IEEE Std 830-1998 / ISO/IEC/IEEE 29148:2018 (SRS structure)")], 5, 10)
page_break()

# ------------------------------------------------------------------ revision history + TOC
H("Revision History", 1)
TABLE(["Version", "Date", "Description", "Author"],
      [["0.1", "[date]", "Requirement Analysis (functional and non-functional requirements)", "[author]"],
       ["0.2", "[date]", "Use case diagram, flowchart and three-tier architecture diagram", "[author]"],
       ["1.0", "December 2026", "Complete SRS: use case specifications, interfaces, data requirements, "
                                "sequence diagrams and traceability matrix", "[author]"]],
      [2, 3, 8.4, 3])
H("Table of Contents", 1)
field(doc.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u')
page_break()

# ================================================================== 1 INTRODUCTION
H("1. Introduction", 1)
H("1.1 Purpose", 2)
P("This Software Requirements Specification (SRS) describes the functional and non-functional requirements of the "
  "**Automated Exam Proctoring System** (AEPS), release 1.0. It is the single agreed reference for the project team, "
  "the supervisor and the evaluators. It defines what the system must do, how well it must do it, and the external "
  "interfaces and constraints it must respect. Design and implementation details are covered only as far as they "
  "constrain the requirements.")
H("1.2 Document Conventions", 2)
BUL(["Requirement identifiers: **FR-xx** for functional requirements and **NFR-xx** for non-functional requirements. "
     "They are the same IDs used in the Requirement Analysis document, so the two documents trace one-to-one.",
     "Use cases are numbered **UC-xx**. Interface requirements are **UI-xx**, **HI-xx**, **SI-xx** and **CI-xx**.",
     "The word **shall** marks a mandatory requirement, **should** a desirable one and **may** an optional one.",
     "Priority uses MoSCoW: **Must** (needed for release 1.0), **Should** (important but can be deferred), "
     "**Could** (nice to have).",
     "Values marked **[TBD]** are open items that must be agreed with the supervisor. They are listed in Appendix C."])
H("1.3 Intended Audience and Reading Suggestions", 2)
TABLE(["Reader", "Most relevant sections"],
      [["Supervisor and evaluators", "1, 2, 4, 5 and the traceability matrix in section 7"],
       ["Developers (frontend and backend)", "3, 4, 6 and the sequence diagrams in Appendix A"],
       ["Computer vision developer", "2.1, 3.3 (CV interface), 4.4 and NFR-01, NFR-04 to NFR-06, NFR-14"],
       ["Testers", "4 (stimulus/response and acceptance criteria), 5 and 7"]], [6, 10.4])
H("1.4 Product Scope", 2)
P("Online examinations are hard to supervise because the examiner cannot see the student. AEPS is a web application "
  "in which examiners create and publish examinations and students take them in the browser while the system "
  "monitors the session through the webcam, the microphone and the browser.")
P("The main goals are:")
BUL(["Let examiners create examinations, add questions, set the duration and availability window, and publish them "
     "with a unique Exam ID.",
     "Control access: a student enters the Exam ID, sends a join request, and the examiner accepts or rejects it.",
     "Deliver the examination with a timer, autosave and submission.",
     "Monitor the session with computer vision (face absence, multiple faces, head/gaze direction, prohibited "
     "objects), audio detection and browser activity tracking.",
     "Record every detected event with a timestamp and snapshot evidence, and let examiners review flagged events, "
     "give feedback and generate a monitoring report."])
P("AEPS **supports** human decisions; it does not decide misconduct automatically. Every flagged event is subject "
  "to human review (NFR-06).")
P("**Out of scope for release 1.0:** automatic grading of descriptive answers, photo/selfie identity matching, "
  "an administrator role, mobile native apps, live video streaming to the examiner, and integration with external "
  "learning management systems.")

H("1.5 Definitions, Acronyms and Abbreviations", 2)
TABLE(["Term", "Definition"],
      [["AEPS", "Automated Exam Proctoring System (this product)"],
       ["Student", "A registered user who joins and attempts examinations"],
       ["Examiner", "A registered user who creates, publishes and supervises examinations and reviews flagged "
                    "events. The examiner also acts as the reviewer."],
       ["Exam ID", "Unique code the system generates when an examination is published; students use it to find "
                   "the examination"],
       ["Join request", "A student's request to take a specific examination; it stays pending until the examiner "
                        "accepts or rejects it"],
       ["Exam attempt / session", "One student's sitting of one examination, from start to submission"],
       ["Monitoring event", "A record created when a detection rule is triggered (for example, face not visible)"],
       ["Flagged event", "A monitoring event shown to the examiner for review"],
       ["Evidence / snapshot", "Webcam image captured at the moment a monitoring event was triggered"],
       ["CV", "Computer Vision"],
       ["Detection rule", "Condition (type, threshold, duration) that turns a CV or browser observation into a "
                          "monitoring event"],
       ["JWT", "JSON Web Token, used to authenticate API requests"],
       ["REST", "Representational State Transfer; style of the HTTP/JSON API"],
       ["SRS / FR / NFR", "Software Requirements Specification / Functional Requirement / Non-Functional Requirement"],
       ["TBD", "To Be Determined"]], [4.2, 12.2])
H("1.6 References", 2)
NUM(["Requirement Analysis, Automated Exam Proctoring System (FR-01 to FR-20, NFR-01 to NFR-27).",
     "Use Case Diagram, Automated Exam Proctoring System (StarUML, Use Case Diagram.mdj).",
     "Flow Chart Diagram, Automated Exam Proctoring System (StarUML, Flow Chart Diagram.mdj).",
     "Three-Layered Software Architecture Diagram (draw.io, Architecture Diagram.drawio).",
     "Sequence Diagram and System Sequence Diagram (draw.io; see Appendix A).",
     "IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications.",
     "ISO/IEC/IEEE 29148:2018, Systems and software engineering - Life cycle processes - Requirements engineering.",
     "OWASP Top 10 (2021), Open Web Application Security Project."])
H("1.7 Overview of this Document", 2)
P("Section 2 describes the product as a whole. Section 3 specifies the external interfaces. Section 4 lists the "
  "functional requirements by module, with use case specifications. Section 5 gives the non-functional "
  "requirements. Section 6 states the data requirements. Section 7 traces every requirement to use cases, "
  "architecture components and diagrams. The appendices list the analysis models, the monitoring event catalogue "
  "and the open issues.")

# ================================================================== 2 OVERALL DESCRIPTION
H("2. Overall Description", 1)
H("2.1 Product Perspective", 2)
P("AEPS is a new, self-contained product. It follows a **three-tier layered architecture** with a separate "
  "computer vision subsystem:")
TABLE(["Tier / subsystem", "Components", "Responsibility"],
      [["Presentation tier (browser)",
        ["Authentication UI (register, login)", "Student Dashboard UI (available examinations)",
         "Exam Access UI (enter Exam ID, request to join)", "Exam Interface UI (questions, timer, submit)",
         "Examiner Dashboard UI (join request decisions)", "Exam Setup UI (create, questions, time, publish)",
         "Review and Report UI (flagged events, report, feedback)", "Monitor Capture Module"],
        "Interaction with students and examiners; capture of webcam frames, audio and browser activity"],
       ["Application tier - controller layer", "Application Controller",
        "Single entry point for all API requests; input validation; calls the authorization check"],
       ["Application tier - business logic layer",
        ["Authentication and Authorization Manager", "Examination Manager", "Exam Access Manager",
         "Exam Session Manager", "Monitoring Event Manager", "Review and Feedback Manager", "Report Generator",
         "Audit Logger"], "Business rules of each module"],
       ["Application tier - data access layer",
        ["User Data Access", "Exam Data Access", "Exam Enrollment and Answer Data Access",
         "Event, Review and Audit Data Access", "Evidence File Access"],
        "Reading and writing persistent data; hides the storage technology from the business logic"],
       ["Computer Vision Monitoring Module (subsystem)", "Face, gaze, object and audio detectors",
        "Analyses sampled frames and audio; raises monitoring events to the Monitoring Event Manager. Started and "
        "stopped by the Exam Session Manager."],
       ["Data tier", ["Examination Database", "Evidence Storage"],
        "Persistent records (users, examinations, attempts, events, reviews, audit logs) and evidence files"]],
      [4.2, 6.4, 5.8])
P("The architecture places security (NFR-07 to NFR-09) at the controller and data access layers, and isolates the "
  "CV subsystem so that a CV failure cannot corrupt stored records (NFR-13, NFR-14).")

H("2.2 Product Functions", 2)
P("The functions are grouped into five modules, matching the Requirement Analysis:")
TABLE(["Module", "Main functions", "Requirements"],
      [["1. User Authentication and Management", "Register, login/logout, role-based access", "FR-01, FR-02"],
       ["2. Examination Management", "Create examination, add questions, set duration and availability, publish, "
                                     "generate unique Exam ID", "FR-03 to FR-05"],
       ["3. Identity Verification and Exam Access", "Enter and check Exam ID, request to join, examiner accepts or "
                                                    "rejects", "FR-06 to FR-08"],
       ["4. Computer Vision Monitoring", "Face absence, multiple faces, head/gaze direction, prohibited objects, "
                                         "audio, browser activity, monitoring event creation", "FR-09 to FR-15"],
       ["5. Violation Management and Reporting", "Record events with timestamp, attach snapshots, review, "
                                                 "feedback, monitoring report", "FR-16 to FR-20"]],
      [4.8, 8.4, 3.2])
P("The overall workflow (from the flowchart) is: the user opens the web app and registers; the system identifies "
  "the role. The **examiner** creates an examination, adds questions, configures duration and availability, and "
  "publishes it. The **student** enters the Exam ID; if it is valid, the student requests to join; if the "
  "examiner authorizes the request, access is granted and the examination starts with the timer and questions "
  "while monitoring services run. The student continues until the examination is completed and submits it. The "
  "system generates the monitoring report and the reviewer gives feedback on flagged events.")

H("2.3 User Classes and Characteristics", 2)
TABLE(["User class", "Description", "Technical skill", "Main use cases"],
      [["Student", "Registers, joins examinations with an Exam ID and attempts them under monitoring. "
                   "Largest user group.", "Basic computer and browser use", "UC-01, UC-02, UC-05, UC-06, UC-08"],
       ["Examiner (also Reviewer)", "Registers, creates and publishes examinations, decides join requests, "
                                    "reviews flagged events, gives feedback and generates reports.",
        "Moderate; familiar with online teaching tools", "UC-01 to UC-04, UC-07, UC-10, UC-11"],
       ["Computer Vision Monitoring Module (secondary system actor)", "Automated subsystem that analyses the "
                                                                     "session and raises events.", "-", "UC-09"]],
      [3.6, 6.4, 3.2, 3.2])
P("There is no administrator role in release 1.0; examiners self-register.")

H("2.4 Operating Environment", 2)
TABLE(["Item", "Requirement"],
      [["Client", "Desktop or laptop computer with a webcam and microphone; latest two versions of Google Chrome, "
                  "Microsoft Edge or Mozilla Firefox; JavaScript enabled; camera and microphone permission granted"],
       ["Network", "Stable broadband connection; recommended minimum 2 Mbps upload during an examination [TBD]"],
       ["Frontend", "React with TypeScript (single-page application, built with Vite)"],
       ["Backend", "Node.js with Express and TypeScript, exposing a REST/JSON API"],
       ["Database", "MongoDB (Examination Database)"],
       ["Evidence storage", "File/object storage for snapshot images, referenced from the database"],
       ["CV service", "Separate Python service hosting the computer vision models, reached over HTTP"],
       ["Server OS", "Any OS that runs Node.js LTS, MongoDB and Python 3 (development on Windows and macOS)"]],
      [3.6, 12.8])

H("2.5 Design and Implementation Constraints", 2)
BUL(["**C-01** The system shall be a web application; students shall not need to install software.",
     "**C-02** The three-tier architecture of section 2.1 shall be followed; the presentation tier shall never "
     "access the database directly.",
     "**C-03** The CV subsystem is developed separately and shall be integrated only through the API contract "
     "in section 3.3; the rest of the system shall keep working when it is unavailable.",
     "**C-04** Exam access shall use Exam ID + join request + examiner decision. Photo/selfie comparison is not "
     "part of release 1.0.",
     "**C-05** Webcam and microphone use requires explicit browser permission and HTTPS in production.",
     "**C-06** Personal data and evidence shall be handled according to the institution's data protection policy "
     "and the retention policy of NFR-11.",
     "**C-07** Project time and budget are limited to the final year; free and open-source tools are preferred."])

H("2.6 User Documentation", 2)
BUL(["Student quick guide: registration, joining with an Exam ID, camera/microphone permission, exam rules.",
     "Examiner guide: creating and publishing examinations, handling join requests, reviewing flagged events.",
     "On-screen instructions for webcam permission and exam start (NFR-18).",
     "Deployment and backup/recovery guide for the technical maintainer (NFR-26, NFR-27)."])

H("2.7 Assumptions and Dependencies", 2)
BUL(["**A-01** Each student uses their own computer with a working webcam and microphone during the examination.",
     "**A-02** Examiners share the Exam ID with their students through their own channel (class group, email).",
     "**A-03** The examiner is online to accept join requests before the examination starts.",
     "**A-04** Lighting and camera position are adequate for face detection; instructions are shown to the student.",
     "**D-01** The CV models (face, gaze, object, audio) and their accuracy depend on the CV developer and the "
     "evaluation dataset (NFR-04, NFR-05).",
     "**D-02** Browser activity detection depends on browser events (visibility change, focus/blur); a browser "
     "cannot report activity outside itself.",
     "**D-03** Availability depends on the hosting provider chosen for deployment."])

# ================================================================== 3 EXTERNAL INTERFACES
H("3. External Interface Requirements", 1)
H("3.1 User Interfaces", 2)
TABLE(["ID", "Screen (architecture component)", "Users", "Content and behaviour"],
      [["UI-01", "Authentication UI", "All", "Register (name, email, password, role) and login forms; field-level "
                                             "validation messages; logout"],
       ["UI-02", "Student Dashboard UI", "Student", "Joined and available examinations, request status (pending, "
                                                    "accepted, rejected), entry to Exam Access UI"],
       ["UI-03", "Exam Access UI", "Student", "Exam ID field, exam details after a valid ID, Request to Join "
                                              "button, waiting/accepted/rejected status"],
       ["UI-04", "Exam Interface UI", "Student", "Webcam permission check, questions with navigation, visible "
                                                 "countdown timer, autosave indicator, Submit button with "
                                                 "confirmation, connection warning"],
       ["UI-05", "Examiner Dashboard UI", "Examiner", "Own examinations and their status, pending join requests "
                                                      "with Accept / Reject buttons"],
       ["UI-06", "Exam Setup UI", "Examiner", "Create examination, add/edit/delete questions, duration, start and "
                                              "end time, Publish button, generated Exam ID with copy button"],
       ["UI-07", "Review and Report UI", "Examiner", "Flagged events per student with type, timestamp, confidence "
                                                     "and snapshot; feedback form (verdict and comment); monitoring "
                                                     "report view"]],
      [1.4, 3.8, 2.0, 9.2])
P("General UI rules: consistent navigation and layout for both roles (NFR-17); clear, non-technical error "
  "messages with a recovery hint (NFR-19); responsive layout for screens of 1280 x 720 or larger; the exam timer "
  "and monitoring status shall always be visible during an attempt.")

H("3.2 Hardware Interfaces", 2)
BUL(["**HI-01** Webcam: accessed through the browser MediaDevices API; minimum 640 x 480 resolution.",
     "**HI-02** Microphone: accessed through the browser MediaDevices API for audio detection.",
     "**HI-03** No special server hardware is required; the CV service may use a GPU if available."])

H("3.3 Software Interfaces", 2)
TABLE(["ID", "Interface", "Description"],
      [["SI-01", "Examination Database (MongoDB)", "Accessed only through the data access layer; stores users, "
                                                   "examinations, join requests, attempts, events, reviews and "
                                                   "audit logs"],
       ["SI-02", "Evidence Storage", "Accessed only through Evidence File Access; stores snapshot files; the "
                                     "database keeps a reference (evidenceRef) to each file"],
       ["SI-03", "CV Monitoring Module API",
        ["Control (from Exam Session Manager): startMonitoring(attemptId), stopMonitoring(attemptId).",
         "Input (from Monitor Capture Module): sampled webcam frame and audio chunk with attemptId and capture time.",
         "Output (to Monitoring Event Manager): event {attemptId, type, timestamp, confidence, snapshot}.",
         "Calls are asynchronous; a timeout or error shall not block the examination (NFR-14)."]],
       ["SI-04", "Browser APIs", "MediaDevices (camera, microphone), Page Visibility and window focus/blur events "
                                 "(browser activity, FR-14), localStorage/IndexedDB (temporary answer queue, NFR-13)"]],
      [1.4, 4.2, 10.8])

H("3.4 Communication Interfaces", 2)
BUL(["**CI-01** Browser to backend: HTTPS, REST API with JSON bodies.",
     "**CI-02** Authentication: a signed JWT in the Authorization: Bearer header of every protected request.",
     "**CI-03** Backend and Monitor Capture Module to CV service: HTTP(S) with JSON or multipart image payloads.",
     "**CI-04** All timestamps are exchanged in ISO 8601 UTC format (NFR-24)."])

# ================================================================== 4 FUNCTIONAL REQUIREMENTS
H("4. System Features (Functional Requirements)", 1)
P("Each module lists its description, stimulus/response sequences and the functional requirements. The FR wording "
  "follows the Requirement Analysis; acceptance criteria were added so that each requirement can be tested.")


def FR_TABLE(rows):
    TABLE(["ID", "Requirement", "Priority", "Acceptance criteria"], rows, [1.5, 6.6, 1.7, 6.6], size=9)


H("4.1 Module 1 - User Authentication and Management", 2)
P("**Description and priority:** Users create an account and sign in; the system gives each role access only to "
  "its own functions. Priority: High.")
P("**Stimulus/response:** user submits the registration form → system validates input, checks the email is unique, "
  "stores the user with a hashed password → success or error message. User submits login → system verifies "
  "credentials → issues a session token and opens the role-based dashboard.")
FR_TABLE([
    ["FR-01", "The system shall allow the user to register using authorized credentials.", "Must",
     "Registration with valid name, unique email, password meeting the policy and a role succeeds; a duplicate "
     "email or invalid input shows an error message and creates no account."],
    ["FR-02", "The system shall provide role-based access for students and examiners.", "Must",
     "After login each user sees only their role's dashboard; a student calling an examiner API receives "
     "403 Forbidden; unauthenticated requests receive 401."],
])
H("4.2 Module 2 - Examination Management", 2)
P("**Description and priority:** Examiners prepare and publish examinations. Priority: High.")
P("**Stimulus/response:** examiner creates an examination → draft saved. Examiner adds questions and sets duration "
  "and availability → draft updated. Examiner publishes → system validates the examination, generates a unique "
  "Exam ID, marks it published and shows the ID.")
FR_TABLE([
    ["FR-03", "The system shall allow examiners to create and publish examinations.", "Must",
     "An examiner can create a draft and publish it; a published examination becomes reachable by its Exam ID; "
     "an examination without questions or without a valid availability window cannot be published."],
    ["FR-04", "The system shall allow examiners to add questions, configure the exam duration and define the exam "
              "availability.", "Must",
     "Questions can be added, edited and deleted while in draft; duration (minutes) and start/end time are saved; "
     "end time must be after start time."],
    ["FR-05", "The system shall generate a unique ID for each examination.", "Must",
     "On publishing, an Exam ID is generated that is not used by any other examination; it is shown to the "
     "examiner and does not change afterwards."],
])
H("4.3 Module 3 - Identity Verification and Exam Access", 2)
P("**Description and priority:** Only students approved by the examiner can enter an examination. Priority: High.")
P("**Stimulus/response:** student enters an Exam ID → system checks it (exists, published, inside availability "
  "window). Invalid → error, student may re-enter. Valid → exam details and Request to Join. Student requests → "
  "pending request is shown to the examiner. Examiner accepts → student can start; rejects → student is told and "
  "returns to the dashboard.")
FR_TABLE([
    ["FR-06", "The system shall check the Exam ID entered by the student.", "Must",
     "A wrong, unpublished or expired Exam ID shows a clear error; a valid one shows the examination title, "
     "duration and window."],
    ["FR-07", "The system shall forward join requests from authorized students to the examiner.", "Must",
     "A logged-in student can send one join request per examination; it appears as pending on the examiner "
     "dashboard; duplicates are not created."],
    ["FR-08", "The system shall process the examiner's decision (accept or reject) and either permit the student "
              "to take the examination or restrict the student from it.", "Must",
     "Accepted students can start the attempt; rejected students cannot start it (also checked at the API); the "
     "decision is shown to the student and recorded in the audit log."],
])
H("4.4 Module 4 - Computer Vision Monitoring", 2)
P("**Description and priority:** While an attempt is in progress the system analyses webcam frames, audio and "
  "browser activity, and creates monitoring events when a detection rule is triggered. Priority: High.")
P("**Stimulus/response:** attempt starts → Exam Session Manager starts monitoring; the Monitor Capture Module sends "
  "sampled frames and audio to the CV module. A rule is triggered → CV module raises an event with a snapshot → "
  "Monitoring Event Manager stores it. A browser event (tab switch, minimize) → event stored. Attempt ends → "
  "monitoring stops.")
FR_TABLE([
    ["FR-09", "The system shall analyse webcam frames to detect the absence of a face.", "Must",
     "No face for longer than the rule duration [TBD, e.g. 5 s] creates a FACE_ABSENT event."],
    ["FR-10", "The system shall detect when multiple faces appear in the frame.", "Must",
     "Two or more faces create a MULTIPLE_FACES event."],
    ["FR-11", "The system shall detect head or gaze direction according to the defined rules.", "Should",
     "Looking away beyond the angle/duration threshold [TBD] creates a GAZE_AWAY event."],
    ["FR-12", "The system shall detect prohibited objects, such as a mobile phone, in the frame.", "Should",
     "A detected prohibited object above the confidence threshold creates a PROHIBITED_OBJECT event."],
    ["FR-13", "The system shall detect audio through the microphone according to the defined rules.", "Should",
     "Speech or noise above the level/duration threshold [TBD] creates an AUDIO_DETECTED event."],
    ["FR-14", "The system shall monitor browser-level activity such as a new tab being opened or closed and the "
              "window being minimized or restored.", "Must",
     "Tab switch, leaving the exam page, minimizing or losing focus creates a browser event with its type."],
    ["FR-15", "The system shall create a monitoring event when a detection rule is triggered.", "Must",
     "Each triggered rule produces exactly one event linked to the attempt; repeated detections of the same "
     "ongoing condition are merged according to the cool-down rule [TBD]."],
])
H("4.5 Module 5 - Violation Management and Reporting", 2)
P("**Description and priority:** Events are stored with evidence, reviewed by authorized examiners and summarized "
  "in a monitoring report. Priority: High.")
P("**Stimulus/response:** event raised → stored with timestamp and snapshot. Examiner opens the review screen → "
  "flagged events with snapshots are listed. Examiner gives feedback → review saved and action logged. Examiner "
  "requests the report → system compiles attempts, events and reviews into a report.")
FR_TABLE([
    ["FR-16", "The system shall record detected events with a timestamp and relevant event details.", "Must",
     "Each stored event has attempt, student, examination, type, timestamp (UTC), confidence and source "
     "(CV or browser)."],
    ["FR-17", "The system shall associate available snapshot evidence with the corresponding triggered event.",
     "Must", "Where a snapshot exists it is stored in Evidence Storage and linked to exactly one event; opening "
             "the event shows its snapshot."],
    ["FR-18", "The system shall allow only authorized examiners to review detected or flagged events.", "Must",
     "Only the examiner who owns the examination can list its events; others receive 403."],
    ["FR-19", "The system shall allow authorized reviewers to give feedback on flagged events.", "Must",
     "The reviewer can record a verdict (confirmed violation / false alarm / needs follow-up) and a comment; "
     "the reviewer and time are saved and audited."],
    ["FR-20", "The system shall generate the exam monitoring report for authorized users.", "Must",
     "The report lists, per student, attempt times, number of events by type, the events with timestamps and "
     "the reviewers' verdicts; only authorized users can open it."],
])

H("4.6 Use Case Specifications", 2)
P("The use cases below come from the use case diagram. The actors are Student and Examiner; the Computer Vision "
  "Monitoring Module is a secondary system actor.")
UCS = [
    ("UC-01 Register", [
        ("Actors", "Student, Examiner"), ("Related requirements", "FR-01, FR-02, NFR-08, NFR-09"),
        ("Description", "A new user creates an account and selects a role."),
        ("Pre-conditions", "The user is not logged in and has no account with this email."),
        ("Main flow", ["1. User opens the web app and chooses Register.",
                       "2. User enters name, email, password and role.",
                       "3. System validates the input and checks the email is not already registered.",
                       "4. System stores the user with a hashed password.",
                       "5. System shows a success message and the login page."]),
        ("Alternative flows", ["3a. Input invalid or email already registered: the system displays an error "
                               "message and returns to step 2."]),
        ("Post-conditions", "A user account with the selected role exists."),
    ]),
    ("UC-02 Login / Logout", [
        ("Actors", "Student, Examiner"), ("Related requirements", "FR-02, NFR-08"),
        ("Pre-conditions", "The user has an account."),
        ("Main flow", ["1. User enters email and password.", "2. System verifies the credentials.",
                       "3. System issues a session token and identifies the role.",
                       "4. System shows the Student or Examiner dashboard.",
                       "5. On Logout the system invalidates the session."]),
        ("Alternative flows", ["2a. Invalid credentials: the system shows 'invalid credentials' and stays on the "
                               "login page."]),
        ("Post-conditions", "The user is authenticated with role-based access, or logged out."),
    ]),
    ("UC-03 Create Examination (includes Add Questions, Set Time and Availability)", [
        ("Actor", "Examiner"), ("Related requirements", "FR-03, FR-04"),
        ("Pre-conditions", "Examiner is logged in."),
        ("Main flow", ["1. Examiner chooses Create Examination and enters title and instructions.",
                       "2. System saves a draft examination.",
                       "3. Examiner adds questions (repeated for each question).",
                       "4. Examiner sets the duration and the availability start and end time.",
                       "5. System validates and saves the settings."]),
        ("Alternative flows", ["5a. Invalid settings (for example end before start): the system shows an error "
                               "and keeps the draft."]),
        ("Post-conditions", "A draft examination with questions and settings exists."),
    ]),
    ("UC-04 Publish Examination (includes Generate Exam ID)", [
        ("Actor", "Examiner"), ("Related requirements", "FR-03, FR-05"),
        ("Pre-conditions", "A complete draft examination exists."),
        ("Main flow", ["1. Examiner chooses Publish.", "2. System validates the examination.",
                       "3. System generates a unique Exam ID and marks the examination as published.",
                       "4. System displays the Exam ID for the examiner to share."]),
        ("Alternative flows", ["2a. Examination incomplete: the system lists what is missing and does not "
                               "publish."]),
        ("Post-conditions", "The examination is published and reachable by its Exam ID."),
    ]),
    ("UC-05 Enter Exam ID (includes Verify Exam ID)", [
        ("Actor", "Student"), ("Related requirements", "FR-06"),
        ("Pre-conditions", "Student is logged in and has received an Exam ID."),
        ("Main flow", ["1. Student enters the Exam ID.",
                       "2. System verifies that the examination exists, is published and is available.",
                       "3. System shows the examination details and the Request to Join option."]),
        ("Alternative flows", ["2a. Invalid ID or examination not available: error message; student may "
                               "re-enter the ID."]),
        ("Post-conditions", "Student sees a valid examination."),
    ]),
    ("UC-06 Request to Join", [
        ("Actor", "Student"), ("Related requirements", "FR-07"),
        ("Pre-conditions", "UC-05 completed with a valid Exam ID."),
        ("Main flow", ["1. Student selects Request to Join.", "2. System creates a pending join request.",
                       "3. System shows 'waiting for examiner approval' and notifies the examiner dashboard."]),
        ("Alternative flows", ["2a. A request already exists: the system shows its current status."]),
        ("Post-conditions", "A pending join request exists."),
    ]),
    ("UC-07 Accept or Reject Requests", [
        ("Actor", "Examiner"), ("Related requirements", "FR-08, NFR-23"),
        ("Pre-conditions", "Pending join requests exist for the examiner's examination."),
        ("Main flow", ["1. Examiner opens the pending requests.", "2. Examiner accepts or rejects a request.",
                       "3. System updates the request, records the decision in the audit log and informs the "
                       "student."]),
        ("Alternative flows", ["2a. Rejected: the student cannot start the examination and returns to the "
                               "dashboard."]),
        ("Post-conditions", "The request is accepted (access granted) or rejected (access restricted)."),
    ]),
    ("UC-08 Enter Exam and Attempt (Display Questions, Submit)", [
        ("Actor", "Student"), ("Related requirements", "FR-08, NFR-02, NFR-13, NFR-16, NFR-18"),
        ("Pre-conditions", "Join request accepted; the examination is inside its availability window; camera "
                           "and microphone permission granted."),
        ("Main flow", ["1. Student starts the examination.",
                       "2. System checks access, creates the attempt and starts monitoring (UC-09).",
                       "3. System displays the questions and starts the timer.",
                       "4. Student answers; the system autosaves each answer.",
                       "5. Student submits; the system finalizes the attempt, stops monitoring and confirms."]),
        ("Alternative flows", ["4a. Connection lost: answers are queued locally and resent when the connection "
                               "returns.", "5a. Timer expires: the system submits automatically."]),
        ("Post-conditions", "The attempt is submitted with all saved answers; monitoring is stopped."),
    ]),
    ("UC-09 Monitor Exam Session (includes Detect Violations; extended by Record Event Timestamp and Snapshot)", [
        ("Actors", "Computer Vision Monitoring Module (system), Student (monitored)"),
        ("Related requirements", "FR-09 to FR-17, NFR-01, NFR-03, NFR-14, NFR-22"),
        ("Pre-conditions", "An attempt is in progress."),
        ("Main flow", ["1. The Monitor Capture Module samples webcam frames and audio at the sampling interval "
                       "[TBD].",
                       "2. The CV module detects face absence, multiple faces, gaze direction, prohibited objects "
                       "and audio.",
                       "3. The browser reports tab and window activity.",
                       "4. When a rule is triggered, a monitoring event is created with timestamp and snapshot."]),
        ("Alternative flows", ["2a. CV module unavailable: the examination continues, the failure is logged and "
                               "existing records are kept intact."]),
        ("Post-conditions", "All triggered events are stored and linked to the attempt."),
    ]),
    ("UC-10 Review Flagged Events (includes View Snapshots; extended by Give Feedback)", [
        ("Actor", "Examiner (reviewer)"), ("Related requirements", "FR-17, FR-18, FR-19, NFR-06, NFR-12, NFR-23"),
        ("Pre-conditions", "Examiner owns the examination; events exist."),
        ("Main flow", ["1. Examiner opens the review screen for an examination.",
                       "2. System lists flagged events with timestamps and snapshots.",
                       "3. Examiner inspects an event and its snapshot.",
                       "4. Optionally, examiner gives feedback (verdict and comment).",
                       "5. System saves the review and records the action in the audit log."]),
        ("Post-conditions", "Reviewed events carry the reviewer's verdict."),
    ]),
    ("UC-11 Generate and Review Monitoring Report", [
        ("Actor", "Examiner"), ("Related requirements", "FR-20, NFR-20"),
        ("Pre-conditions", "At least one attempt has been submitted."),
        ("Main flow", ["1. Examiner requests the monitoring report.",
                       "2. System compiles attempts, events and review verdicts.",
                       "3. System displays the report."]),
        ("Post-conditions", "The report is available to the authorized examiner."),
    ]),
]
for title, pairs in UCS:
    H(title, 3)
    KV(pairs)

# ================================================================== 5 NFR
H("5. Non-Functional Requirements", 1)
P("The wording follows the Requirement Analysis. Where it refers to an agreed limit, a **proposed target** is "
  "given so the requirement can be verified; proposed values are marked [TBD] until confirmed.")


def NFR_TABLE(rows):
    TABLE(["ID", "Requirement", "Measure / verification"], rows, [1.6, 8.4, 6.4], size=9)


H("5.1 Performance Requirements", 2)
NFR_TABLE([
    ["NFR-01", "The system shall process sampled webcam frames within the agreed response time limit under the "
               "test workload.", "Proposed: 95% of frames analysed within 2 s [TBD]; load test with the planned "
                                 "number of concurrent students."],
    ["NFR-02", "The system shall display questions and save student answers without unnecessary delay.",
     "Proposed: question load < 2 s, answer save < 1 s for 95% of requests [TBD]."],
    ["NFR-03", "The system shall record and display detected events without interrupting the exam.",
     "Event recording is asynchronous; no UI freeze during a test attempt."],
])
H("5.2 Computer Vision Accuracy Requirements", 2)
NFR_TABLE([
    ["NFR-04", "Each computer vision module shall be evaluated with appropriate metrics, including precision, "
               "recall and F1 score where applicable.", "Evaluation report per detector on a labelled test set."],
    ["NFR-05", "The system shall be evaluated under the different lighting conditions, camera angles and student "
               "appearances represented in the test dataset.", "Results reported per condition."],
    ["NFR-06", "Detections shall be subject to human review.", "No automatic penalty; every event is reviewable "
                                                               "(FR-18, FR-19)."],
])
H("5.3 Security Requirements", 2)
NFR_TABLE([
    ["NFR-07", "The system shall protect examination records and evidence against unauthorized access.",
     "Every protected API checks token and role/ownership; security tests for horizontal and vertical "
     "privilege escalation."],
    ["NFR-08", "The system shall securely manage passwords, authentication sessions and access credentials.",
     "Passwords hashed with bcrypt (or equivalent); signed tokens with expiry; tokens invalidated on logout "
     "or password change; HTTPS in production."],
    ["NFR-09", "The system shall validate user input and protect against common web vulnerabilities.",
     "Server-side validation of every request; protection against OWASP Top 10 risks (injection, XSS, broken "
     "access control)."],
])
H("5.4 Privacy Requirements", 2)
NFR_TABLE([
    ["NFR-10", "The system shall collect only the student data necessary for examination and monitoring purposes.",
     "Data inventory in section 6 contains no unnecessary personal fields."],
    ["NFR-11", "The system shall follow a defined retention policy for examination evidence and securely delete "
               "it when retention is no longer needed.", "Proposed retention: evidence deleted 90 days after the "
                                                         "result is final [TBD]; deletion job tested."],
    ["NFR-12", "Access to student photographs, webcam snapshots and evidence reports shall be restricted to "
               "authorized users.", "Evidence files served only through authorized API calls, never by public "
                                    "URL."],
])
H("5.5 Reliability and Availability Requirements", 2)
NFR_TABLE([
    ["NFR-13", "The system shall preserve submitted answers when a temporary internet interruption occurs, "
               "subject to the defined recovery mechanism.", "Answers queued locally and resent; test by "
                                                             "disconnecting during an attempt."],
    ["NFR-14", "The system shall handle a computer vision service failure without corrupting existing monitoring "
               "records.", "Test with the CV service stopped mid-exam: exam continues, records intact."],
    ["NFR-15", "The deployed system shall meet an agreed availability target during scheduled examination "
               "periods.", "Proposed: 99% availability during exam windows [TBD]."],
    ["NFR-16", "The system shall maintain the consistency and integrity of examination submissions and "
               "monitoring records.", "One submitted attempt per student per exam; no partial writes."],
])
H("5.6 Usability Requirements", 2)
NFR_TABLE([
    ["NFR-17", "The user interface shall provide clear and understandable navigation for students and "
               "examiners.", "Usability test: new users complete main tasks without help."],
    ["NFR-18", "The system shall provide clear instructions for webcam permission, identity verification and "
               "exam initiation.", "Instructions shown before every attempt."],
    ["NFR-19", "The system shall display understandable error messages and recovery instructions when "
               "examination-related failures occur.", "No raw technical errors shown to users."],
    ["NFR-20", "The examiner dashboard shall present monitoring events and associated evidence in a format that "
               "supports efficient review.", "Events filterable by student and type, with snapshot preview."],
])
H("5.7 Scalability Requirements", 2)
NFR_TABLE([
    ["NFR-21", "The system shall support an increasing number of examination records and monitoring events "
               "without unacceptable degradation in performance.", "Indexed queries; NFR-02 targets still met "
                                                                  "with 10x test data [TBD]."],
])
H("5.8 Auditability and Data Integrity Requirements", 2)
NFR_TABLE([
    ["NFR-22", "The system shall preserve the association between each monitoring event, its examination session "
               "and its timestamp.", "Every event references its attempt; checked by tests."],
    ["NFR-23", "The system shall record relevant reviewer actions to support examination audits.",
     "Audit log entry (who, what, when) for join decisions and reviews."],
    ["NFR-24", "The system shall maintain consistent timestamps and event ordering according to the documented "
               "time-handling policy.", "Server time in UTC; events ordered by timestamp."],
    ["NFR-25", "The system shall prevent unauthorized modification of examination submissions and monitoring "
               "events.", "Submitted attempts and events are read-only through the API; reviews are added, not "
                          "overwritten."],
])
H("5.9 Portability and Maintainability Requirements", 2)
NFR_TABLE([
    ["NFR-26", "The system shall provide a documented procedure for database backup and recovery to authorized "
               "users.", "Backup and restore guide tested once before deployment."],
    ["NFR-27", "The system shall document the hardware, software and network prerequisites required for "
               "deployment.", "Deployment guide (section 2.4 values)."],
])

# ================================================================== 6 DATA
H("6. Data Requirements", 1)
H("6.1 Logical Data Model", 2)
P("The main data entities stored in the Examination Database are:")
TABLE(["Entity", "Key attributes", "Relationships"],
      [["User", "id, name, email (unique), passwordHash, role (student | examiner), createdAt", "Examiner owns Exams; "
                                                                                              "Student has Join Requests and Attempts"],
       ["Exam", "id, examinerId, title, instructions, questions[] (text, options, correct answer, marks), "
                "durationMinutes, startTime, endTime, status (draft | published | closed), examCode (unique)",
        "Has many Join Requests and Attempts"],
       ["Join Request", "id, examId, studentId, status (pending | accepted | rejected), requestedAt, decidedAt",
        "One per student per exam"],
       ["Exam Attempt", "id, examId, studentId, answers[] (questionId, answer, savedAt), startedAt, submittedAt, "
                        "status (in-progress | submitted)", "Has many Monitoring Events"],
       ["Monitoring Event", "id, attemptId, type, source (cv | browser), timestamp, confidence, evidenceRef",
        "Belongs to one Attempt; has zero or one Snapshot and many Reviews"],
       ["Review", "id, eventId, reviewerId, verdict, comment, reviewedAt", "Belongs to one Event"],
       ["Audit Log", "id, actorId, action, targetType, targetId, details, timestamp", "Written by the Audit Logger"],
       ["Evidence file", "Stored in Evidence Storage; referenced by evidenceRef", "Linked to one Event"]],
      [3, 8.6, 4.8])
H("6.2 Data Integrity, Retention and Backup", 2)
BUL(["Email and examCode are unique; one join request and one attempt per student per examination.",
     "All timestamps are stored in UTC (NFR-24).",
     "Submitted attempts, monitoring events and audit logs are never edited through the application (NFR-25).",
     "Evidence is kept for the retention period and then securely deleted (NFR-11).",
     "The database is backed up on a schedule [TBD, e.g. daily] with a tested restore procedure (NFR-26)."])

# ================================================================== 7 TRACEABILITY
H("7. Requirements Traceability Matrix", 1)
P("Sequence diagram sections: S1 Registration and Login, S2 Create and Publish, S3 Exam Access, S4 Attempt with "
  "Monitoring, S5 Review and Report (the same sections in both the Sequence Diagram and the System Sequence "
  "Diagram).")
TABLE(["Requirement", "Use case", "Architecture component(s)", "Seq. section"],
      [["FR-01", "UC-01", "Authentication UI; Auth and Authorization Manager; User Data Access", "S1"],
       ["FR-02", "UC-02", "Application Controller; Auth and Authorization Manager", "S1, S2, S5"],
       ["FR-03", "UC-03, UC-04", "Exam Setup UI; Examination Manager; Exam Data Access", "S2"],
       ["FR-04", "UC-03", "Exam Setup UI; Examination Manager", "S2"],
       ["FR-05", "UC-04", "Examination Manager", "S2"],
       ["FR-06", "UC-05", "Exam Access UI; Exam Access Manager; Exam Data Access", "S3"],
       ["FR-07", "UC-06", "Exam Access UI; Exam Access Manager; Enrollment and Answer Data Access", "S3"],
       ["FR-08", "UC-07, UC-08", "Examiner Dashboard UI; Exam Access Manager; Audit Logger", "S3, S4"],
       ["FR-09 to FR-13", "UC-09", "Monitor Capture Module; Computer Vision Monitoring Module", "S4"],
       ["FR-14", "UC-09", "Monitor Capture Module; Application Controller; Monitoring Event Manager", "S4"],
       ["FR-15, FR-16", "UC-09", "Monitoring Event Manager; Event, Review and Audit Data Access", "S4"],
       ["FR-17", "UC-09, UC-10", "Monitoring Event Manager; Evidence File Access; Evidence Storage", "S4, S5"],
       ["FR-18", "UC-10", "Review and Report UI; Review and Feedback Manager; Auth Manager", "S5"],
       ["FR-19", "UC-10", "Review and Feedback Manager; Audit Logger", "S5"],
       ["FR-20", "UC-11", "Report Generator", "S4, S5"],
       ["NFR-07 to NFR-09", "All", "Application Controller; Auth Manager; data access layer", "S1-S5"],
       ["NFR-13, NFR-14", "UC-08, UC-09", "Exam Interface UI; Exam Session Manager; CV module isolation", "S4"],
       ["NFR-22 to NFR-25", "UC-09, UC-10", "Monitoring Event Manager; Audit Logger; Event, Review and Audit "
                                            "Data Access", "S4, S5"]],
      [2.8, 2.6, 8.6, 2.4])

# ================================================================== APPENDICES
H("Appendix A - Analysis and Design Models", 1)
TABLE(["Model", "File", "What it shows"],
      [["Use Case Diagram", "Use Case Diagram.mdj", "Actors Student and Examiner and the use cases of section 4.6"],
       ["Flow Chart", "Flow Chart Diagram.mdj", "End-to-end workflow: registration, examiner flow, student flow, "
                                                "monitoring, submission and review"],
       ["Architecture Diagram", "Architecture Diagram.drawio", "Three-tier layered architecture of section 2.1"],
       ["Sequence Diagram", "01 - Sequence Diagram / Sequence Diagram.drawio",
        "Boundary-control-entity interactions for sections S1-S5 (116 messages)"],
       ["System Sequence Diagram", "02 - System Sequence Diagram / System Sequence Diagram.drawio",
        "The same scenarios across the architecture components and tiers (203 messages)"]],
      [3.6, 5.6, 7.2])

H("Appendix B - Monitoring Event Catalogue", 1)
TABLE(["Event type", "Source", "Trigger (rule)", "FR", "Snapshot"],
      [["FACE_ABSENT", "CV", "No face detected for longer than the threshold", "FR-09", "Yes"],
       ["MULTIPLE_FACES", "CV", "Two or more faces in the frame", "FR-10", "Yes"],
       ["GAZE_AWAY", "CV", "Head/gaze outside the allowed angle for longer than the threshold", "FR-11", "Yes"],
       ["PROHIBITED_OBJECT", "CV", "Mobile phone or other listed object detected", "FR-12", "Yes"],
       ["AUDIO_DETECTED", "CV (audio)", "Speech or noise above level/duration threshold", "FR-13", "No"],
       ["TAB_SWITCH", "Browser", "Exam tab hidden or another tab opened/selected", "FR-14", "No"],
       ["WINDOW_BLUR / MINIMIZE", "Browser", "Exam window loses focus or is minimized", "FR-14", "No"],
       ["CV_UNAVAILABLE", "System", "CV service did not respond (logged for the reviewer, not a violation)",
        "NFR-14", "No"]],
      [3.6, 2, 6.6, 1.6, 2.6])

H("Appendix C - Open Issues (TBD List)", 1)
TABLE(["#", "Open item", "Related requirement"],
      [["1", "Frame sampling interval and maximum CV response time", "NFR-01, UC-09"],
       ["2", "Thresholds and durations for each detection rule; event cool-down period", "FR-09 to FR-15"],
       ["3", "Evidence retention period and deletion method", "NFR-11"],
       ["4", "Availability target and examination capacity (concurrent students)", "NFR-15, NFR-21"],
       ["5", "Answer save and question load time targets", "NFR-02"],
       ["6", "Backup frequency and recovery time", "NFR-26"],
       ["7", "Password policy (minimum length, complexity)", "FR-01, NFR-08"]],
      [1, 11, 4.4])

# ------------------------------------------------------------------ header / footer, update fields
sec.header.paragraphs[0].text = "Automated Exam Proctoring System - Software Requirements Specification v1.0"
sec.header.paragraphs[0].runs[0].font.size = Pt(8.5)
sec.header.paragraphs[0].runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run("Page ").font.size = Pt(9)
field(fp, "PAGE")
sec.different_first_page_header_footer = True

settings = doc.settings.element
uf = OxmlElement("w:updateFields")
uf.set(qn("w:val"), "true")
settings.append(uf)

doc.save(os.path.normpath(OUT))
print("saved", os.path.normpath(OUT))
