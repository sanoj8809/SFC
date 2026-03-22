from flask import Flask, render_template, request, jsonify
import hashlib, os, sqlite3

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ================= DB =================
def init_db():
    conn = sqlite3.connect("scans.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS scans
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  filename TEXT,
                  hash TEXT,
                  result TEXT)''')
    conn.commit()
    conn.close()

# ================= HASH =================
def generate_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(4096)
            if not chunk:
                break
            sha256.update(chunk)
    return sha256.hexdigest()

# ================= FILE SECURITY CHECK =================
def check_file_security(filepath, filename):
    ext = filename.split(".")[-1].lower()
    size = os.path.getsize(filepath)

    dangerous_extensions = ["exe", "bat", "cmd", "sh"]
    suspicious_extensions = ["zip", "rar"]

    if ext in dangerous_extensions:
        return "Dangerous ❌ (Executable file)"

    if ext in suspicious_extensions:
        return "Suspicious ⚠️ (Compressed file)"

    if size > 5 * 1024 * 1024:
        return "Suspicious ⚠️ (Large file)"

    return "Safe ✅"

# ================= ROUTES =================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("scans.db")
    c = conn.cursor()
    c.execute("SELECT * FROM scans ORDER BY id DESC")
    data = c.fetchall()
    conn.close()
    return render_template("dashboard.html", scans=data)

@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    try:
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        # Hash
        file_hash = generate_hash(filepath)

        # Security Check
        result = check_file_security(filepath, file.filename)

        # Save to DB
        conn = sqlite3.connect("scans.db")
        c = conn.cursor()
        c.execute("INSERT INTO scans (filename, hash, result) VALUES (?, ?, ?)",
                  (file.filename, file_hash, result))
        conn.commit()
        conn.close()

        return jsonify({
            "filename": file.filename,
            "hash": file_hash,
            "status": result
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= RUN =================
if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True)