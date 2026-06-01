# 🎓 Online Assessment Portal — CVRU

> **Developed by Sunny Kumar** | B.Tech CSE | Dr. C.V. Raman University, Vaishali, Bihar | 2026

A full-stack online examination portal built with Django for Dr. C.V. Raman University.

## ✨ Features
- Multi-role system: Student, Faculty, Admin
- Anti-cheat detection (window switch tracking + auto email to professor)
- Auto-grading with parent SMS/email notification
- Semester-wise leaderboard
- Exam time-window enforcement
- Argon2 password hashing (industry standard security)

## 🛠️ Tech Stack
- **Backend:** Python, Django
- **Database:** MySQL / SQLite
- **Frontend:** HTML, CSS, Bootstrap
- **Libraries:** Pandas, OpenCV (Smart Attendance), Twilio API

## ⚙️ Setup Instructions
1. Clone the repo
2. Create `.env` file using `.env.example` as template
3. Install dependencies: `pip install -r requirements.txt`
4. Run migrations: `python manage.py migrate`
5. Start server: `python manage.py runserver`

## 📄 License
This project is licensed under the MIT License.
Copyright (c) 2026 Sunny Kumar — See LICENSE file for details.
