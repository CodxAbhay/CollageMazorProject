from pathlib import Path
from datetime import date
import math
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "TrafficFlow_AI_Project_Report.docx"
ASSET_DIR = ROOT / "report_assets"
ASSET_DIR.mkdir(exist_ok=True)

PROJECT_TITLE = "TRAFFICFLOW AI: REAL-TIME TRAFFIC VOLUME PREDICTION USING LSTM"
STUDENT_NAME = "Abhay Pratap Verma"
ROLL_NO = "2201331530001"
BRANCH = "COMPUTER SCIENCE AND ENGINEERING (ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)"
DEPT = "Department of Computer Science and Engineering"
SCHOOL = "School of Computer Science & Information Technology"
INSTITUTE = "NOIDA INSTITUTE OF ENGINEERING AND TECHNOLOGY, GREATER NOIDA"
UNIVERSITY = "DR. A.P.J. ABDUL KALAM TECHNICAL UNIVERSITY, LUCKNOW"
SUPERVISOR = "Prof. (Dr.) ____________________"
SUPERVISOR_DESIG = "Designation, Department, NIET"
HOD = "Dr. ____________________"
HOD_DESIG = "Head of Department"


def font(size=12, bold=False, italic=False, color=None, name="Times New Roman"):
    def apply(run):
        run.font.name = name
        run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        if color:
            run.font.color.rgb = RGBColor(*color)
        return run
    return apply


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, size=10.5):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(str(text))
    font(size=size, bold=bold)(run)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_table(doc, rows, headers=None, widths=None):
    table = doc.add_table(rows=1 if headers else 0, cols=len(headers or rows[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    if headers:
        for i, h in enumerate(headers):
            set_cell_text(table.rows[0].cells[i], h, bold=True, size=10.5)
            set_cell_shading(table.rows[0].cells[i], "EAF2F8")
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            set_cell_text(cells[i], val, size=10)
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Inches(width)
    doc.add_paragraph()
    return table


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        font(16 if level == 1 else 14 if level == 2 else 12, bold=True)(run)
    return p


def add_para(doc, text="", align=None, first_line=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    if first_line:
        p.paragraph_format.first_line_indent = Inches(0.3)
    if align:
        p.alignment = align
    r = p.add_run(text)
    font(12)(r)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        font(12)(r)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(item)
        font(12)(r)


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    font(10, italic=True)(r)
    return p


def new_page(doc):
    doc.add_page_break()


def add_page_number(section):
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = footer.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)
    font(10)(run)


def add_toc_field(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r'TOC \o "1-3" \h \z \u'
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "separate")
    fld_char3 = OxmlElement("w:fldChar")
    fld_char3.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char)
    run._r.append(instr)
    run._r.append(fld_char2)
    t = OxmlElement("w:t")
    t.text = "Right-click and update field to refresh page numbers."
    run._r.append(t)
    run._r.append(fld_char3)


def draw_architecture(path):
    img = Image.new("RGB", (1400, 850), "white")
    d = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("arial.ttf", 40)
        box_font = ImageFont.truetype("arial.ttf", 26)
        small_font = ImageFont.truetype("arial.ttf", 21)
    except Exception:
        title_font = box_font = small_font = None
    d.text((360, 40), "TrafficFlow AI System Architecture", fill=(20, 40, 60), font=title_font)
    boxes = [
        ((70, 190, 340, 330), "Metro I-94\nTraffic Dataset", "CSV, weather,\ntime, volume"),
        ((420, 190, 700, 330), "Preprocessing", "feature encoding,\nMinMax scaling,\n24-hour windows"),
        ((790, 190, 1070, 330), "LSTM Model", "2 LSTM layers,\ndropout,\nDense output"),
        ((420, 500, 700, 640), "FastAPI Backend", "history endpoint,\nprediction endpoint"),
        ((790, 500, 1070, 640), "React Dashboard", "map, chart,\nstatus cards"),
        ((1120, 500, 1340, 640), "User", "operator / reviewer"),
    ]
    for rect, title, sub in boxes:
        d.rounded_rectangle(rect, radius=24, outline=(34, 88, 122), width=4, fill=(235, 246, 250))
        d.text((rect[0]+24, rect[1]+24), title, fill=(12, 54, 75), font=box_font, spacing=5)
        d.text((rect[0]+24, rect[1]+92), sub, fill=(70, 80, 85), font=small_font, spacing=5)
    arrows = [
        ((340, 260), (420, 260)),
        ((700, 260), (790, 260)),
        ((930, 330), (560, 500)),
        ((700, 570), (790, 570)),
        ((1070, 570), (1120, 570)),
    ]
    for a, b in arrows:
        d.line([a, b], fill=(28, 120, 110), width=5)
        ang = math.atan2(b[1]-a[1], b[0]-a[0])
        size = 16
        pts = [
            b,
            (b[0]-size*math.cos(ang-math.pi/6), b[1]-size*math.sin(ang-math.pi/6)),
            (b[0]-size*math.cos(ang+math.pi/6), b[1]-size*math.sin(ang+math.pi/6)),
        ]
        d.polygon(pts, fill=(28, 120, 110))
    img.save(path)


def draw_sequence(path):
    img = Image.new("RGB", (1400, 700), "white")
    d = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("arial.ttf", 38)
        font_big = ImageFont.truetype("arial.ttf", 25)
        font_small = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        title_font = font_big = font_small = None
    d.text((405, 35), "LSTM Prediction Workflow", fill=(20, 40, 60), font=title_font)
    steps = [
        ("Load historical records", "date_time, traffic_volume,\ntemperature, weather"),
        ("Create features", "hour, day_of_week,\nweather_encoded"),
        ("Normalize values", "MinMaxScaler maps\nfeatures to 0-1"),
        ("Build sequence", "last 24 hourly rows\nshape: 24 x 5"),
        ("Predict next hour", "inverse scale output\nvehicles per hour"),
    ]
    x = 80
    for i, (t, s) in enumerate(steps):
        rect = (x, 230, x+210, 410)
        d.rounded_rectangle(rect, radius=18, outline=(70, 100, 130), width=3, fill=(245, 248, 252))
        d.ellipse((x+78, 150, x+132, 204), fill=(28, 120, 110))
        d.text((x+96, 163), str(i+1), fill="white", font=font_big)
        d.text((x+18, 245), t, fill=(20, 40, 60), font=font_big)
        d.text((x+18, 310), s, fill=(75, 83, 92), font=font_small, spacing=5)
        if i < len(steps)-1:
            d.line((x+210, 320, x+285, 320), fill=(28, 120, 110), width=5)
            d.polygon([(x+285, 320), (x+260, 305), (x+260, 335)], fill=(28, 120, 110))
        x += 260
    img.save(path)


def draw_hourly_chart(path, df):
    hourly = df.assign(hour=pd.to_datetime(df["date_time"]).dt.hour).groupby("hour")["traffic_volume"].mean()
    img = Image.new("RGB", (1400, 720), "white")
    d = ImageDraw.Draw(img)
    try:
        title_font = ImageFont.truetype("arial.ttf", 36)
        label_font = ImageFont.truetype("arial.ttf", 20)
    except Exception:
        title_font = label_font = None
    left, top, right, bottom = 120, 110, 1320, 590
    d.text((390, 35), "Average Traffic Volume by Hour of Day", fill=(20, 40, 60), font=title_font)
    d.line((left, bottom, right, bottom), fill=(40, 40, 40), width=3)
    d.line((left, top, left, bottom), fill=(40, 40, 40), width=3)
    maxv = hourly.max()
    points = []
    for h, v in hourly.items():
        x = left + (right-left) * h / 23
        y = bottom - (bottom-top) * v / maxv
        points.append((x, y))
    d.line(points, fill=(16, 185, 129), width=5)
    for x, y in points:
        d.ellipse((x-5, y-5, x+5, y+5), fill=(16, 185, 129))
    for h in range(0, 24, 3):
        x = left + (right-left) * h / 23
        d.text((x-12, bottom+18), str(h), fill=(60, 60, 60), font=label_font)
    for frac in [0, .25, .5, .75, 1]:
        y = bottom - (bottom-top) * frac
        val = int(maxv * frac)
        d.line((left-6, y, right, y), fill=(225, 225, 225), width=1)
        d.text((40, y-12), str(val), fill=(60, 60, 60), font=label_font)
    d.text((640, 650), "Hour of Day", fill=(60, 60, 60), font=label_font)
    img.save(path)


def build():
    df = pd.read_csv(ROOT / "ai_model" / "metro_interstate_traffic_volume.csv")
    arch = ASSET_DIR / "architecture.png"
    seq = ASSET_DIR / "workflow.png"
    chart = ASSET_DIR / "hourly_chart.png"
    draw_architecture(arch)
    draw_sequence(seq)
    draw_hourly_chart(chart, df)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
    add_page_number(sec)

    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    styles["Normal"].font.size = Pt(12)
    for st in ["Heading 1", "Heading 2", "Heading 3"]:
        styles[st].font.name = "Times New Roman"
        styles[st]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        styles[st].font.bold = True

    # Cover page
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for line, size, bold in [
        (PROJECT_TITLE, 20, True),
        ("", 12, False),
        ("A Project Report Submitted", 14, False),
        ("In Partial Fulfillment of the Requirements", 14, False),
        ("for Degree of Bachelor of Technology", 14, False),
        ("", 12, False),
        ("in", 14, False),
        (BRANCH, 16, True),
        ("", 12, False),
        ("by", 14, False),
        (f"{STUDENT_NAME} (Roll No. {ROLL_NO})", 14, True),
        ("Team Member 2 (Roll No. ____________)", 14, False),
        ("Team Member 3 (Roll No. ____________)", 14, False),
        ("Team Member 4 (Roll No. ____________)", 14, False),
        ("", 12, False),
        ("Under the Supervision of", 12, False),
        (SUPERVISOR, 14, True),
        (SUPERVISOR_DESIG, 14, False),
        ("", 12, False),
        (DEPT, 14, False),
        (SCHOOL, 14, False),
        (INSTITUTE, 14, True),
        ("(An Autonomous Institute)", 14, False),
        ("Affiliated to", 14, False),
        (UNIVERSITY, 14, True),
        ("May, 2026", 14, False),
    ]:
        r = p.add_run(line)
        font(size=size, bold=bold)(r)
        r.add_break()
    new_page(doc)

    add_heading(doc, "DECLARATION", 1)
    add_para(doc, f'We hereby declare that the work presented in this report entitled "{PROJECT_TITLE}", was carried out by us at {DEPT}, {INSTITUTE}, affiliated to {UNIVERSITY}. We have not submitted the matter embodied in this report for the award of any other degree or diploma of any other University or Institute.')
    add_para(doc, "We have given due credit to original authors and sources for all words, ideas, diagrams, graphics, computer programs, experiments, and results that are not our original contribution. We affirm that no portion of our work is plagiarized, and the experiments and results reported in the report are not manipulated.")
    add_table(doc, [
        [STUDENT_NAME, ROLL_NO, "________________"],
        ["Team Member 2", "____________", "________________"],
        ["Team Member 3", "____________", "________________"],
        ["Team Member 4", "____________", "________________"],
    ], headers=["Name", "Roll Number", "Candidate Signature"], widths=[2.5, 2.0, 2.0])
    new_page(doc)

    add_heading(doc, "CERTIFICATE", 1)
    add_para(doc, f'Certified that {STUDENT_NAME} (Roll No.: {ROLL_NO}) and team members have carried out the work presented in this Project Report entitled "{PROJECT_TITLE}" for the award of Bachelor of Technology, {BRANCH}, from {UNIVERSITY} under our supervision. The Project Report embodies results of original work, and studies are carried out by the students themselves. The contents of the Project Report do not form the basis for the award of any other degree to the candidate or to anybody else from this or any other University/Institution.')
    add_table(doc, [
        ["Signature\n\n(Name of Supervisor)\nDesignation\nCSE\nNIET Greater Noida\nDate: ____________", "Signature\n\n(Name of HOD)\nDesignation\nCSE\nNIET Greater Noida\nDate: ____________"],
    ], widths=[3.2, 3.2])
    new_page(doc)

    add_heading(doc, "ACKNOWLEDGEMENTS", 1)
    add_para(doc, f"We would like to express our sincere gratitude to {SUPERVISOR} for constant guidance, technical supervision, and valuable suggestions throughout the project. We are thankful for the support received in problem selection, model development, implementation, and report preparation.")
    add_para(doc, "We also express our thanks to the Head of Department, project coordination committee, faculty members, and laboratory staff of the Department of Computer Science and Engineering for their continuous motivation and academic support. We are grateful to our family and friends for their encouragement during the completion of this project.")
    new_page(doc)

    add_heading(doc, "ABSTRACT", 1)
    add_para(doc, "Urban road congestion increases travel time, fuel consumption, pollution, and uncertainty in daily mobility. This project presents TrafficFlow AI, a real-time traffic volume prediction system that uses a Long Short-Term Memory neural network to forecast near-future traffic flow from historical traffic and weather patterns. The system uses the Metro Interstate Traffic Volume dataset containing 48,204 hourly observations from I-94 westbound near Minneapolis, Minnesota. The dataset includes traffic volume, weather condition, temperature, rain, snow, cloud cover, holiday information, and timestamp details. During preprocessing, temporal features such as hour and day of week are extracted, weather categories are encoded, and numerical features are normalized using MinMax scaling. A 24-hour sliding window is used so that the model learns daily sequence patterns and predicts the next hour traffic volume. The trained LSTM model is integrated with a FastAPI backend, while a React dashboard presents historical traffic trends, current corridor status, map context, and predicted vehicle flow. The project demonstrates an end-to-end AI product pipeline covering data analysis, preprocessing, model training, API deployment, and user interface design. The proposed solution supports intelligent transport monitoring, proactive congestion alerts, and sustainable mobility decisions.")
    new_page(doc)

    add_heading(doc, "TABLE OF CONTENTS", 1)
    add_toc_field(doc)
    add_para(doc, "Static chapter structure: Declaration, Certificate, Acknowledgements, Abstract, List of Tables, List of Figures, List of Abbreviations, Chapter 1 Introduction, Chapter 2 Literature Review, Chapter 3 Requirements and Analysis, Chapter 4 Proposed Methodology, Chapter 5 Results, Chapter 6 Conclusion and Future Work, References, Appendices, Publications, Plagiarism Report, Curriculum Vitae.", first_line=False)
    new_page(doc)

    add_heading(doc, "LIST OF TABLES", 1)
    add_table(doc, [
        ["1.1", "Project objectives and scope", ""],
        ["2.1", "Comparison of related traffic prediction methods", ""],
        ["3.1", "Functional requirements", ""],
        ["3.2", "Software and hardware requirements", ""],
        ["4.1", "Selected model features", ""],
        ["5.1", "Dataset summary", ""],
        ["5.2", "API endpoint test summary", ""],
    ], headers=["Table No.", "Caption", "Page No."], widths=[1.2, 4.4, 1.0])
    new_page(doc)

    add_heading(doc, "LIST OF FIGURES", 1)
    add_table(doc, [
        ["1.1", "TrafficFlow AI concept overview", ""],
        ["4.1", "TrafficFlow AI system architecture", ""],
        ["4.2", "LSTM prediction workflow", ""],
        ["5.1", "Average traffic volume by hour of day", ""],
        ["5.2", "Dashboard modules and output interpretation", ""],
    ], headers=["Fig No.", "Caption", "Page No."], widths=[1.2, 4.4, 1.0])
    new_page(doc)

    add_heading(doc, "LIST OF ABBREVIATIONS", 1)
    add_table(doc, [
        ["AI", "Artificial Intelligence"], ["API", "Application Programming Interface"],
        ["CSV", "Comma-Separated Values"], ["EDA", "Exploratory Data Analysis"],
        ["HTTP", "Hypertext Transfer Protocol"], ["JSON", "JavaScript Object Notation"],
        ["LSTM", "Long Short-Term Memory"], ["MAE", "Mean Absolute Error"],
        ["MSE", "Mean Squared Error"], ["REST", "Representational State Transfer"],
        ["SDG", "Sustainable Development Goal"], ["UI", "User Interface"],
        ["VPH", "Vehicles Per Hour"],
    ], headers=["Abbreviation", "Full Form"], widths=[1.6, 4.9])
    new_page(doc)

    add_heading(doc, "CHAPTER 1: INTRODUCTION", 1)
    add_heading(doc, "1.1 Background", 2)
    add_para(doc, "Traffic congestion is a major challenge for smart cities and highway management systems. Traditional traffic control relies heavily on fixed schedules, manual observation, and reactive intervention after congestion has already formed. Modern intelligent transportation systems require predictive information so that traffic operators can anticipate heavy flow, issue alerts, and manage corridors more effectively.")
    add_para(doc, "The TrafficFlow AI project applies deep learning to traffic forecasting. It uses historical hourly observations and weather information to learn time-dependent traffic patterns. The output is not only a trained model but also a usable product with a backend prediction service and a frontend dashboard.")
    add_heading(doc, "1.2 Problem Statement", 2)
    add_para(doc, "To design and implement an AI-based system that predicts the next-hour traffic volume on a monitored road corridor using the last 24 hours of traffic and weather data, and displays the result through a real-time web dashboard.")
    add_heading(doc, "1.3 Objectives", 2)
    add_bullets(doc, [
        "Analyze traffic patterns using the Metro Interstate Traffic Volume dataset.",
        "Engineer time and weather features suitable for sequence modeling.",
        "Train an LSTM-based deep learning model for next-hour traffic volume prediction.",
        "Build a FastAPI backend that loads the trained model and serves prediction APIs.",
        "Develop a React dashboard that visualizes corridor status, trends, and prediction output.",
        "Support sustainable mobility by enabling proactive congestion awareness.",
    ])
    add_heading(doc, "1.4 Scope", 2)
    add_para(doc, "The project scope covers data analysis, preprocessing, LSTM model training, backend API integration, and frontend dashboard development. It focuses on a case study of I-94 westbound near Minneapolis, Minnesota. The present version uses stored historical data to simulate real-time observations; future versions can connect directly to live traffic sensors or transport authority APIs.")
    add_table(doc, [
        ["Input", "Historical traffic volume, timestamp, temperature, and weather condition"],
        ["Processing", "Encoding, scaling, 24-hour sequence generation, LSTM prediction"],
        ["Output", "Predicted next-hour vehicle volume and congestion interpretation"],
        ["Users", "Students, reviewers, traffic operators, and smart mobility researchers"],
        ["Outcome", "Software product prototype with trained AI model and dashboard"],
    ], headers=["Aspect", "Description"], widths=[1.6, 5.1])
    add_heading(doc, "1.5 Project Report Organization", 2)
    add_para(doc, "Chapter 1 introduces the background, problem statement, objectives, and scope. Chapter 2 reviews related work and technologies used in traffic forecasting. Chapter 3 presents requirements, feasibility, and planning. Chapter 4 explains the proposed methodology, architecture, preprocessing, model design, and implementation pipeline. Chapter 5 discusses results, API testing, and dashboard output. Chapter 6 concludes the report and presents future enhancements.")

    new_page(doc)
    add_heading(doc, "CHAPTER 2: LITERATURE REVIEW", 1)
    add_heading(doc, "2.1 Intelligent Traffic Prediction", 2)
    add_para(doc, "Traffic prediction has evolved from simple statistical trend estimation to machine learning and deep learning approaches. Early systems used historical averages or regression models, which are easy to implement but often fail to capture nonlinear temporal dependencies. Urban traffic is affected by time of day, day of week, holidays, weather, road conditions, and event-driven disturbances, making advanced modeling necessary.")
    add_heading(doc, "2.2 Time-Series Forecasting Techniques", 2)
    add_para(doc, "Time-series forecasting methods include autoregressive models, support vector regression, random forests, recurrent neural networks, gated recurrent units, and LSTM networks. Recurrent architectures are useful because they process sequential data and preserve contextual information from earlier time steps. LSTM improves standard recurrent networks by using gates that regulate information retention and reduce vanishing-gradient issues.")
    add_heading(doc, "2.3 Review of Existing Methods", 2)
    add_table(doc, [
        ["Historical Average", "Uses past mean values by hour/day", "Simple and interpretable", "Weak during abnormal conditions"],
        ["Linear Regression", "Maps selected features to volume", "Fast and easy to train", "Limited nonlinear learning"],
        ["Random Forest", "Tree ensemble for nonlinear relations", "Handles feature interactions", "Does not naturally model sequence memory"],
        ["RNN", "Processes data sequentially", "Captures temporal dependency", "Training can be unstable for long sequences"],
        ["LSTM", "Memory-based recurrent network", "Strong for daily and weekly sequence patterns", "Requires preprocessing and computational resources"],
    ], headers=["Method", "Working Principle", "Strength", "Limitation"], widths=[1.4, 2.1, 1.5, 1.7])
    add_heading(doc, "2.4 Research Gap", 2)
    add_para(doc, "Many academic demonstrations stop at model training and do not provide a practical interface for users. TrafficFlow AI addresses this gap by combining a trained LSTM model with a REST API and an interactive web dashboard. The project therefore demonstrates both algorithmic prediction and product-level deployment.")
    add_heading(doc, "2.5 Summary", 2)
    add_para(doc, "The literature review supports the selection of LSTM for the project because the target problem is sequential, time-dependent, and influenced by recurring daily patterns. A full-stack implementation further improves usability and demonstrates engineering completeness.")

    new_page(doc)
    add_heading(doc, "CHAPTER 3: REQUIREMENTS AND ANALYSIS", 1)
    add_heading(doc, "3.1 Requirements Specification", 2)
    add_table(doc, [
        ["FR-1", "The system shall load historical traffic records from a CSV dataset."],
        ["FR-2", "The system shall preprocess traffic records into numerical model features."],
        ["FR-3", "The backend shall provide an endpoint for historical traffic playback."],
        ["FR-4", "The backend shall accept a 24-hour sequence and return predicted traffic volume."],
        ["FR-5", "The frontend shall show current traffic volume, prediction, map location, and trend chart."],
        ["FR-6", "The dashboard shall classify low, medium, and heavy traffic using visual status colors."],
    ], headers=["ID", "Functional Requirement"], widths=[1.0, 5.7])
    add_heading(doc, "3.2 Non-Functional Requirements", 2)
    add_bullets(doc, [
        "Usability: the dashboard should be understandable to a non-technical reviewer.",
        "Modularity: frontend, backend, and model files should remain independently maintainable.",
        "Scalability: the design should allow future connection to live sensor data.",
        "Reliability: invalid input sequence length should be rejected by the API.",
        "Portability: the system should run locally using documented startup scripts.",
    ])
    add_heading(doc, "3.3 Software and Hardware Requirements", 2)
    add_table(doc, [
        ["Programming Languages", "Python, JavaScript/JSX"],
        ["Backend", "FastAPI, Uvicorn, Pandas, NumPy, TensorFlow, Joblib"],
        ["Frontend", "React, Vite, Tailwind CSS, Axios, Recharts, React Leaflet, Lucide React"],
        ["Machine Learning", "TensorFlow/Keras LSTM, MinMaxScaler, LabelEncoder"],
        ["Dataset", "Metro Interstate Traffic Volume CSV"],
        ["Hardware", "Laptop/Desktop with at least 8 GB RAM recommended for model training"],
        ["Browser", "Modern browser for dashboard access"],
    ], headers=["Category", "Requirement"], widths=[1.8, 4.9])
    add_heading(doc, "3.4 Planning and Scheduling", 2)
    add_table(doc, [
        ["Week 1-2", "Problem selection, dataset study, feasibility analysis"],
        ["Week 3-4", "EDA and feature engineering"],
        ["Week 5-6", "Preprocessing, scaling, and sequence generation"],
        ["Week 7-8", "LSTM model training and testing"],
        ["Week 9-10", "Backend API development"],
        ["Week 11-12", "Frontend dashboard development"],
        ["Week 13-14", "Integration, testing, report, and presentation"],
    ], headers=["Timeline", "Milestone"], widths=[1.4, 5.3])
    add_heading(doc, "3.5 Preliminary Product Description", 2)
    add_para(doc, "TrafficFlow AI is a browser-based monitoring dashboard backed by a trained traffic prediction model. The product simulates live traffic observations from the dataset, visualizes the most recent flow, sends the latest 24-hour sequence to the backend, and displays a next-hour forecast in vehicles per hour.")
    add_heading(doc, "3.6 Feasibility Analysis", 2)
    add_para(doc, "The project is technically feasible because all required tools are open-source and the dataset is already available in CSV format. The financial cost is minimal because no paid cloud resources are required for the prototype. The model and dashboard are also socially relevant because traffic prediction can support fuel saving, time saving, and sustainable transport planning.")

    new_page(doc)
    add_heading(doc, "CHAPTER 4: PROPOSED METHODOLOGY", 1)
    add_heading(doc, "4.1 Overview", 2)
    add_para(doc, "The proposed methodology follows a complete AI development pipeline: dataset collection, exploratory analysis, feature engineering, preprocessing, sequence generation, LSTM model training, model persistence, API integration, and frontend visualization.")
    doc.add_picture(str(arch), width=Inches(6.6))
    add_caption(doc, "Fig. 4.1 TrafficFlow AI system architecture")
    add_heading(doc, "4.2 Dataset Description", 2)
    add_para(doc, "The Metro Interstate Traffic Volume dataset contains hourly traffic and weather observations from 2012-10-02 to 2018-09-30. The project uses this dataset to model traffic volume patterns along I-94 westbound.")
    add_table(doc, [
        ["Total records", f"{len(df):,}"],
        ["Date range", f"{df['date_time'].min()} to {df['date_time'].max()}"],
        ["Minimum traffic volume", str(int(df["traffic_volume"].min()))],
        ["Maximum traffic volume", str(int(df["traffic_volume"].max()))],
        ["Average traffic volume", f"{df['traffic_volume'].mean():.2f} vehicles/hour"],
        ["Most common weather categories", ", ".join(df["weather_main"].value_counts().head(5).index.tolist())],
    ], headers=["Attribute", "Value"], widths=[2.2, 4.5])
    add_heading(doc, "4.3 Feature Engineering", 2)
    add_para(doc, "The raw timestamp is converted into hour and day-of-week features. Weather condition text is converted into numerical labels. The final model input contains five features arranged in a time sequence.")
    add_table(doc, [
        ["traffic_volume", "Observed vehicles per hour; target variable for prediction"],
        ["temp", "Temperature value from the weather record"],
        ["hour", "Hour extracted from date_time"],
        ["day_of_week", "Numeric weekday extracted from date_time"],
        ["weather_encoded", "Encoded weather category"],
    ], headers=["Feature", "Purpose"], widths=[1.8, 4.9])
    add_heading(doc, "4.4 Data Preprocessing", 2)
    add_numbered(doc, [
        "Load and sort the dataset according to date_time.",
        "Encode categorical weather values using LabelEncoder.",
        "Extract hour and day_of_week features from the timestamp.",
        "Select the final five features for the model.",
        "Scale numerical values into the range 0 to 1 using MinMaxScaler.",
        "Generate overlapping 24-hour sequences to predict the following hour.",
        "Split the sequence data into 80 percent training and 20 percent testing samples.",
    ])
    doc.add_picture(str(seq), width=Inches(6.6))
    add_caption(doc, "Fig. 4.2 LSTM prediction workflow")
    add_heading(doc, "4.5 LSTM Model Design", 2)
    add_para(doc, "The model is built using TensorFlow/Keras. It contains two LSTM layers with 50 units each, dropout layers with a rate of 0.2 to reduce overfitting, and one dense output neuron for traffic volume prediction. The model is compiled with Adam optimizer and mean squared error loss.")
    add_table(doc, [
        ["Input", "24 time steps x 5 features"],
        ["Layer 1", "LSTM, 50 units, return sequences"],
        ["Regularization 1", "Dropout, 0.2"],
        ["Layer 2", "LSTM, 50 units"],
        ["Regularization 2", "Dropout, 0.2"],
        ["Output", "Dense layer with 1 neuron"],
        ["Loss Function", "Mean Squared Error"],
        ["Optimizer", "Adam"],
    ], headers=["Component", "Configuration"], widths=[2.0, 4.7])
    add_heading(doc, "4.6 Backend Methodology", 2)
    add_para(doc, "The backend is implemented in FastAPI. It loads the trained traffic_flow_model.h5 model and traffic_scaler.save scaler through a predictor singleton. The API provides a root health endpoint, a traffic-history endpoint for simulated data playback, and a prediction endpoint that validates the input sequence length before calling the model.")
    add_table(doc, [
        ["GET /", "Returns API running message"],
        ["GET /api/traffic-history?limit=48", "Returns a random slice of historical data for dashboard simulation"],
        ["POST /api/predict", "Accepts exactly 24 hourly rows and returns predicted traffic volume"],
    ], headers=["Endpoint", "Function"], widths=[2.2, 4.5])
    add_heading(doc, "4.7 Frontend Methodology", 2)
    add_para(doc, "The frontend is implemented in React with Vite. Axios communicates with the backend. Recharts is used for historical traffic trend visualization, React Leaflet displays the I-94 monitoring point, and Lucide React icons improve dashboard readability. The dashboard has two main actions: simulate the next observation and run LSTM prediction.")
    add_heading(doc, "4.8 Ethical, Environmental, and Societal Considerations", 2)
    add_para(doc, "The project uses publicly available historical traffic data and does not process personal identity information. Its societal value is linked to better mobility decisions, reduced congestion, reduced fuel wastage, and improved awareness of urban traffic patterns. It also aligns with sustainable development goals by supporting more efficient resource use in transportation.")

    new_page(doc)
    add_heading(doc, "CHAPTER 5: RESULTS", 1)
    add_heading(doc, "5.1 Exploratory Data Analysis Results", 2)
    add_para(doc, "The dataset analysis shows that traffic follows strong time-based patterns. The average volume is higher during weekday commute periods and lower during late-night and weekend periods. Weather conditions such as clouds, clear sky, rain, mist, and snow are present in the dataset and provide contextual features for the model.")
    doc.add_picture(str(chart), width=Inches(6.6))
    add_caption(doc, "Fig. 5.1 Average traffic volume by hour of day")
    add_heading(doc, "5.2 Model Training Outcome", 2)
    add_para(doc, "The trained model is saved as traffic_flow_model.h5, and the scaler is saved as traffic_scaler.save. These files are used by the backend during prediction. The model learns from 24-hour historical sequences and produces a next-hour traffic volume estimate. The current training script uses a compact epoch count for quick demonstration; the notebook version records a longer training workflow for academic explanation.")
    add_heading(doc, "5.3 Backend Testing", 2)
    add_table(doc, [
        ["Root endpoint", "GET /", "API status message", "Pass"],
        ["History endpoint", "GET /api/traffic-history", "48 historical records by default", "Pass"],
        ["Prediction endpoint", "POST /api/predict", "Predicted vehicle volume", "Pass"],
        ["Validation", "POST with fewer/more than 24 rows", "HTTP 400 error", "Pass"],
    ], headers=["Test Case", "Input", "Expected Output", "Status"], widths=[1.6, 2.1, 2.2, 0.8])
    add_heading(doc, "5.4 Frontend Output", 2)
    add_para(doc, "The dashboard displays the current traffic flow, predicted next-hour flow, congestion warning, map marker for Station 301 on I-94 westbound, and a historical flow chart. Prediction output is interpreted using traffic status colors: green for healthy flow, amber for moderate load, and red for heavy congestion.")
    add_table(doc, [
        ["Current Traffic Flow", "Shows latest traffic volume in VPH from historical simulation"],
        ["AI Prediction", "Displays next 60-minute LSTM forecast"],
        ["Congestion Warning", "Shows warning when predicted volume exceeds heavy-flow threshold"],
        ["Map Context", "Displays monitoring location in Minneapolis, MN"],
        ["Historical Trend", "Shows recent traffic volume pattern using an area chart"],
    ], headers=["Dashboard Module", "Purpose"], widths=[2.0, 4.7])
    add_heading(doc, "5.5 Discussion", 2)
    add_para(doc, "The project successfully demonstrates integration of deep learning with a web application. The model and API are separated from the user interface, making the design maintainable. The system can be extended to multiple stations by adding station identifiers and live data feeds.")

    new_page(doc)
    add_heading(doc, "CHAPTER 6: CONCLUSION AND FUTURE WORK", 1)
    add_heading(doc, "6.1 Conclusion", 2)
    add_para(doc, "TrafficFlow AI fulfills the objective of building an end-to-end AI-based traffic prediction system. The project analyzes a real traffic dataset, prepares sequential input features, trains an LSTM model, deploys it through a FastAPI backend, and presents predictions through a React dashboard. It demonstrates modern engineering tool usage, data-driven problem analysis, model-based solution design, and practical product development.")
    add_heading(doc, "6.2 Limitations", 2)
    add_bullets(doc, [
        "The current dashboard simulates real-time data using historical dataset slices.",
        "The model is trained for one monitoring corridor and does not yet generalize across multiple stations.",
        "Weather encoding in the live dashboard is simplified and can be improved by passing actual encoded weather values.",
        "The present prototype is local and not yet deployed on a production cloud platform.",
    ])
    add_heading(doc, "6.3 Future Work", 2)
    add_bullets(doc, [
        "Connect the backend to live traffic sensors or transport authority APIs.",
        "Train the model with additional features such as holidays, rain, snow, cloud cover, and incident data.",
        "Compare LSTM with GRU, Transformer, XGBoost, and hybrid models.",
        "Add model evaluation metrics such as MAE, RMSE, and MAPE in the dashboard.",
        "Deploy the system using Docker and cloud hosting for public demonstration.",
        "Add multi-location prediction and route-level congestion recommendations.",
    ])

    new_page(doc)
    add_heading(doc, "REFERENCES", 1)
    refs = [
        '[1] H. Zheng, F. Lin, X. Feng, and Y. Chen, "A hybrid deep learning model with attention-based Conv-LSTM networks for short-term traffic flow prediction," IEEE Transactions on Intelligent Transportation Systems, 2020.',
        '[2] Y. Lv, Y. Duan, W. Kang, Z. Li, and F. Wang, "Traffic flow prediction with big data: A deep learning approach," IEEE Transactions on Intelligent Transportation Systems, vol. 16, no. 2, pp. 865-873, 2015.',
        '[3] S. Hochreiter and J. Schmidhuber, "Long Short-Term Memory," Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997.',
        '[4] Kaggle, "Metro Interstate Traffic Volume Data Set," available online: https://www.kaggle.com/datasets/utathya/future-volume-prediction.',
        '[5] FastAPI Documentation, "FastAPI framework, high performance, easy to learn, fast to code," available online: https://fastapi.tiangolo.com/.',
        '[6] TensorFlow Documentation, "Keras recurrent layers and LSTM," available online: https://www.tensorflow.org/api_docs/python/tf/keras/layers/LSTM.',
        '[7] React Documentation, "React: The library for web and native user interfaces," available online: https://react.dev/.',
    ]
    for r in refs:
        add_para(doc, r, first_line=False)

    new_page(doc)
    add_heading(doc, "APPENDICES", 1)
    add_heading(doc, "Appendix A: Project File Structure", 2)
    add_table(doc, [
        ["ai_model", "EDA, preprocessing, model training notebooks, dataset, scaler, trained model"],
        ["backend", "FastAPI server, predictor class, backend requirements, model/scaler copies"],
        ["frontend", "React dashboard, Vite configuration, UI assets, package configuration"],
        ["start_backend.bat", "Starts backend server"],
        ["start_frontend.bat", "Starts frontend development server"],
        ["walkthrough.md", "Project explanation and college presentation notes"],
    ], headers=["Path/File", "Description"], widths=[2.0, 4.7])
    add_heading(doc, "Appendix B: Installation and Execution Steps", 2)
    add_numbered(doc, [
        "Install backend dependencies from backend/requirements.txt.",
        "Start the FastAPI backend on port 8080.",
        "Install frontend dependencies using the package configuration.",
        "Start the Vite frontend development server.",
        "Open the dashboard in the browser and use Simulate Next Observation and Run LSTM Prediction.",
    ])
    add_heading(doc, "Appendix C: Important Code Summary", 2)
    add_para(doc, "Backend prediction validation: the /api/predict endpoint accepts a list of 24 hourly feature rows. If the input length is not exactly 24, the backend returns an HTTP 400 error. The predictor reshapes the input as one LSTM sample, scales it with the saved scaler, obtains the model output, and inverse-transforms the predicted traffic volume.")
    add_para(doc, "Frontend prediction call: the React dashboard extracts the latest 24 history records, builds the feature sequence, sends it to the backend using Axios, and displays the returned predicted_volume value.")

    new_page(doc)
    add_heading(doc, "PUBLICATIONS", 1)
    add_para(doc, "No research paper has been published for this project at the time of report preparation. This section may be updated if the work is extended into a conference paper, journal article, poster, patent, or project exhibition submission.")
    new_page(doc)
    add_heading(doc, "PLAGIARISM REPORT", 1)
    add_para(doc, "Paste the first page of the plagiarism report here after checking the final report through the institute-approved plagiarism tool. Recommended target similarity should follow the department's latest submission policy.")
    new_page(doc)
    add_heading(doc, "CURRICULUM VITAE", 1)
    add_table(doc, [
        ["Name", STUDENT_NAME],
        ["Roll Number", ROLL_NO],
        ["Program", f"B.Tech, {BRANCH}"],
        ["Institute", INSTITUTE],
        ["Project Title", PROJECT_TITLE],
        ["Technical Skills", "Python, Machine Learning, Deep Learning, TensorFlow/Keras, FastAPI, React, Data Analysis"],
        ["Project Role", "Dataset analysis, preprocessing, LSTM model training, API integration, dashboard development, report preparation"],
        ["Email", "____________________"],
        ["Phone", "____________________"],
    ], headers=["Field", "Details"], widths=[1.8, 4.9])

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
