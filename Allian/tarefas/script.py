import sqlite3

# Conecte-se ao banco de dados SQLite
conn = sqlite3.connect(' db.sqlite3')
cursor = conn.cursor()

# Atualize os registros de tarefas onde "colaborador" é "1" para "RUAN"
cursor.execute("""
    UPDATE tarefas
    SET colaborador = 'RUAN'
    WHERE colaborador = '1'
""")

# Confirme as alterações
conn.commit()

# Feche a conexão com o banco de dados
conn.close()
