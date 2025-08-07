import sqlite3
import bcrypt
import json

def init_db():
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            name TEXT
        )
        
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS proprietarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                cpf_cnpj TEXT UNIQUE,
                telefone TEXT,
                nome_empresa TEXT,
                inscricao_estadual TEXT,
                email TEXT,
                endereco TEXT,
                cidade TEXT,
                estado TEXT,
                cep TEXT
            )
''')

         

    conn.commit()
    conn.close()

def add_user(username, password, name):
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()
    password_crypt = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    try:
        cursor.execute("INSERT INTO users (username, password, name) VALUES (?,?,?)", (username, password_crypt, name))
        conn.commit()
        return json.dumps({
            "status": "success",
            "message": "Usuário cadastrado com sucesso.",
            "valid": True
        }, ensure_ascii=False)
    except sqlite3.IntegrityError:
         return json.dumps({
            "status": "error",
            "message": "Erro de restrições de integridade.",
            "valid": False
        }, ensure_ascii=False)
    finally:
        conn.close()

def validate_user(username, password):
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()

    response = {}

    try:
        cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        if result:
            stored_hash = result[0]
            provided_byte_password = password.encode('utf-8')
            if bcrypt.checkpw(provided_byte_password, stored_hash):
                response['status'] = 'success' 
                response['message'] = ''
                response['valid'] = True
            else:
                response['status'] = 'error'
                response['message'] = "Senha incorreta."
                response['valid'] = False
        else:
            response['status'] = 'error'
            response['message'] = "Usuário não encontrado."
            response['valid'] = False
        return json.dumps(response, ensure_ascii=False)
           
    except sqlite3.IntegrityError:
        return json.dumps({
            "status": "error",
            "message": "Erro de restrições de integridade.",
            "valid": False
        }, ensure_ascii=False)
    finally:
        conn.close()

def check_mail(username):
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()    
    try:        
        cursor.execute("SELECT username FROM users WHERE username = ?", (username,))        
        result = cursor.fetchone()       
        if result:
            return True
        else:
            return False
    except sqlite3.Error as e:
        print(f'Error {e}')
        return False
    finally:
        conn.close()

def update_password(username, pwd):
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()
    password_crypt = bcrypt.hashpw(pwd.encode('utf-8'), bcrypt.gensalt())
    try:
        cursor.execute("UPDATE users SET password = ? WHERE username = ?", (password_crypt, username,))
        conn.commit()
        return True       
    except sqlite3.Error as e:
        print(f'Update error {e}')
        return False
    finally:
        conn.close()

def search_by_field(field, value):
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()
   
    try:        
        cursor.execute(f'SELECT * FROM users WHERE {field} = "{value}"')        
        result = cursor.fetchone()   
        columns = [desc[0] for desc in cursor.description]   
        data = dict(zip(columns, result))
        if result:
            if "password" in data:
                del data["password"]
            return json.dumps({
                "status": True,
                "data": data
            }, ensure_ascii=False)
        else:
            return json.dumps({
                "retorno": False,
                "data": "Usuário não encontrado"
            }, ensure_ascii=False)
    except sqlite3.Error as e:        
        return json.dumps({
                "retorno": False,
                "data": str(e)
            }, ensure_ascii=False)
    finally:
        conn.close()

def execute_query(query, params=()):
    conn = sqlite3.connect("tfagro.db")
    cursor = conn.cursor()
    try:
        cursor.execute(query, params)
        conn.commit()
        return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
        return False
    finally:
        conn.close()


# ADD USERS
# add_user('eliaspbareia@gmail.com', 'Elias@2025', 'José Elias Gomes de Lima')


# INSERE PROPRIETÁRIOS
# execute_query('''
#         INSERT INTO proprietarios (nome, cpf_cnpj, telefone, nome_empresa, inscricao_estadual, email, endereco, cidade, estado, cep)
#         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     ''',('João da Silva', '12345678904', '63991111196', 'Agro Silva', '290291829','agrosilva@gmail.com','Rua Z, nº10', 'Augustinópolis', 'TO', '77960000'))

# execute_query('''
#         INSERT INTO proprietarios (nome, cpf_cnpj, telefone, nome_empresa, inscricao_estadual, email, endereco, cidade, estado, cep)
#         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     ''',('João da Silva', '12345678905', '63991111196', 'Agro Silva', '290291829','agrosilva@gmail.com','Rua Z, nº10', 'Augustinópolis', 'TO', '77960000'))

# execute_query('''
#         INSERT INTO proprietarios (nome, cpf_cnpj, telefone, nome_empresa, inscricao_estadual, email, endereco, cidade, estado, cep)
#         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     ''',('João da Silva', '12345678906', '63991111196', 'Agro Silva', '290291829','agrosilva@gmail.com','Rua Z, nº10', 'Augustinópolis', 'TO', '77960000'))

# execute_query('''
#         INSERT INTO proprietarios (nome, cpf_cnpj, telefone, nome_empresa, inscricao_estadual, email, endereco, cidade, estado, cep)
#         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#     ''',('João da Silva', '12345678907', '63991111196', 'Agro Silva', '290291829','agrosilva@gmail.com','Rua Z, nº10', 'Augustinópolis', 'TO', '77960000'))
