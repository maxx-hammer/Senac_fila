from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = 'chave_secreta_super_segura' # Necessário para usar sessões


basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'fila.db')
db = SQLAlchemy(app)


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default='aguardando')

with app.app_context():
    db.create_all()

#Rotas para registrar 

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        dados = request.form
        hash_senha = generate_password_hash(dados['password'])
        novo_usuario = Usuario(username=dados['username'], password=hash_senha)
        try:
            db.session.add(novo_usuario)
            db.session.commit()
            return redirect(url_for('login'))
        except:
            return "Usuário já existe!", 400
    return render_template('register.html')

#Rota para login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        dados = request.form
        usuario = Usuario.query.filter_by(username=dados['username']).first()
        if usuario and check_password_hash(usuario.password, dados['password']):
            session['user_id'] = usuario.id
            session['username'] = usuario.username
            return redirect(url_for('index'))
        return "Login inválido!", 401
    return render_template('login.html')

#Rota para fazr o logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))



@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', usuario=session['username'])


@app.route('/pacientes')
def listar_pacientes():
    if 'user_id' not in session: return jsonify([]), 401
    pacientes = Paciente.query.all()
    return jsonify([{"id": p.id, "nome": p.nome, "status": p.status} for p in pacientes])

@app.route('/adicionar', methods=['POST'])
def adicionar():
    dados = request.json
    novo = Paciente(nome=dados['nome'])
    db.session.add(novo)
    db.session.commit()
    return jsonify({"status": "ok"})

@app.route('/atender/<int:id>', methods=['POST'])
def atender(id):
    p = Paciente.query.get(id); p.status = 'atendimento'; db.session.commit()
    return jsonify({"ok": True})

@app.route('/finalizar/<int:id>', methods=['POST'])
def finalizar(id):
    p = Paciente.query.get(id); p.status = 'finalizado'; db.session.commit()
    return jsonify({"ok": True})

if __name__ == '__main__':
    app.run(debug=True)