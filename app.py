from flask import Flask, render_template, g, abort
import sqlite3

app = Flask(__name__)
DATABASE = 'exercises.db'


def get_db_connection():
    if 'db' not in g:
        # Подключение к базе
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db_connection(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()


@app.route('/')
def index():
    conn = get_db_connection()
    groups = conn.execute(
        'SELECT id, name, description, image FROM muscle_groups ORDER BY id LIMIT 3'
    ).fetchall()
    return render_template('index.html', groups=groups)


@app.route('/muscle-groups')
def muscle_groups():
    conn = get_db_connection()
    # Получаем все группы мышц
    groups = conn.execute('SELECT * FROM muscle_groups ORDER BY id').fetchall()
    return render_template('muscle_groups.html', groups=groups)


@app.route('/muscle-group/<int:group_id>')
def exercises_by_group(group_id):
    conn = get_db_connection()

    group = conn.execute(
        'SELECT * FROM muscle_groups WHERE id = ?',
        (group_id,)
    ).fetchone()

    # Если группа не найдена, показываем 404
    if group is None:
        abort(404)

    exercises = conn.execute(
        'SELECT * FROM exercises WHERE muscle_group_id = ? ORDER BY id',
        (group_id,)
    ).fetchall()

    return render_template(
        'exercises_by_group.html',
        group=group,
        exercises=exercises
    )


@app.route('/exercise/<int:exercise_id>')
def exercise_detail(exercise_id):
    conn = get_db_connection()

    exercise = conn.execute(
        '''
        SELECT exercises.*, muscle_groups.name AS group_name
        FROM exercises
        JOIN muscle_groups ON exercises.muscle_group_id = muscle_groups.id
        WHERE exercises.id = ?
        ''',
        (exercise_id,)
    ).fetchone()

    # Если упражнение не найдено, показываем 404
    if exercise is None:
        abort(404)

    return render_template('exercise_detail.html', exercise=exercise)


@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True)