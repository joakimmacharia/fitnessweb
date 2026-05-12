import sqlite3
from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = 'secret123'

# DATABASE SETUP
def init_db():
    conn = sqlite3.connect('fitness.db')
    c = conn.cursor()

    # users table
    c.execute('''CREATE TABLE IF NOT EXISTS users(
        username TEXT,
        password TEXT
    )''')

    # workouts table
    c.execute('''CREATE TABLE IF NOT EXISTS workouts(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        exercise TEXT,
        reps INTEGER
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS goals(
              username TEXT,
              goal TEXT
              )''')

    conn.commit()
    conn.close()

init_db()

# ROUTES
@app.route('/')
def home():
    return render_template('index.html')


# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('fitness.db')
        c = conn.cursor()

        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()

        conn.close()

        if user:
            session['user'] = username
            return redirect('/dashboard')
        else:
            return "Invalid Credentials ❌"

    return render_template('login.html')


# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('fitness.db')
        c = conn.cursor()

        c.execute("INSERT INTO users VALUES (?, ?)", (username, password))

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')
# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if 'user' in session:
        username = session['user']

        conn = sqlite3.connect('fitness.db')   
        c = conn.cursor()

        c.execute("SELECT id, exercise, reps FROM workouts WHERE username=?", (username,))
        workouts = c.fetchall()

        total_workouts = len(workouts)

        c.execute("SELECT SUM(reps) FROM workouts where username=?", (username,))
        total_reps = c.fetchone()[0]

        c.execute("SELECT goal FROM goals WHERE username=?", (username,))
        goal_data = c.fetchone()

        goal = goal_data[0] if goal_data else None

        conn.close()

        return render_template('dashboard.html', username=username, workouts=workouts,total_workouts=total_workouts,
                            total_reps=total_reps or 0,goal=goal)
    else:
        return redirect('/login')
    
@app.route('/delete/<int:id>')
def delete_workout(id):
    if 'user' in session:
        conn = sqlite3.connect('fitness.db')
        c = conn.cursor()

        c.execute("DELETE FROM workouts WHERE id=?", (id,))

        conn.commit()
        conn.close()

        return redirect('/dashboard')
    else:
        return redirect('/login')

# ADD WORKOUT
@app.route('/add_workout', methods=['POST'])
def add_workout():
    if 'user' in session:
        exercise = request.form['exercise']
        reps = request.form['reps']
        username = session['user']

        conn = sqlite3.connect('fitness.db')
        c = conn.cursor()

        c.execute("INSERT INTO workouts (username,exercise,reps)VALUES (?, ?, ?)", (username, exercise, reps))

        conn.commit()
        conn.close()

        return redirect('/dashboard')
    else:
        return redirect('/login')
    
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_workout(id):
    if 'user' in session:
        conn = sqlite3.connect('fitness.db') 
        c = conn.cursor()  

        if request.method == 'POST':
            exercise = request.form['exercise']
            reps = request.form['reps']

            c.execute("UPDATE workouts SET exercise=?, reps=? WHERE id=?", (exercise, reps, id))

            conn.commit() 
            conn.close()

            return redirect('/dashboard')
        
        c.execute("SELECT exercise, reps FROM workouts WHERE id=?", (id,))
        workout = c.fetchone()
        conn.close()

        return render_template('edit.html', workout=workout)
    else:
        return redirect('/login')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

@app.route('/set_goal', methods=['POST'])
def set_goal():
    if 'user' in session:
        if request.method == 'POST':
            goal = request.form['goal']
            username = session['user']

            conn = sqlite3.connect('fitness.db')
            c = conn.cursor()

            c.execute("DELETE FROM goals WHERE username=?", (username,))

            c.execute("INSERT INTO goals (username, goal) VALUES (?, ?)", (username, goal))

            conn.commit()
            conn.close()

            return redirect('/dashboard')

        return render_template('set_goal.html')
    else:
        return redirect('/login')
   @app.route('/profile')
def profile():
    if 'user' in session:
        username = session['user']

        conn = sqlite3.connect('fitness.db')
        c = conn.cursor()

        # total workouts
        c.execute("SELECT COUNT(*) FROM workouts WHERE username=?", (username,))
        total_workouts = c.fetchone()[0]

        # total reps
        c.execute("SELECT SUM(reps) FROM workouts WHERE username=?", (username,))
        total_reps = c.fetchone()[0] or 0

        # goal
        c.execute("SELECT goal FROM goals WHERE username=?", (username,))
        goal_data = c.fetchone()
        goal = goal_data[0] if goal_data else 0

        conn.close()

        return render_template(
            'profile.html',
            username=username,
            total_workouts=total_workouts,
            total_reps=total_reps,
            goal=goal
        )
    else:
        return redirect('/login')
# RUN APP
if __name__ == '__main__':
    app.run(debug=True)