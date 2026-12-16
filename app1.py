import sqlite3

from flask import Flask, request, session

app = Flask(__name__)

# VULN-01: Hardcoded secret key
app.secret_key = "insecure-demo-secret-key"


def get_db():
    conn = sqlite3.connect(":memory:")

    conn.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            email TEXT
        )
    """)

    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?)",
        [
            (1, "alice", "alice@example.com"),
            (2, "bob", "bob@example.com"),
            (3, "charlie", "charlie@example.com")
        ]
    )

    return conn


@app.route("/")
def index():
    session["visited"] = True

    return """
        <h1>User Directory</h1>
        <p>Application Security Testing Demo</p>

        <h2>Search Users</h2>

        <form action="/search" method="GET">
            <input type="text" name="username">
            <button type="submit">Search</button>
        </form>

        <h2>Greeting</h2>

        <form action="/greet" method="GET">
            <input type="text" name="name">
            <button type="submit">Submit</button>
        </form>

        <a href="/search?username=alice">Find Alice</a>
        <br>
        <a href="/greet?name=guest">Greeting Page</a>
    """


@app.route("/search")
def search():
    username = request.args.get("username", "")

    conn = get_db()

    # VULN-02: SQL injection
    query = f"SELECT * FROM users WHERE username = '{username}'"

    try:
        results = conn.execute(query).fetchall()
        return f"<h2>Search Results</h2><pre>{results}</pre>"

    except sqlite3.Error as error:
        # VULN-03: Verbose error disclosure
        return f"Database error: {error}", 500

    finally:
        conn.close()


@app.route("/greet")
def greet():
    name = request.args.get("name", "guest")

    # VULN-04: Reflected cross-site scripting
    return f"<h1>Hello, {name}!</h1>"


@app.route("/health")
def health():
    return {"status": "healthy"}


# VULN-05: Missing HTTP security headers
# VULN-06: Debug mode enabled

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_debugger=False,
        use_reloader=False
    )