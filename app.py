from flask import Flask, render_template, request, redirect, url_for, flash, abort

app = Flask(__name__)
app.secret_key = "coffee-secret-key"  # нужен для flash-сообщений

U = "https://images.unsplash.com/"
# «База данных» — список словарей
coffees = [
    {"id": 1, "name": "Эспрессо", "origin": "Италия", "roast": "Тёмная", "price": 150,
     "description": "Классика: плотный вкус, густая крема и яркая горчинка.",
     "image": U + "photo-1514432324607-a09d9b4aefdd?w=800&q=70"},
    {"id": 2, "name": "Флэт уайт", "origin": "Австралия", "roast": "Средняя", "price": 230,
     "description": "Двойной эспрессо и бархатистое молоко с тонкой пенкой.",
     "image": U + "photo-1495474472287-4d71bcdd2085?w=800&q=70"},
    {"id": 3, "name": "Эфиопия Иргачефф", "origin": "Эфиопия", "roast": "Светлая", "price": 480,
     "description": "Цветочные и цитрусовые ноты, чайное послевкусие.",
     "image": U + "photo-1447933601403-0c6688de566e?w=800&q=70"},
]
next_id = 4
ROASTS = ["Светлая", "Средняя", "Тёмная"]


def find(coffee_id):
    return next((c for c in coffees if c["id"] == coffee_id), None)


def read_form():
    """Читает и проверяет поля формы. Возвращает (данные, ошибка)."""
    f = request.form
    name = f.get("name", "").strip()
    try:
        price = int(f.get("price", ""))
        if price < 0:
            raise ValueError
    except ValueError:
        return None, "Цена должна быть целым неотрицательным числом."
    if not name:
        return None, "Введите название."
    return {
        "name": name,
        "origin": f.get("origin", "").strip() or "—",
        "roast": f.get("roast") if f.get("roast") in ROASTS else ROASTS[1],
        "price": price,
        "description": f.get("description", "").strip(),
        "image": f.get("image", "").strip(),
    }, None


# READ: список + поиск по названию
@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    items = [c for c in coffees if q.lower() in c["name"].lower()] if q else coffees
    return render_template("index.html", coffees=items, q=q)


# READ: одна позиция
@app.route("/coffee/<int:coffee_id>")
def detail(coffee_id):
    coffee = find(coffee_id) or abort(404)
    return render_template("detail.html", coffee=coffee)


# CREATE (отдельный шаблон add.html)
@app.route("/add", methods=["GET", "POST"])
def add():
    global next_id
    if request.method == "POST":
        data, error = read_form()
        if error:
            flash(error, "error")
            return render_template("add.html", roasts=ROASTS, form=request.form)
        coffees.append({"id": next_id, **data})
        next_id += 1
        flash(f"«{data['name']}» добавлен в меню.", "ok")
        return redirect(url_for("index"))
    return render_template("add.html", roasts=ROASTS, form={})


# UPDATE
@app.route("/edit/<int:coffee_id>", methods=["GET", "POST"])
def edit(coffee_id):
    coffee = find(coffee_id) or abort(404)
    if request.method == "POST":
        data, error = read_form()
        if error:
            flash(error, "error")
            return render_template("edit.html", roasts=ROASTS, coffee=coffee, form=request.form)
        coffee.update(data)
        flash("Изменения сохранены.", "ok")
        return redirect(url_for("detail", coffee_id=coffee_id))
    return render_template("edit.html", roasts=ROASTS, coffee=coffee, form=coffee)


# DELETE
@app.route("/delete/<int:coffee_id>", methods=["POST"])
def delete(coffee_id):
    coffee = find(coffee_id) or abort(404)
    coffees.remove(coffee)
    flash(f"«{coffee['name']}» удалён.", "ok")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True, port=5001)
