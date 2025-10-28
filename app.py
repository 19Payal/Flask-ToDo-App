from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///todo.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  
db = SQLAlchemy(app)

class Todo(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    desc = db.Column(db.String(300), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(10), default="Pending")  

    def __repr__(self) -> str:
        return f"{self.sno} - {self.title}"  

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['desc']
        todo = Todo(title=title, desc=desc)  
        db.session.add(todo)
        db.session.commit()
    alltodo = Todo.query.all()
    return render_template("index.html", alltodo=alltodo)

@app.route('/delete/<int:sno>')
def delete(sno):
    todo = Todo.query.filter_by(sno=sno).first()
    db.session.delete(todo)  
    db.session.commit()
    return redirect('/')

@app.route('/update/<int:sno>', methods=['GET', 'POST'])
def update(sno):
    if request.method == 'POST':
        title = request.form['title']
        desc = request.form['desc']
        todo = Todo.query.filter_by(sno=sno).first()
        todo.title = title
        todo.desc = desc
        db.session.commit()
        return redirect('/')
    else:
        todo = Todo.query.filter_by(sno=sno).first()
        return render_template('update.html', todo=todo)

@app.route('/complete/<int:sno>')
def complete(sno):
    todo = Todo.query.filter_by(sno=sno).first()
    if todo.status == "Pending":
        todo.status = "Done"
    else:
        todo.status = "Pending"
    db.session.commit()
    return redirect('/')

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('q')
    results = Todo.query.filter(
        Todo.title.contains(query) | Todo.desc.contains(query)
    ).all()
    return render_template('index.html', alltodo=results, search_query=query)
@app.route('/sort/<string:by>')
def sort(by):
    if by == 'title':
        todos = Todo.query.order_by(Todo.title).all()
    elif by == 'date':
        todos = Todo.query.order_by(Todo.date.desc()).all()
    else:
        todos = Todo.query.all()
    return render_template('index.html', alltodo=todos)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
