from flask import Flask, render_template, request, redirect, url_for, session
import pickle
import mysql.connector

app = Flask(__name__)

# =====================================
# SECRET KEY
# =====================================

app.secret_key = "raj_ml_secret"

# =====================================
# LOAD MODEL
# =====================================

model = pickle.load(open("model.pkl", "rb"))

# =====================================
# OPTIONAL LABEL ENCODER
# =====================================

try:

    l = pickle.load(open("label_encoder.pkl", "rb"))

except:

    l = None

# =====================================
# MYSQL CONNECTION
# =====================================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="ml_project"
)

cursor = db.cursor()

# =====================================
# LOGIN PAGE
# =====================================

@app.route('/login')
def login():

    return render_template(
        "login.html"
    )

# =====================================
# LOGIN CHECK
# =====================================

@app.route('/login_check', methods=['POST'])
def login_check():

    username = request.form['username']
    password = request.form['password']

    # DEMO LOGIN

    if username == "admin" and password == "1234":

        session['user'] = username

        return redirect(url_for('home'))

    else:

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

# =====================================
# LOGOUT
# =====================================

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect(url_for('login'))

# =====================================
# HOME PAGE
# =====================================

@app.route('/')
def home():

    # LOGIN CHECK

    if 'user' not in session:

        return redirect(url_for('login'))

    return render_template(
        "index.html",
        prediction="Waiting..."
    )

# =====================================
# PREDICT ROUTE
# =====================================

@app.route('/predict', methods=['POST'])
def predict():

    try:

        # LOGIN CHECK

        if 'user' not in session:

            return redirect(url_for('login'))

        # =====================================
        # FORM DATA
        # =====================================

        name = request.form['name']

        contact = request.form['contact']

        rating = int(request.form['rating'])

        total_time = int(request.form['time'])

        # =====================================
        # MODEL INPUT
        # =====================================

        inp = [[rating, total_time]]

        # =====================================
        # MODEL PREDICTION
        # =====================================

        pre = model.predict(inp)

        print("MODEL OUTPUT :", pre)

        # =====================================
        # LABEL ENCODER
        # =====================================

        if l:

            last = l.inverse_transform([pre[0]])[0]

        else:

            last = pre[0]

        # STRING CONVERT

        last = str(last)

        print("FINAL PREDICTION :", last)

        # =====================================
        # DATABASE SAVE
        # =====================================

        sql = """
        INSERT INTO predictions
        (name, contact, rating, total_time, prediction)
        VALUES (%s,%s,%s,%s,%s)
        """

        values = (
            name,
            contact,
            rating,
            total_time,
            last
        )

        cursor.execute(sql, values)

        db.commit()

        # =====================================
        # RETURN HTML
        # =====================================

        return render_template(
            "index.html",
            prediction=last
        )

    except Exception as e:

        print("ERROR :", e)

        return render_template(
            "index.html",
            prediction="Prediction Failed"
        )

# =====================================
# RUN APP
# =====================================

if __name__ == "__main__":

    app.run(debug=True)