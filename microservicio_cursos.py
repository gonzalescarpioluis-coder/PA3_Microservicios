from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import sqlite3

app = FastAPI()

def conectar_db():
    conn = sqlite3.connect("cursos.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def iniciar_tabla_cursos():
    db = conectar_db()
    c = db.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS cursos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            nombre TEXT NOT NULL,
            creditos INTEGER NOT NULL,
            docente TEXT NOT NULL
        );
    """)
    db.commit()
    db.close()

class Curso(BaseModel):
    codigo: str
    nombre: str
    creditos: int
    docente: str

class CursoResponse(BaseModel):
    id: int
    codigo: str
    nombre: str
    creditos: int
    docente: str

# Endpoints del microservicio
@app.post("/cursos", response_model=CursoResponse, status_code=201)
def guardar_curso(item: Curso):
    db = conectar_db()
    c = db.cursor()
    try:
        c.execute("""
            INSERT INTO cursos (codigo, nombre, creditos, docente)
            VALUES (?, ?, ?, ?);
        """, (item.codigo, item.nombre, item.creditos, item.docente))
        db.commit()
        nuevo_id = c.lastrowid
        db.close()
        return {
            "id": nuevo_id,
            "codigo": item.codigo,
            "nombre": item.nombre,
            "creditos": item.creditos,
            "docente": item.docente
        }
    except Exception:
        db.close()
        raise HTTPException(status_code=400, detail="Error: Codigo ya registrado")

@app.get("/cursos", response_model=List[CursoResponse])
def mostrar_cursos():
    db = conectar_db()
    c = db.cursor()
    c.execute("SELECT * FROM cursos;")
    filas = c.fetchall()
    db.close()
    
    lista = []
    for f in filas:
        lista.append(dict(f))
    return lista

@app.get("/cursos/{id}", response_model=CursoResponse)
def buscar_curso(id: int):
    db = conectar_db()
    c = db.cursor()
    c.execute("SELECT * FROM cursos WHERE id = ?;", (id,))
    fila = c.fetchone()
    db.close()
    if fila is None:
        raise HTTPException(status_code=404, detail="Curso inexistente")
    return dict(fila)

@app.put("/cursos/{id}", response_model=CursoResponse)
def modificar_curso(id: int, item: Curso):
    db = conectar_db()
    c = db.cursor()
    c.execute("""
        UPDATE cursos SET codigo=?, nombre=?, creditos=?, docente=? WHERE id=?;
    """, (item.codigo, item.nombre, item.creditos, item.docente, id))
    db.commit()
    cambios = c.rowcount
    db.close()
    if cambios == 0:
        raise HTTPException(status_code=404, detail="ID no encontrado")
    return {
        "id": id,
        "codigo": item.codigo,
        "nombre": item.nombre,
        "creditos": item.creditos,
        "docente": item.docente
    }

@app.delete("/cursos/{id}")
def borrar_curso(id: int):
    db = conectar_db()
    c = db.cursor()
    c.execute("DELETE FROM cursos WHERE id = ?;", (id,))
    db.commit()
    cambios = c.rowcount
    db.close()
    if cambios == 0:
        raise HTTPException(status_code=404, detail="No se pudo borrar")
    return {"mensaje": "Curso borrado"}