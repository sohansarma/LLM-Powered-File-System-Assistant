"""
create_sample_data.py — Generate DOCX and PDF sample resumes

Run this script once after installing dependencies to create additional
sample resume files in the resumes/ directory:

    python create_sample_data.py

Requires: python-docx, reportlab
"""

import os
from pathlib import Path

RESUMES_DIR = Path(__file__).parent / "resumes"
RESUMES_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# DOCX generator
# ---------------------------------------------------------------------------

def create_docx_resume(filename: str, name: str, content_sections: dict) -> None:
    try:
        import docx
        from docx.shared import Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        print("python-docx not installed. Run: pip install python-docx")
        return

    doc = docx.Document()

    # Name heading
    heading = doc.add_heading(name, level=1)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for section_title, body_text in content_sections.items():
        doc.add_heading(section_title, level=2)
        doc.add_paragraph(body_text)

    path = RESUMES_DIR / filename
    doc.save(str(path))
    print(f"  Created: {path}")


# ---------------------------------------------------------------------------
# PDF generator
# ---------------------------------------------------------------------------

def create_pdf_resume(filename: str, name: str, content_sections: dict) -> None:
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib import colors
    except ImportError:
        print("reportlab not installed. Run: pip install reportlab")
        return

    path = RESUMES_DIR / filename
    doc = SimpleDocTemplate(
        str(path),
        pagesize=letter,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    name_style = ParagraphStyle(
        "NameStyle",
        parent=styles["Title"],
        fontSize=18,
        textColor=colors.HexColor("#1a1a1a"),
        spaceAfter=6,
    )
    section_style = ParagraphStyle(
        "SectionStyle",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#2b6cb0"),
        spaceBefore=12,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=6,
    )

    story = [Paragraph(name, name_style), Spacer(1, 0.1 * inch)]

    for section_title, body_text in content_sections.items():
        story.append(Paragraph(section_title, section_style))
        # Convert plain newlines to <br/> for ReportLab
        html_body = body_text.replace("\n", "<br/>")
        story.append(Paragraph(html_body, body_style))

    doc.build(story)
    print(f"  Created: {path}")


# ---------------------------------------------------------------------------
# Sample resume data
# ---------------------------------------------------------------------------

DOCX_RESUMES = [
    {
        "filename": "resume_kevin_nguyen.docx",
        "name": "KEVIN NGUYEN",
        "sections": {
            "Contact": (
                "kevin.nguyen@email.com | +1-555-0909 | Denver, CO\n"
                "GitHub: github.com/kevinnguyen"
            ),
            "Summary": (
                "Backend Engineer with 3 years of experience specialising in Go and "
                "Python microservices. Enthusiastic about high-performance systems, "
                "gRPC APIs, and open-source contribution."
            ),
            "Experience": (
                "Backend Engineer — CloudNative Co., Denver, CO (2022 – Present)\n"
                "  • Built gRPC services in Go handling 50K requests per second\n"
                "  • Optimised database queries, reducing p99 latency from 800ms to 90ms\n"
                "  • Contributed to internal open-source Python SDK (500+ GitHub stars)\n\n"
                "Junior Developer — WebAgency, Denver, CO (2020 – 2022)\n"
                "  • Developed REST APIs in Python (Flask) for 10+ client projects\n"
                "  • Wrote unit and integration tests, achieving 85% code coverage"
            ),
            "Education": (
                "B.S. Computer Science — Colorado State University (2020)"
            ),
            "Skills": (
                "Languages: Go, Python, SQL\n"
                "Frameworks: gRPC, FastAPI, Flask, SQLAlchemy\n"
                "Databases: PostgreSQL, Redis, CockroachDB\n"
                "DevOps: Docker, Kubernetes, GitHub Actions"
            ),
        },
    },
    {
        "filename": "resume_emily_brooks.docx",
        "name": "EMILY BROOKS",
        "sections": {
            "Contact": (
                "emily.brooks@mailbox.com | +1-555-1010 | Minneapolis, MN\n"
                "LinkedIn: linkedin.com/in/emilybrooks"
            ),
            "Summary": (
                "Cloud Architect with 9 years of experience designing multi-region, "
                "fault-tolerant architectures on AWS and Azure. Certified AWS Solutions "
                "Architect Professional. Expert in cost optimisation and enterprise cloud migrations."
            ),
            "Experience": (
                "Principal Cloud Architect — EnterpriseCloud Inc., Minneapolis, MN (2019 – Present)\n"
                "  • Designed cloud landing zones for 12 Fortune 500 clients (AWS Control Tower)\n"
                "  • Led migration of 300+ workloads from on-prem to AWS, saving $4M/year\n"
                "  • Established FinOps practices, reducing cloud waste by 28%\n"
                "  • Technologies: AWS, Azure, Terraform, Python, CloudFormation\n\n"
                "Cloud Engineer — MidWest Insurance, Minneapolis, MN (2014 – 2019)\n"
                "  • Architected disaster recovery solution with RTO < 4 hours\n"
                "  • Automated infrastructure provisioning using Terraform and Ansible"
            ),
            "Education": (
                "M.S. Information Technology — University of Minnesota (2014)\n"
                "B.S. Electrical Engineering — Purdue University (2012)"
            ),
            "Skills": (
                "Cloud: AWS (SAP certified), Azure (Solutions Architect Expert), GCP\n"
                "IaC: Terraform, CloudFormation, Pulumi, Ansible\n"
                "Languages: Python, Bash, PowerShell\n"
                "Governance: AWS Organizations, Control Tower, Azure Policy"
            ),
            "Certifications": (
                "AWS Certified Solutions Architect – Professional (2023)\n"
                "Azure Solutions Architect Expert (2022)\n"
                "Google Cloud Professional Cloud Architect (2021)"
            ),
        },
    },
]

PDF_RESUMES = [
    {
        "filename": "resume_omar_hassan.pdf",
        "name": "OMAR HASSAN",
        "sections": {
            "Contact": (
                "omar.hassan@promail.com | +1-555-1111 | Houston, TX\n"
                "GitHub: github.com/omarhassan"
            ),
            "Summary": (
                "Embedded Systems Engineer with 6 years of experience developing "
                "firmware for IoT and automotive applications. Proficient in C, C++, "
                "and Python. Experience with RTOS, CAN bus, and hardware bring-up."
            ),
            "Experience": (
                "Senior Embedded Engineer — AutoTech Systems, Houston, TX (2020 – Present)\n"
                "  - Developed AUTOSAR-compliant firmware for ECUs in C/C++\n"
                "  - Implemented CAN, LIN, and Ethernet communication stacks\n"
                "  - Wrote Python test harnesses for HIL simulation, reducing test time 40%\n\n"
                "Firmware Engineer — IoT Startup, Houston, TX (2017 – 2020)\n"
                "  - Built FreeRTOS-based firmware for Bluetooth LE sensor nodes\n"
                "  - Optimised power consumption, extending battery life 3x"
            ),
            "Education": "B.S. Electrical and Computer Engineering — Rice University (2017)",
            "Skills": (
                "Languages: C, C++, Python, Assembly (ARM)\n"
                "RTOS: FreeRTOS, Zephyr, AUTOSAR\n"
                "Protocols: CAN, LIN, I2C, SPI, UART, Bluetooth LE, MQTT\n"
                "Tools: GDB, OpenOCD, JTAG, Segger J-Link, MATLAB/Simulink"
            ),
        },
    },
]


def main() -> None:
    print("Generating sample DOCX resumes...")
    for resume in DOCX_RESUMES:
        create_docx_resume(resume["filename"], resume["name"], resume["sections"])

    print("\nGenerating sample PDF resumes...")
    for resume in PDF_RESUMES:
        create_pdf_resume(resume["filename"], resume["name"], resume["sections"])

    print("\nDone. All sample resumes are in the 'resumes/' directory.")
    print("\nFiles created:")
    for f in sorted((RESUMES_DIR).iterdir()):
        size = f.stat().st_size
        print(f"  {f.name:45s}  {size:>8,} bytes")


if __name__ == "__main__":
    main()
