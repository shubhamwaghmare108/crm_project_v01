from flask import Flask, render_template, request, redirect, session, flash
import pymysql
from pymysql import MySQLError
import logging
from config import DB_CONFIG
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = 'super_secret'
@app.after_request
def add_header(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# ---------------------------------------------------
# Logging Configuration
# ---------------------------------------------------
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# ---------------------------------------------------
# Database Connection
# ---------------------------------------------------
def get_db():
    try:
        return pymysql.connect(**DB_CONFIG)
    except MySQLError as e:
        logging.error(f"Database Connection Error: {e}")
        return None

# ---------------------------------------------------
# Home Page
# ---------------------------------------------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------------------------------------------
# Contact Form Insert
# ---------------------------------------------------
@app.route('/contact', methods=['POST'])
def contact():

    db = get_db()

    if not db:
        flash("Database connection failed", "danger")
        return redirect('/')

    try:
        data = request.form
        cursor = db.cursor()

        cursor.execute("""
            INSERT INTO contacts(name,email,number,message)
            VALUES(%s,%s,%s,%s)
        """, (
            data['name'],
            data['email'],
            data['phone'],
            data['message']
        ))

        db.commit()
        flash("Contact submitted successfully", "success")
        logging.info("New contact inserted")

    except Exception as e:
        db.rollback()
        logging.error(f"Insert Error: {e}")
        flash("Failed to submit contact", "danger")

    finally:
        db.close()

    return redirect('/')

# ---------------------------------------------------
# Admin Login
# ---------------------------------------------------
@app.route('/admin', methods=['GET', 'POST'])
def admin_login():

    # Already logged in
    if session.get('admin'):
        return redirect('/admin/dashboard')

    if request.method == 'POST':

        db = get_db()

        if not db:
            flash("Database connection failed", "danger")
            return redirect('/admin')

        try:
            username = request.form['username']
            password = request.form['password']

            cursor = db.cursor()

            cursor.execute(
                "SELECT * FROM users WHERE username=%s",
                (username,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(user['password'], password):

                session['admin'] = True
                session['user_id'] = user['user_id']
                session['username'] = user['username']

                flash("Login successful", "success")
                return redirect('/admin/dashboard')

            flash("Invalid credentials", "danger")

        except Exception as e:
            flash("Login failed", "danger")

        finally:
            db.close()

    return render_template('admin_login.html')

# ---------------------------------------------------
# Dashboard
# ---------------------------------------------------
@app.route('/admin/dashboard')
def dashboard():

    if not session.get('admin'):
        return redirect('/admin')

    db = get_db()

    if not db:
        flash("Database connection failed", "danger")
        return redirect('/admin')

    try:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM contacts ORDER BY id DESC")
        contacts = cursor.fetchall()

    except Exception as e:
        logging.error(f"Dashboard Error: {e}")
        flash("Unable to load dashboard", "danger")
        contacts = []

    finally:
        db.close()

    return render_template('admin_dashboard.html', contacts=contacts)

# ---------------------------------------------------
# Update Contact
# ---------------------------------------------------
@app.route('/admin/update/<int:id>', methods=['GET', 'POST'])
def update_contact(id):

    if not session.get('admin'):
        return redirect('/admin')

    db = get_db()

    if not db:
        flash("Database connection failed", "danger")
        return redirect('/admin/dashboard')

    try:
        cursor = db.cursor()

        if request.method == 'POST':

            data = request.form

            # Pass user to trigger
            cursor.execute(
                "SET @logged_user = %s",
                (session['username'],)
            )

            cursor.execute("""
                UPDATE contacts
                SET name=%s,
                    email=%s,
                    number=%s,
                    message=%s
                WHERE id=%s
            """, (
                data['name'],
                data['email'],
                data['phone'],
                data['message'],
                id
            ))

            db.commit()

            flash("Contact updated successfully", "success")
            logging.info(f"Contact updated ID: {id}")

            return redirect('/admin/dashboard')

        cursor.execute(
            "SELECT * FROM contacts WHERE id=%s",
            (id,)
        )

        contact = cursor.fetchone()

    except Exception as e:
        db.rollback()
        logging.error(f"Update Error: {e}")
        flash("Failed to update contact", "danger")
        return redirect('/admin/dashboard')

    finally:
        db.close()

    return render_template(
        'update_contact.html',
        contact=contact
    )

# ---------------------------------------------------
# Delete Contact
# ---------------------------------------------------
@app.route('/admin/delete/<int:id>')
def delete_contact(id):

    if not session.get('admin'):
        return redirect('/admin')

    db = get_db()

    if not db:
        flash("Database connection failed", "danger")
        return redirect('/admin/dashboard')

    try:
        cursor = db.cursor()

        # Pass user to trigger
        cursor.execute(
            "SET @logged_user = %s",
            (session['username'],)
        )

        cursor.execute(
            "DELETE FROM contacts WHERE id=%s",
            (id,)
        )

        db.commit()

        flash("Contact deleted successfully", "success")
        logging.info(f"Contact deleted ID: {id}")

    except Exception as e:
        db.rollback()
        logging.error(f"Delete Error: {e}")
        flash("Failed to delete contact", "danger")

    finally:
        db.close()

    return redirect('/admin/dashboard')

# ---------------------------------------------------
# Logout
# ---------------------------------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully", "info")
    return redirect('/admin')

# ---------------------------------------------------
# Error Pages
# ---------------------------------------------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html"), 500

# ---------------------------------------------------
# Run App
# ---------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)
