from flask import Flask

from src.db import init_db

app = Flask(__name__)


@app.route("/")
def index():
    return "SE307-16 Shop Dashboard is running"


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

    