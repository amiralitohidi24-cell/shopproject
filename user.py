import json
from pathlib import Path
from flask import request, flash
from werkzeug.security import generate_password_hash, check_password_hash

DATA = Path(__file__).parent

def read_json(filename, default):
    try:
        with (DATA / filename).open("r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def write_json(filename, data):
    with (DATA / filename).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

class User:
    def signup(self, username, password):
        username = username.strip()
        if not username or not password:
            return False
        users = read_json("users.json", [])
        if any(u.get("username", "").lower() == username.lower() for u in users):
            return False
        users.append({
            "username": username,
            "password": generate_password_hash(password)
        })
        write_json("users.json", users)
        return True

    def signup_request(self):
        if request.method != "POST":
            return False
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if self.signup(username, password):
            flash("ثبت‌نام با موفقیت انجام شد. حالا وارد شوید.", "success")
            return True
        flash("نام کاربری و رمز عبور نباید خالی باشند و نام کاربری نباید تکراری باشد.", "error")
        return False

    def login(self, username, password):
        users = read_json("users.json", [])
        for user in users:
            if user.get("username") == username:
                saved = user.get("password", "")
                if saved.startswith("pbkdf2:") or saved.startswith("scrypt:"):
                    return username if check_password_hash(saved, password) else None
                return username if saved == password else None
        return None

    def login_request(self):
        if request.method != "POST":
            return None
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        result = self.login(username, password)
        if not result:
            flash("نام کاربری یا رمز عبور اشتباه است.", "error")
        return result
