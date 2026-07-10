from flask import Flask, render_template, send_from_directory, request, redirect, session
import os
import shutil

app = Flask(__name__)
app.secret_key = "my_secret_key_123"

BASE_DIR = "shared_files"
PASSWORD = "12345"


def is_logged_in():
    return session.get("logged_in")


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("password") == PASSWORD:
            session["logged_in"] = True
            return redirect("/browse")
        else:
            return render_template("login.html", error="Wrong password")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/browse")
@app.route("/browse/<path:subpath>")
def browse(subpath=""):
    if not is_logged_in():
        return redirect("/")

    full_path = os.path.join(BASE_DIR, subpath)

    if not os.path.exists(full_path):
        return "Path not found"

    items = []
    for name in os.listdir(full_path):
        path = os.path.join(full_path, name)
        items.append({
            "name": name,
            "is_dir": os.path.isdir(path),
            "path": os.path.join(subpath, name)
        })

    return render_template(
        "files.html",
        items=items,
        current=subpath
    )


@app.route("/download/<path:filepath>")
def download_file(filepath):
    if not is_logged_in():
        return redirect("/")

    directory = os.path.dirname(filepath)
    filename = os.path.basename(filepath)
    return send_from_directory(
        os.path.join(BASE_DIR, directory),
        filename,
        as_attachment=True
    )


@app.route("/download-folder/<path:folder>")
def download_folder(folder):
    if not is_logged_in():
        return redirect("/")

    folder_path = os.path.join(BASE_DIR, folder)
    zip_base = folder_path
    zip_file = zip_base + ".zip"

    if not os.path.exists(zip_file):
        shutil.make_archive(zip_base, 'zip', folder_path)

    return send_from_directory(
        BASE_DIR,
        os.path.basename(zip_file),
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
