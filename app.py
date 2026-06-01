from flask import Flask
from flask import render_template
from flask import request

app = Flask(__name__)

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/scraping", methods=["GET", "POST"])
def scraping():
    account = post_from = post_to = None
    if request.method == "POST":
        account = request.form['account']
        post_from = request.form['post_from']
        post_to = request.form['post_to']
    return render_template("scraping.html", account=account, post_from=post_from, post_to=post_to)

@app.route("/result")
def result():
    return render_template("result.html")


if __name__ == "__main__":
    app.run()