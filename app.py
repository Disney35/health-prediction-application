from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, date
from email_validator import validate_email, EmailNotValidError

from models import db, Patient
from ai_service import generate_health_prediction

app = Flask(__name__)

app.secret_key = "health_prediction_secret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def index():

    patients = Patient.query.all()

    return render_template(
        "index.html",
        patients=patients
    )


@app.route("/add", methods=["GET", "POST"])
def add_patient():

    if request.method == "POST":

        try:

            full_name = request.form["full_name"].strip()

            dob = request.form["dob"]

            email = request.form["email"].strip()

            glucose = float(
                request.form["glucose"]
            )

            haemoglobin = float(
                request.form["haemoglobin"]
            )

            cholesterol = float(
                request.form["cholesterol"]
            )

            validate_email(email)

            dob_date = datetime.strptime(
                dob,
                "%Y-%m-%d"
            ).date()

            if dob_date > date.today():

                flash(
                    "Date of Birth cannot be a future date."
                )

                return redirect("/add")

            remarks = generate_health_prediction(
                glucose,
                haemoglobin,
                cholesterol
            )

            patient = Patient(
                full_name=full_name,
                dob=dob,
                email=email,
                glucose=glucose,
                haemoglobin=haemoglobin,
                cholesterol=cholesterol,
                remarks=remarks
            )

            db.session.add(patient)

            db.session.commit()

            flash(
                "Patient added successfully."
            )

            return redirect("/")

        except EmailNotValidError:

            flash("Invalid Email Address")

            return redirect("/add")

        except ValueError:

            flash("Blood values must be numeric.")

            return redirect("/add")

    return render_template(
        "add_patient.html"
    )


@app.route("/edit/<int:id>",
methods=["GET", "POST"])
def edit_patient(id):

    patient = Patient.query.get_or_404(id)

    if request.method == "POST":

        try:

            patient.full_name = request.form["full_name"]

            patient.dob = request.form["dob"]

            patient.email = request.form["email"]

            patient.glucose = float(
                request.form["glucose"]
            )

            patient.haemoglobin = float(
                request.form["haemoglobin"]
            )

            patient.cholesterol = float(
                request.form["cholesterol"]
            )

            validate_email(patient.email)

            patient.remarks = (
                generate_health_prediction(
                    patient.glucose,
                    patient.haemoglobin,
                    patient.cholesterol
                )
            )

            db.session.commit()

            flash(
                "Patient updated successfully."
            )

            return redirect("/")

        except Exception as e:

            flash(str(e))

            return redirect(
                f"/edit/{id}"
            )

    return render_template(
        "edit_patient.html",
        patient=patient
    )


@app.route("/delete/<int:id>")
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)

    db.session.commit()

    flash(
        "Patient deleted successfully."
    )

    return redirect("/")


if __name__ == "__main__":

    app.run(debug=True)