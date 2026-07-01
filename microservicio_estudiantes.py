from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3

app = FastAPI()

# Conexión básica a la base de datos local
def conectar_db():
    conn = sqlite3.connect("estudiantes.db")
    conn.row_factory = sqlite3.Row 
    return conn

# Crear la tabla si no existe al arrancar
@app.on_event("startup")
def crear_tabla():
    db = conectar_db()
    c = db.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombres TEXT NOT NULL,
            apellidos TEXT NOT NULL,
            correo TEXT NOT NULL,
            carrera TEXT NOT NULL
        );
    """)
    db.commit()
    db.close()

# Modelos de datos
class Estudiante(BaseModel):
    codigo: str
    nombres: str
    apellidos: str
    correo: str
    carrera: str

class EstudianteResponse(BaseModel):
    id: int
    codigo: str
    nombres: str
    apellidos: str
    correo: str
    carrera: str

# Rutas del CRUD
@app.post("/estudiantes", response_model=EstudianteResponse, status_code=201)
def agregar_estudiante(item: Estudiante):
    db = conectar_db()
    c = db.cursor()
    try:
        c.execute("""
            INSERT INTO estudiantes (codigo, nombres, apellidos, correo, carrera)
            VALUES (?, ?, ?, ?, ?);
        """, (item.codigo, item.nombres, item.apellidos, item.correo, item.carrera))
        db.commit()
        nuevo_id = c.lastrowid
        db.close()
        return {
            "id": nuevo_id,
            "codigo": item.codigo,
            "nombres": item.nombres,
            "apellidos": item.apellidos,
            "correo": item.correo,
            "carrera": item.carrera
        }
    except Exception:
        db.close()
        raise HTTPException(status_code=400, detail="Error: El codigo ya existe")

@app.get("/estudiantes", response_model=List[EstudianteResponse])
def traer_estudiantes():
    db = conectar_db()
    c = db.cursor()
    c.execute("SELECT * FROM estudiantes;")
    filas = c.fetchall()
    db.close()
    
    lista = []
    for f in filas:
        lista.append(dict(f))
    return lista

@app.get("/estudiantes/{id}", response_model=EstudianteResponse)
def buscar_estudiante(id: int):
    db = conectar_db()
    c = db.cursor()
    c.execute("SELECT * FROM estudiantes WHERE id = ?;", (id,))
    fila = c.fetchone()
    db.close()
    if fila is None:
        raise HTTPException(status_code=404, detail="No se encontro al alumno")
    return dict(fila)

@app.put("/estudiantes/{id}", response_model=EstudianteResponse)
def editar_estudiante(id: int, item: Estudiante):
    db = conectar_db()
    c = db.cursor()
    c.execute("""
        UPDATE estudiantes SET codigo=?, nombres=?, apellidos=?, correo=?, carrera=? WHERE id=?;
    """, (item.codigo, item.nombres, item.apellidos, item.correo, item.carrera, id))
    db.commit()
    cambios = c.rowcount
    db.close()
    if cambios == 0:
        raise HTTPException(status_code=404, detail="No existe ese ID")
    return {
        "id": id,
        "codigo": item.codigo,
        "nombres": item.nombres,
        "apellidos": item.apellidos,
        "correo": item.correo,
        "carrera": item.carrera
    }

@app.delete("/estudiantes/{id}")
def borrar_estudiante(id: int):
    db = conectar_db()
    c = db.cursor()
    c.execute("DELETE FROM estudiantes WHERE id = ?;", (id,))
    db.commit()
    cambios = c.rowcount
    db.close()
    if cambios == 0:
        raise HTTPException(status_code=404, detail="ID no valido")
    return {"mensaje": "Eliminado"}