"""Generate fake sample resumes (3 PDFs + 1 DOCX) for testing.

    python generate_samples.py

Requires PyMuPDF (fitz) and python-docx (installed with the backend).
The layout (NAME / contact / SUMMARY / SKILLS / EXPERIENCE / EDUCATION) is the
one the offline heuristic parser understands.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

RESUMES = [
    {
        "filename": "jane_doe.pdf",
        "text": """Jane Doe
jane.doe@example.com | (415) 555-0142 | San Francisco, CA

SUMMARY
Senior backend engineer with 8 years building scalable, reliable distributed
systems and payment platforms. Passionate about clean APIs and observability.

SKILLS
Python, FastAPI, Django, PostgreSQL, Redis, Docker, Kubernetes, AWS, REST APIs,
Celery, pytest, CI/CD

EXPERIENCE
Senior Software Engineer - Acme Corp (2020-2023)
Led a team of five building a payments platform processing $2B per year.
Cut p99 API latency 40% via caching and query optimization.
Software Engineer - Beta Inc (2017-2020)
Built Python microservices and REST APIs on AWS.
Owned the billing service and its Postgres data model.

EDUCATION
B.S. Computer Science - Massachusetts Institute of Technology (2017)
""",
    },
    {
        "filename": "raj_patel.pdf",
        "text": """Raj Patel
raj.patel@example.com | (206) 555-0193 | Seattle, WA

SUMMARY
Machine learning engineer focused on NLP and recommendation systems. Ships
models end to end, from data pipelines to production serving.

SKILLS
Python, PyTorch, TensorFlow, scikit-learn, NLP, Machine Learning, Pandas, NumPy,
SQL, Spark, AWS, Docker

EXPERIENCE
Machine Learning Engineer - DataWorks (2019-2023)
Built an NLP pipeline for document classification at 95% accuracy.
Deployed PyTorch models with TorchServe on Kubernetes.
Data Scientist - Insight Analytics (2016-2019)
Developed recommendation models improving click-through rate by 18%.

EDUCATION
M.S. Data Science - University of Washington (2016)
B.Tech Computer Engineering - IIT Bombay (2014)
""",
    },
    {
        "filename": "maria_garcia.pdf",
        "text": """Maria Garcia
maria.garcia@example.com | (312) 555-0176 | Chicago, IL

SUMMARY
Frontend engineer who loves building accessible, performant user interfaces with
React and TypeScript.

SKILLS
JavaScript, TypeScript, React, Redux, HTML, CSS, Next.js, Jest, Webpack, GraphQL,
Figma, REST APIs

EXPERIENCE
Senior Frontend Engineer - Pixel Labs (2021-2023)
Rebuilt the design system in React and TypeScript, cutting bundle size 30%.
Improved Lighthouse performance score from 62 to 94.
Frontend Developer - Webify (2018-2021)
Shipped responsive React apps and a reusable component library.

EDUCATION
B.A. Computer Science - University of Illinois (2018)
""",
    },
    {
        "filename": "sam_lee.docx",
        "text": """Sam Lee
sam.lee@example.com | (646) 555-0110 | New York, NY

SUMMARY
DevOps and platform engineer specializing in cloud infrastructure, CI/CD, and
Kubernetes at scale.

SKILLS
AWS, Terraform, Kubernetes, Docker, Python, Go, CI/CD, Prometheus, Grafana,
Linux, Ansible, PostgreSQL

EXPERIENCE
Platform Engineer - CloudScale (2020-2023)
Managed 200+ node Kubernetes clusters across three regions.
Built Terraform modules and GitOps pipelines reducing deploy time 70%.
Site Reliability Engineer - Streamly (2017-2020)
Cut incident MTTR 50% with better alerting on Prometheus and Grafana.

EDUCATION
B.S. Information Systems - New York University (2017)
""",
    },
]


def make_pdf(text: str, path: Path):
    import fitz  # PyMuPDF

    doc = fitz.open()
    page = doc.new_page()
    rect = fitz.Rect(50, 50, 545, 780)
    page.insert_textbox(rect, text, fontsize=10.5, fontname="helv", lineheight=1.25)
    doc.save(str(path))
    doc.close()


def make_docx(text: str, path: Path):
    from docx import Document

    document = Document()
    for line in text.split("\n"):
        document.add_paragraph(line)
    document.save(str(path))


def main():
    for r in RESUMES:
        path = HERE / r["filename"]
        if r["filename"].endswith(".pdf"):
            make_pdf(r["text"], path)
        else:
            make_docx(r["text"], path)
        print(f"wrote {path.name}")


if __name__ == "__main__":
    main()
