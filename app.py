from flask import Flask, abort, redirect, render_template, request, url_for

app = Flask(__name__)

records = [
    {
        "id": 1,
        "artist": "Wu-Tang Clan",
        "title": "Enter the Wu-Tang (36 Chambers)",
        "year": 1993,
        "price": 8900,
        "condition": "VG+",
    },
    {
        "id": 2,
        "artist": "Nas",
        "title": "Illmatic",
        "year": 1994,
        "price": 12500,
        "condition": "NM",
    },
    {
        "id": 3,
        "artist": "A Tribe Called Quest",
        "title": "Midnight Marauders",
        "year": 1993,
        "price": 7400,
        "condition": "VG",
    },
    {
        "id": 4,
        "artist": "Mobb Deep",
        "title": "The Infamous",
        "year": 1995,
        "price": 9800,
        "condition": "VG+",
    },
]

next_id = 5

CONDITIONS = ["NM", "VG+", "VG", "G+"]


def find_record(record_id):
    return next((r for r in records if r["id"] == record_id), None)


def read_form(form):
    """Читает форму и возвращает (данные, ошибка)."""
    data = {
        "artist": form.get("artist", "").strip(),
        "title": form.get("title", "").strip(),
        "year": form.get("year", "").strip(),
        "price": form.get("price", "").strip(),
        "condition": form.get("condition", "").strip(),
    }

    if not data["title"]:
        return data, "Название пластинки обязательно"
    if not data["artist"]:
        return data, "Укажите исполнителя"

    try:
        data["year"] = int(data["year"])
        if not 1970 <= data["year"] <= 1999:
            raise ValueError
    except ValueError:
        return data, "Год должен быть числом от 1970 до 1999"

    try:
        data["price"] = int(data["price"])
        if data["price"] <= 0:
            raise ValueError
    except ValueError:
        return data, "Цена должна быть целым числом больше нуля"

    if data["condition"] not in CONDITIONS:
        data["condition"] = "VG"

    return data, None


@app.get("/")
def index():
    q = request.args.get("q", "").strip().lower()
    if q:
        found = [
            r
            for r in records
            if q in r["title"].lower() or q in r["artist"].lower()
        ]
    else:
        found = list(records)

    found.sort(key=lambda r: (r["artist"].lower(), r["year"]))
    return render_template("index.html", records=found, q=q, total=len(records))


@app.route("/records/new", methods=["GET", "POST"])
def new_record():
    global next_id

    if request.method == "POST":
        data, error = read_form(request.form)
        if error:
            return render_template(
                "new.html", record=data, error=error, conditions=CONDITIONS
            ), 400

        data["id"] = next_id
        next_id += 1
        records.append(data)
        return redirect(url_for("index"))

    return render_template("new.html", record={}, conditions=CONDITIONS)


@app.route("/records/<int:record_id>/edit", methods=["GET", "POST"])
def edit_record(record_id):
    record = find_record(record_id)
    if record is None:
        abort(404)

    if request.method == "POST":
        data, error = read_form(request.form)
        if error:
            data["id"] = record_id
            return render_template(
                "edit.html", record=data, error=error, conditions=CONDITIONS
            ), 400

        record.update(data)
        return redirect(url_for("index"))

    return render_template("edit.html", record=record, conditions=CONDITIONS)


@app.post("/records/<int:record_id>/delete")
def delete_record(record_id):
    record = find_record(record_id)
    if record is None:
        abort(404)
    records.remove(record)
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(_error):
    return "<h1>404</h1><p>Такой пластинки нет. <a href='/'>В каталог</a></p>", 404