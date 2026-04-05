from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime
import os
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__, template_folder=os.path.join(os.getcwd(), "templates"))

# 🔗 카카오페이 링크
KAKAOPAY_LINK = "https://qr.kakaopay.com/FbBtiEm15"

# 📧 이메일 설정
EMAIL_ADDRESS = "ss01063810593@gmail.com"
EMAIL_PASSWORD = "a12a12.."
RECEIVER_EMAIL = "ss01063810593@gmail.com"

# 🔑 관리자 비밀번호
ADMIN_PASSWORD = "1234"

# ✅ DB 생성
def init_db():
    conn = sqlite3.connect("donations.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            amount INTEGER,
            time TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ✅ 이메일 전송
def send_email(name, amount):
    try:
        msg = MIMEText(f"💖 {name}님이 {amount}원 후원 승인되었습니다!")
        msg["Subject"] = "후원 승인 알림"
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = RECEIVER_EMAIL

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        print("이메일 전송 성공")

    except Exception as e:
        print("이메일 에러:", e)

# ✅ 메인 페이지
@app.route("/")
def home():
    return render_template("index.html", kakao_link=KAKAOPAY_LINK)

# ✅ 후원 요청 (대기 상태)
@app.route("/donate", methods=["POST"])
def donate():
    name = request.form.get("name")
    amount = request.form.get("amount")

    if not name or not amount:
        return "입력값 없음", 400

    conn = sqlite3.connect("donations.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO donations (name, amount, time, status) VALUES (?, ?, ?, ?)",
        (name, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "pending")
    )
    conn.commit()
    conn.close()

    return redirect(KAKAOPAY_LINK)

# ✅ 관리자 페이지
@app.route("/admin", methods=["GET", "POST"])
def admin():
    password = request.args.get("pw")

    if password != ADMIN_PASSWORD:
        return "비밀번호 틀림"

    conn = sqlite3.connect("donations.db")
    c = conn.cursor()
    c.execute("SELECT * FROM donations ORDER BY id DESC")
    donations = c.fetchall()
    conn.close()

    return render_template("admin.html", donations=donations, pw=password)

# ✅ 승인 처리
@app.route("/approve/<int:id>")
def approve(id):
    password = request.args.get("pw")

    if password != ADMIN_PASSWORD:
        return "비밀번호 틀림"

    conn = sqlite3.connect("donations.db")
    c = conn.cursor()

    # 해당 후원 가져오기
    c.execute("SELECT name, amount FROM donations WHERE id=?", (id,))
    data = c.fetchone()

    if data:
        name, amount = data

        # 상태 변경
        c.execute("UPDATE donations SET status='approved' WHERE id=?", (id,))
        conn.commit()

        # 이메일 전송
        send_email(name, amount)

    conn.close()

    return redirect(url_for('admin', pw=password))

# ✅ 테스트
@app.route("/test")
def test():
    return "서버 정상 작동 중 😎"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)