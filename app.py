from flask import Flask, render_template, request, session, redirect
import sqlite3

app = Flask(__name__)
app.secret_key = "skillbridge_secret_key"

# Home Page
@app.route("/")
def home():

    if "username" not in session:
        return redirect("/login")

    return render_template("index.html")


# Register Page
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("skillbridge.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (fullname, email, password) VALUES (?, ?, ?)",
            (fullname, email, password)
        )

        conn.commit()
        conn.close()

        return "Registration Successful!"

    return render_template("register.html")


# Login Page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("skillbridge.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            session["username"] = user[1]
            session["email"] = user[2]
            return render_template("dashboard.html", username=session["username"])
        else:
            return "Invalid Email or Password!"

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect("/login")
    return render_template("dashboard.html", username=session.get("username"))


# Profile
@app.route("/profile")
def profile():

    if "username" not in session:
        return redirect("/login")

    email = session.get("email")

    conn = sqlite3.connect("skillbridge.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT fullname, email, bio
        FROM users
        WHERE email=?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    return render_template("profile.html", user=user)


# Edit Profile
@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    if "username" not in session:
        return redirect("/login")

    current_email = session.get("email")

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        bio = request.form["bio"]

        conn = sqlite3.connect("skillbridge.db")
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE users
                SET fullname=?, email=?, bio=?
                WHERE email=?
            """, (fullname, email, bio, current_email))

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "This email is already registered."

        conn.close()

        session["username"] = fullname
        session["email"] = email

        return redirect("/profile")

    return render_template("edit-profile.html")   

# Add Skill
@app.route("/add-skill", methods=["GET", "POST"])
def add_skill():
    
    if "username" not in session:
     return redirect("/login")

    if request.method == "POST":

        offered_skill = request.form["offered_skill"]
        wanted_skill = request.form["wanted_skill"]
        level = request.form["level"]
        description = request.form["description"]

        username = session.get("username")

        conn = sqlite3.connect("skillbridge.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO skills
        (username, offered_skill, wanted_skill)
        VALUES (?, ?, ?)
        """, (username, offered_skill, wanted_skill))

        conn.commit()
        conn.close()

        return "Skills Saved Successfully!"

    return render_template("add-skill.html")

# Search
@app.route("/search", methods=["GET", "POST"])
def search():
    if "username" not in session:
      return redirect("/login")

    results = []

    if request.method == "POST":
        skill = request.form["skill"]

        conn = sqlite3.connect("skillbridge.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT username, offered_skill, wanted_skill
            FROM skills
            WHERE offered_skill LIKE ?
        """, ('%' + skill + '%',))

        results = cursor.fetchall()

        conn.close()

    return render_template("search.html", results=results)


# Requests
@app.route("/request")
def requests():
    if "username" not in session:
     return redirect("/login")

    username = session.get("username")

    conn = sqlite3.connect("skillbridge.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id,sender, skill, status
        FROM requests
        WHERE receiver=?
    """, (username,))

    requests_data = cursor.fetchall()

    conn.close()

    return render_template("request.html", requests_data=requests_data)


# Feedback
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if "username" not in session:
      return redirect("/login")

    if request.method == "POST":

        username = session.get("username")

        if not username:
            return "Please login first to submit feedback."

        partner = request.form["partner"]
        rating = request.form["rating"]
        review = request.form["review"]

        conn = sqlite3.connect("skillbridge.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO feedback
            (username, partner, rating, review)
            VALUES (?, ?, ?, ?)
        """, (username, partner, rating, review))

        conn.commit()
        conn.close()

        return redirect("/feedback")

    conn = sqlite3.connect("skillbridge.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, partner, rating, review
        FROM feedback
    """)

    feedback_data = cursor.fetchall()

    conn.close()

    return render_template("feedback.html", feedback_data=feedback_data)

# Chat
@app.route("/chat")
def chat():
    return render_template("chat.html")


# Notification
@app.route("/notification")
def notifications():
    return render_template("notification.html")


# About
@app.route("/about")
def about():
    return render_template("about.html")


# Contact
@app.route("/contact")
def contact():
    return render_template("contact.html")

# Send Request
# Send Request
@app.route("/send-request", methods=["POST"])
def send_request():

    sender = session.get("username")

    if not sender:
        return "Please login first before sending request."

    receiver = request.form["receiver"]
    skill = request.form["skill"]

    conn = sqlite3.connect("skillbridge.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO requests
        (sender, receiver, skill)
        VALUES (?, ?, ?)
    """, (sender, receiver, skill))

    conn.commit()
    conn.close()

    return "Request Sent Successfully!"



# Update Request
# Update Request
@app.route("/update-request", methods=["POST"])
def update_request():

    request_id = request.form["request_id"]
    status = request.form["status"]

    conn = sqlite3.connect("skillbridge.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE requests
        SET status=?
        WHERE id=?
    """, (status, request_id))

    conn.commit()
    conn.close()

    return redirect("/request")


# Logout
@app.route("/logout")
def logout():
    session.clear()
    return render_template("index.html")



if __name__ == "__main__":
    app.run(debug=True)