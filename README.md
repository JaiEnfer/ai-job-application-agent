# 🚀 AI Job Application Agent  
### Automated Job Search & Application System (Germany / EU Focus)

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green?logo=fastapi)
![Status](https://img.shields.io/badge/Status-Production--Ready-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Automation](https://img.shields.io/badge/Automation-24%2F7-orange)![CI](https://github.com/JaiEnfer/ai-job-application-agent/actions/workflows/python-ci.yml/badge.svg)
---


## 🎯 What This Project Does

Automates the full workflow:
```text
Collect Jobs → Filter → Score → Generate CV → Generate Cover Letter → Apply Queue → Track
```

✔ Runs **24/7**  
✔ Finds **relevant jobs only**  
✔ Generates **tailored applications automatically**  
✔ Keeps **human-in-the-loop for safe submission**

---

## ⚙️ Features

### 🔍 Job Collection
- Arbeitnow (Germany)
- RemoteOK (EU Remote)
- Deduplication enabled

---

### 🧠 Smart Matching
- Score (0–100)
- Boosts junior roles
- Penalizes senior/German-heavy roles

---

### 📄 Tailored CV + Cover Letter
- Generated per job
- Keyword-aware
- ATS-friendly

---

### 📑 PDF Generation

```text
tailored_cv.txt → tailored_cv.pdf
cover_letter.txt → cover_letter.pdf
```


---

### 🖥️ Application Queue

```bash
python -m app.tracking.application_queue
```
- Show jobs

- Open job link

- Access CV & cover letter

- Track status

---

### 🔁 Automation

- Runs every 2 hours (Windows Task Scheduler)

- Fully automated pipeline

---

## 🧩 Architecture

```text
Job Sources → Collector → Scorer → Generator → Queue → Apply
```

---

## 📁 Project Structure

```text
job-application-agent/
│
├── app/
│   ├── automation/
│   ├── cv/
│   ├── db/
│   ├── jobs/
│   ├── letters/
│   ├── tracking/
│   └── main.py
│
├── data/
├── logs/
├── output/
├── docs/
├── .env
├── requirements.txt
└── run_pipeline.bat
```

---

## 🚀 Setup

```bash

git clone https://github.com/your-username/job-application-agent.git
cd job-application-agent
```
Create a **.env** file with
```text
APP_NAME=Job Application Agent
ENV=dev

DATABASE_URL=sqlite:///./data/jobs.db

GEMINI_API_KEY=Your_API_Key

TARGET_COUNTRIES=Germany,Czech Republic,Finland,Lithuania
TARGET_ROLES=Junior Data Scientist,Data Scientist,Junior Machine Learning Engineer,Machine Learning Engineer,ML Engineer
MIN_MATCH_SCORE=70
```

```bash
python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
playwright install

python -m app.db.init_db

```

---

## ▶️ Run

Run pipeline

```sh
python -m app.automation.run_pipeline
```

Start API

```bash
uvicorn app.main:app --reload
```
Run queue

```sh 
python -m app.tracking.application_queue
```

---

## 🧠 How to Apply
1. Run queue
2. Show jobs
3. Open job
4. Upload CV + cover letter
5. Submit
6. Mark applied

---

## ⚠️ Why Not Auto-Apply?

- LinkedIn/Indeed block bots

- Forms differ per company

- Risk of bans

✔ This system:
```text
Automation = preparation
Human = submission
```

---

## 📊 Logs

```text
logs/pipeline.log
```

Tracks all pipeline runs.

---

## 🧪 Output Example

```text
output/applications/
  ├── Company_Role_ID/
      ├── tailored_cv.pdf
      ├── cover_letter.pdf
```

---

## 🌟 Future Work
1. LinkedIn scraping
2. Auto form filling
3. Web dashboard
4. Resume optimization

---

## 👤 Author

Jai Prakash
📍 Berlin, Germany

🔗 LinkedIn: https://www.linkedin.com/in/jai-prakash-data-scientist

💻 GitHub: https://github.com/JaiEnfer

---

## ⭐ Support

If useful:

- Star the repo ⭐

- Share it

- Use it to get interviews 🚀

---