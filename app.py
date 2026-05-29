from flask import Flask
from flask import render_template

app = Flask(__name__)

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/scraping")
def scraping():
    return render_template("scraping.html")

@app.route("/result")
def result():
    return render_template("result.html")


if __name__ == "__main__":
    app.run()