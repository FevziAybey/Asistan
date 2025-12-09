from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
import threading
import time

app = FastAPI()

# -----------------------------
# Global not listesi
# -----------------------------
notes = []

# -----------------------------
# Gönderici mail bilgileri
# -----------------------------
SENDER_EMAIL = "artemisasistan@gmail.com"
APP_PASSWORD = "fvtobbcedvzrgzfx"
RECEIVER_EMAIL = "fevziaybey07@gmail.com"


# -----------------------------
# E-mail gönderme fonksiyonu
# -----------------------------
def send_mail(title, content):
    try:
        msg = MIMEText(content)
        msg["Subject"] = title
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECEIVER_EMAIL

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())

        print("Mail gönderildi:", title)

    except Exception as e:
        print("Mail gönderilemedi:", e)


# -----------------------------
# Hatırlatma işçisi (thread)
# -----------------------------
def reminder_worker():
    while True:
        now = datetime.now()
        for note in notes[:]:
            if note["remind_at"] and now >= note["remind_at"]:
                send_mail(note["title"], note["content"])
                notes.remove(note)
        time.sleep(5)

threading.Thread(target=reminder_worker, daemon=True).start()


# -----------------------------
# HTML Arayüz
# -----------------------------
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Not Sistemi</title>
    <style>
        body { font-family: Arial; margin: 30px; }
        input, textarea { width: 300px; padding: 5px; }
        button { padding: 8px 16px; margin-top: 10px; }
        .note-box {
            background: #f1f1f1;
            padding: 10px;
            margin-bottom: 10px;
            border-radius: 6px;
        }
    </style>
</head>
<body>

<h1>Not Sistemi</h1>

<form action="/add" method="post">

    <label>Başlık:</label><br>
    <input type="text" name="title" required><br><br>

    <label>İçerik:</label><br>
    <textarea name="content" required></textarea><br><br>

    <label>Hatırlatma Zamanı:</label><br>
    <input type="datetime-local" name="remind_at"><br><br>

    <button type="submit">Kaydet</button>
</form>

<hr>

<h2>Kayıtlı Notlar</h2>

{notes_html}

</body>
</html>
"""


# -----------------------------
# Ana sayfa
# -----------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    html_notes = ""

    for n in notes:
        html_notes += f"""
        <div class="note-box">
            <b>{n['title']}</b><br>
            {n['content']}<br>
            <small>Hatırlatma: {n['remind_at']}</small>
        </div>
        """

    return HTML_PAGE.replace("{notes_html}", html_notes)


# -----------------------------
# Not ekleme endpoint
# -----------------------------
@app.post("/add")
def add_note(
    title: str = Form(...),
    content: str = Form(...),
    remind_at: str = Form(None)
):
    remind_time = None
    if remind_at:
        remind_time = datetime.strptime(remind_at, "%Y-%m-%dT%H:%M")

    notes.append({
        "title": title,
        "content": content,
        "remind_at": remind_time
    })

    return HTMLResponse(
        "<h3>Not Kaydedildi!</h3><br><a href='/'>Geri Dön</a>"
    )
