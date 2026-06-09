from flask import Flask, redirect, url_for, send_from_directory, Response
from flask import render_template
from flask import request, flash
from main import post_processor
from dotenv import load_dotenv
from markdown import markdown
import os
import sys

load_dotenv()

'''
Flask web server for the Instagram scraper GUI.
Routes:
  /home          — Landing page with branding and "Start scraping" button
  /scraping      — Form to enter login creds, target account, and post range
  /result        — Displays the scraped markdown rendered as HTML
  /images/<path> — Serves downloaded images for inline display
  /download      — Returns the raw markdown as a downloadable file
'''

if getattr(sys, 'frozen', False):
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    static_folder = os.path.join(sys._MEIPASS, 'static')
    app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
else:
    app = Flask(__name__)


app.secret_key = os.urandom(24).hex()


@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/scraping", methods=["GET", "POST"])
def scraping():
    account = post_from = post_to = None
    base_output_dir = "results"
    threshold = float(os.getenv("OCR_THRESHOLD", "0.6"))
    if request.method == "POST":
        account = request.form['account']
        post_from = request.form['post_from']
        post_to = request.form['post_to']
        username = request.form['username']
        password = request.form['password']
        two_factor_code = request.form['two_factor_code']
        try:
            latest_result= post_processor(account, int(post_from), int(post_to), threshold, base_output_dir, username, password, two_factor_code)
            app.config['latest_result'] = latest_result
            app.config['latest_account'] = account
            return redirect(url_for('result'))
        except ValueError as e:
            flash(str(e))
            return redirect(url_for('scraping'))
    else:
        return render_template("scraping.html")

@app.route("/result")
def result():
    result = app.config['latest_result']
    if result is not None:
        html_result = markdown(result)
        return render_template("result.html", html_result=html_result)
    else:
        return redirect(url_for("scraping"))
    
@app.route("/images/<path:filename>")
def serve_image(filename):
    return send_from_directory("results/images/", filename)

@app.route("/download")
def download_file():
    account = app.config['latest_account']
    filename = f"{account}_result.md"
    result = app.config['latest_result']
    if result is not None:
        download_content = result.replace("../images/", "http://localhost:5000/images/")
        return Response(
            download_content,
            mimetype="text/markdown",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    else:
        return redirect(url_for("scraping"))

if __name__ == "__main__":
    app.run()