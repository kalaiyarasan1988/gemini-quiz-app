# 🧠 Gemini Quiz Generator

A simple **Flask web app** that generates **multiple-choice quizzes** from either:
- A **topic** (e.g., "Neural Networks Basics"), or  
- An **uploaded PDF** (e.g., a lecture slide or article)  

The app uses the **Google Gemini API** in **JSON Mode** to ensure well-structured MCQs with answers and explanations.  

---

## ✨ Features
- 🔹 Generate quizzes from **topic or PDF**  
- 🔹 Choose difficulty (beginner / intermediate / advanced)  
- 🔹 Select number of questions  
- 🔹 Automatic grading with explanations  
- 🔹 Clean UI (PicoCSS)  
- 🔹 Session-based state, no database needed  

---

## 📂 Project Structure

```
gemini-quiz/
├─ app.py               # Flask app (main logic)
├─ requirements.txt     # Dependencies
├─ README.md            # This file
├─ templates/
│  ├─ index.html        # Homepage (form)
│  └─ quiz.html         # Quiz UI
└─ uploads/             # Uploaded PDFs
```

---

## 🔑 Prerequisites

1. **Python 3.10+**  
2. **Google Gemini API Key** (get from [Google AI Studio](https://aistudio.google.com/))  

Save your API key in a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

---

## ⚙️ Setup & Run

Clone the repo (or copy files):

```bash
git clone https://github.com/yourname/gemini-quiz.git
cd gemini-quiz
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the Flask app:

```bash
python app.py
```

Open in your browser:  
👉 [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 🖼️ Demo Flow

1. Enter a **topic** (e.g., "Linear Regression") or upload a **PDF**  
2. Select difficulty + number of questions  
3. Click **Generate Quiz**  
4. Answer questions, submit, and view your **score + explanations**  

---

## 🚀 Deployment

### Run with Gunicorn
```bash
gunicorn -w 4 app:app
```

### Docker (optional)
Create `Dockerfile` (if needed):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]
```

Build & run:
```bash
docker build -t gemini-quiz .
docker run -p 5000:5000 gemini-quiz
```

---

## 🛠️ Tech Stack
- [Flask](https://flask.palletsprojects.com/) – lightweight Python web framework  
- [Google Gemini API](https://ai.google.dev/) – text & multimodal LLMs  
- [pypdf](https://pypi.org/project/pypdf/) – PDF text extraction  
- [PicoCSS](https://picocss.com/) – minimal, clean CSS  

---

## 🧩 Future Enhancements
- Shuffle options per user  
- Upload **multiple PDFs** and quiz across them  
- Difficulty adaptive quizzes  
- RAG-style pipeline (split PDFs, index, context-limited quiz)  
- Deploy on AWS EC2 with HTTPS  

---

## 📜 License
MIT License – free to use, modify, and share.  

---

## 🙌 Acknowledgments
- Google Gemini team for the [Gemini API](https://ai.google.dev/)  
- [PicoCSS](https://picocss.com/) for the UI framework  
