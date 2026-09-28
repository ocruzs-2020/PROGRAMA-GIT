from flask import Flask, render_template, request, redirect
import mysql.connector
import os

app = Flask(__name__)

# CONEXIÓN BD

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv("DB_PASSWORD"), 
        database="tienda_db",
        autocommit=False
    )


# HOME - PRODUCTOS

@app.route("/")
def index():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM producto")
    productos = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("index.html", productos=productos)


# AGREGAR PRODUCTO

@app.route("/agregar", methods=["POST"])
def agregar():
    db = get_db_connection()
    cursor = db.cursor()

    try:
        cursor.execute("""
            INSERT INTO producto (nombre, precio, stock, id_proveedor)
            VALUES (%s, %s, %s, %s)
        """, (
            request.form["nombre"],
            request.form["precio"],
            request.form["stock"],
            request.form["id_proveedor"]
        ))
        db.commit()

    except Exception as e:
        db.rollback()
        print(e)

    finally:
        cursor.close()
        db.close()

    return redirect("/")


# ELIMINAR PRODUCTO

@app.route("/eliminar/<int:id>")
def eliminar(id):
    db = get_db_connection()
    cursor = db.cursor()

    try:
        cursor.execute("DELETE FROM producto WHERE id_producto=%s", (id,))
        db.commit()
    except:
        db.rollback()
    finally:
        cursor.close()
        db.close()

    return redirect("/")


# EDITAR PRODUCTO

@app.route("/editar/<int:id>")
def editar(id):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM producto WHERE id_producto=%s", (id,))
    producto = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template("editar.html", producto=producto)

# ACTUALIZAR PRODUCTO

@app.route("/actualizar/<int:id>", methods=["POST"])
def actualizar(id):
    db = get_db_connection()
    cursor = db.cursor()

    try:
        cursor.execute("""
            UPDATE producto
            SET nombre=%s, precio=%s, stock=%s, id_proveedor=%s
            WHERE id_producto=%s
        """, (
            request.form["nombre"],
            request.form["precio"],
            request.form["stock"],
            request.form["id_proveedor"],
            id
        ))
        db.commit()

    except:
        db.rollback()

    finally:
        cursor.close()
        db.close()

    return redirect("/")


# PROVEEDORES

@app.route("/proveedores")
def proveedores():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM proveedor")
    proveedores = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("proveedores.html", proveedores=proveedores)


# VENTAS (CON DROPDOWN CLIENTES)

@app.route("/ventas")
def ventas():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    # ventas
    cursor.execute("""
        SELECT v.id_venta, v.fecha, c.nombre AS cliente
        FROM venta v
        JOIN cliente c ON v.id_cliente = c.id_cliente
    """)
    ventas = cursor.fetchall()

    # clientes para dropdown
    cursor.execute("SELECT * FROM cliente")
    clientes = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("ventas.html", ventas=ventas, clientes=clientes)


# AGREGAR VENTA

@app.route("/agregar_venta", methods=["POST"])
def agregar_venta():
    db = get_db_connection()
    cursor = db.cursor()

    try:
        cursor.execute("""
            INSERT INTO venta (fecha, id_cliente)
            VALUES (%s, %s)
        """, (
            request.form["fecha"],
            request.form["id_cliente"]
        ))
        db.commit()

    except Exception as e:
        db.rollback()
        print(e)

    finally:
        cursor.close()
        db.close()

    return redirect("/ventas")


# INICIAR APP

if __name__ == "__main__":
    app.run(debug=True)