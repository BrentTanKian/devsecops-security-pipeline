
import sqlite3

from flask import Flask, request, render_template

app = Flask(__name__)


# Apply security headers to all HTTP responses
@app.after_request
def add_security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; "
        "form-action 'self'; "
        "frame-ancestors 'none'; "
        "base-uri 'none'; "
        "object-src 'none'"
    )

    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Cross-Origin-Embedder-Policy"] = "require-corp"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    return response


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

    try:
        # Parameterised query prevents SQL injection
        query = "SELECT * FROM users WHERE username = ?"

        results = conn.execute(query, (username,)).fetchall()

        # Jinja automatically escapes template variables
        return render_template(
                "search.html",
                results=results
            )

    except sqlite3.Error:
        # Log diagnostic information internally
        app.logger.exception("Database query failed")

        # Return a generic error response
        return "An internal error occurred.", 500

    finally:
        conn.close()


@app.route("/greet")
def greet():
    name = request.args.get("name", "guest")

    return render_template(
        "greet.html",
        name=name
    )


@app.route("/health")
def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_debugger=False,
        use_reloader=False
    )
