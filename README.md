# CPUT Residence Student Portal

A web app that moves residence paperwork online for students at the CPUT Bellville
Campus. Students register with their residence and room number, log in, check in with
their documents and a room items checklist, and report maintenance problems with a picture.

Built as a portfolio project with made-up demo data only.

## Status
- Done: registration, login, check-in (document upload and room items checklist),
  report a maintenance issue (item, description, optional picture, status "Sent")
- Planned: sign out of residence, storage form, house parent/RSA code to witness forms,
  and a house parent view of reported issues

## Tools
Python (Flask), PostgreSQL, HTML/CSS

## Features
- Registration with a residence list and a typed room number such as V01 or W205
- A 9-digit student number, and an email that must be `studentnumber@mycput.ac.za`
- Login with email, password and room number
- Passwords stored as hashes, never as plain text
- Uploads limited to PDF, JPG and PNG up to 5 MB, saved under random file names;
  only the file path is stored in the database
- Check-in form: proof of registration, proof of residence and a checklist of room items
- Issue report: item, description, optional picture, saved with the status "Sent"

## How to run
1. Create a PostgreSQL database called `residence_portal`
2. Run `schema.sql` in pgAdmin or psql
3. Copy `.env.example` to `.env` and fill in your database details
4. Unzip static & templates folders, and open them.
5. Install the libraries: `pip install -r requirements.txt`
6. Start the app: `python app.py`, then open http://127.0.0.1:5000

## Demo account
No accounts are included. Register one on the registration page with made-up details,
for example student number `100000001` and email `100000001@mycput.ac.za`.

## Notes
- This is a demo. A real deployment would need university approval, secure hosting and
  compliance with POPIA, and would verify student numbers against official records.
- Room numbers are typed by the student and are not checked against room allocations.

## Screenshots
![Login](screenshot-login.png)
![Register](screenshot-register.png)
![Dashboard](screenshot-dashboard.png)
![Check-in](screenshot-checkin.png)
![Report an issue](screenshot-report.png)
