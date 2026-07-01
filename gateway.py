from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, HTMLResponse
import httpx

app = FastAPI()

URL_ALUMNOS = "http://127.0.0.1:8001"
URL_CURSOS = "http://127.0.0.1:8002"

verbos = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]

cliente = httpx.AsyncClient()

async def enviar_peticion(req: Request, destino: str):
    datos_req = cliente.build_request(
        method=req.method,
        url=destino,
        headers=req.headers.raw,
        content=await req.body()
    )
    try:
        res = await cliente.send(datos_req, stream=True)
        return StreamingResponse(
            res.aiter_raw(),
            status_code=res.status_code,
            headers=dict(res.headers)
        )
    except Exception:
        raise HTTPException(status_code=503, detail="Servicio caido temporalmente")

@app.get("/", response_class=HTMLResponse)
def home():
    diseno = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Control Universitario Completo</title>
        <style>
            * { box-sizing: border-box; font-family: 'Segoe UI', sans-serif; }
            body { background-color: #f4f6f9; margin: 0; padding: 20px; }
            .caja { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
            h1 { text-align: center; color: #1e3a8a; }
            .menu { display: flex; gap: 10px; margin-bottom: 25px; border-bottom: 2px solid #e5e7eb; padding-bottom: 10px; }
            .btn-menu { padding: 12px 24px; border: none; background: #e5e7eb; border-radius: 8px; cursor: pointer; font-weight: bold; }
            .btn-menu.activo { background: #1e3a8a; color: white; }
            
            /* Control de visibilidad de las pestañas */
            .seccion { display: none; }
            .seccion.activo { display: block; }
            
            .columnas { display: grid; grid-template-columns: 1fr 2fr; gap: 30px; }
            form { background: #f8fafc; padding: 20px; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 15px; }
            .campo { margin-bottom: 12px; }
            label { display: block; margin-bottom: 4px; font-weight: 600; font-size: 14px; }
            input { width: 100%; padding: 8px; border: 1px solid #cbd5e1; border-radius: 6px; }
            .btn-guardar { width: 100%; padding: 10px; background: #10b981; color: white; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; }
            .btn-buscar { padding: 8px 15px; background: #2563eb; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
            .btn-edit { background: #f59e0b; color: white; border: none; padding: 4px 8px; border-radius: 4px; cursor: pointer; font-size: 12px; font-weight: bold; margin-right: 5px; }
            .btn-del { background: #ef4444; color: white; border: none; padding: 4px 8px; border-radius: 4px; cursor: pointer; font-size: 12px; font-weight: bold; }
            .busqueda-container { display: flex; gap: 10px; margin-bottom: 15px; background: #f1f5f9; padding: 10px; border-radius: 8px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; }
            th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #e2e8f0; font-size: 14px; }
            th { background: #1e3a8a; color: white; }
        </style>
    </head>
    <body>
        <div class="caja">
            <h1>Sistema Académico (CRUD Completo) - Universidad XYZ</h1>
            
            <div class="menu">
                <button class="btn-menu id-est activo" onclick="cambiarPestaña('estudiantes')">🎓 Alumnos</button>
                <button class="btn-menu id-cur" onclick="cambiarPestaña('cursos')">📚 Cursos</button>
            </div>

            <div id="sec-estudiantes" class="seccion activo">
                <div class="columnas">
                    <div>
                        <form id="form-al-inputs" onsubmit="guardarAlumno(event)">
                            <h3 id="titulo-form-est">Registrar Alumno</h3>
                            <input type="hidden" id="edit_id_al">
                            <div class="campo"><label>Código</label><input type="text" id="cod_al" required></div>
                            <div class="campo"><label>Nombres</label><input type="text" id="nom_al" required></div>
                            <div class="campo"><label>Apellidos</label><input type="text" id="ape_al" required></div>
                            <div class="campo"><label>Correo</label><input type="email" id="cor_al" required></div>
                            <div class="campo"><label>Carrera</label><input type="text" id="car_al" required></div>
                            <button type="submit" id="btn-submit-est" class="btn-guardar">Registrar</button>
                            <button type="button" id="btn-cancel-est" style="display:none; width:100%; margin-top:5px; padding:8px;" onclick="cancelarEdicionEst()">Cancelar Edición</button>
                        </form>
                    </div>
                    <div>
                        <div class="busqueda-container">
                            <input type="number" id="bus_id_al" placeholder="Buscar por ID numérico...">
                            <button class="btn-buscar" onclick="consultarAlumno()">Consultar</button>
                            <button style="padding:8px;" onclick="traerAlumnos()">Ver Todos</button>
                        </div>
                        <h3>Lista de Alumnos</h3>
                        <table>
                           <thead><tr><th>ID</th><th>Código</th><th>Nombre Completo</th><th>Carrera</th><th>Acciones</th></tr></thead>
                           <tbody id="lista-alumnos"></tbody>
                        </table>
                    </div>
                </div>
            </div>

            <div id="sec-cursos" class="seccion">
                <div class="columnas">
                    <div>
                        <form id="form-cu-inputs" onsubmit="guardarCurso(event)">
                            <h3 id="titulo-form-cur">Registrar Curso</h3>
                            <input type="hidden" id="edit_id_cu">
                            <div class="campo"><label>Código de Curso</label><input type="text" id="cod_cu" required></div>
                            <div class="campo"><label>Nombre del Curso</label><input type="text" id="nom_cu" required></div>
                            <div class="campo"><label>Créditos</label><input type="number" id="cre_cu" required></div>
                            <div class="campo"><label>Docente</label><input type="text" id="doc_cu" required></div>
                            <button type="submit" id="btn-submit-cur" class="btn-guardar">Registrar</button>
                            <button type="button" id="btn-cancel-cur" style="display:none; width:100%; margin-top:5px; padding:8px;" onclick="cancelarEdicionCur()">Cancelar Edición</button>
                        </form>
                    </div>
                    <div>
                        <div class="busqueda-container">
                            <input type="number" id="bus_id_cu" placeholder="Buscar por ID numérico...">
                            <button class="btn-buscar" onclick="consultarCurso()">Consultar</button>
                            <button style="padding:8px;" onclick="traerCursos()">Ver Todos</button>
                        </div>
                        <h3>Lista de Cursos</h3>
                        <table>
                           <thead><tr><th>ID</th><th>Código</th><th>Curso</th><th>Créditos</th><th>Docente</th><th>Acciones</th></tr></thead>
                           <tbody id="lista-cursos"></tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>

        <script>
            function cambiarPestaña(tipo) {
                // Quitamos la clase 'activo' de todos los botones y secciones
                document.querySelectorAll('.btn-menu').forEach(b => b.classList.remove('activo'));
                document.querySelectorAll('.seccion').forEach(s => s.classList.remove('activo'));
                
                // Añadimos 'activo' solo al que corresponde
                if(tipo === 'estudiantes') {
                    document.querySelector('.id-est').classList.add('activo');
                    document.getElementById('sec-estudiantes').classList.add('activo');
                } else {
                    document.querySelector('.id-cur').classList.add('activo');
                    document.getElementById('sec-cursos').classList.add('activo');
                }
            }

            // --- OPERACIONES ALUMNOS ---
            async function traerAlumnos() {
                let res = await fetch('/estudiantes');
                let datos = await res.json();
                let tabla = document.getElementById('lista-alumnos');
                tabla.innerHTML = '';
                datos.forEach(x => {
                    tabla.innerHTML += `<tr>
                        <td>${x.id}</td>
                        <td>${x.codigo}</td>
                        <td>${x.nombres} ${x.apellidos}</td>
                        <td>${x.carrera}</td>
                        <td>
                            <button class="btn-edit" onclick="cargarDatosEst(${x.id}, '${x.codigo}', '${x.nombres}', '${x.apellidos}', '${x.correo}', '${x.carrera}')">Editar</button>
                            <button class="btn-del" onclick="eliminarAlumno(${x.id})">Eliminar</button>
                        </td>
                    </tr>`;
                });
            }

            async function consultarAlumno() {
                let id = document.getElementById('bus_id_al').value;
                if(!id) return alert("Pon un ID para buscar");
                let res = await fetch('/estudiantes/' + id);
                if(res.ok) {
                    let x = await res.json();
                    let tabla = document.getElementById('lista-alumnos');
                    tabla.innerHTML = `<tr>
                        <td>${x.id}</td>
                        <td>${x.codigo}</td>
                        <td>${x.nombres} ${x.apellidos}</td>
                        <td>${x.carrera}</td>
                        <td>
                            <button class="btn-edit" onclick="cargarDatosEst(${x.id}, '${x.codigo}', '${x.nombres}', '${x.apellidos}', '${x.correo}', '${x.carrera}')">Editar</button>
                            <button class="btn-del" onclick="eliminarAlumno(${x.id})">Eliminar</button>
                        </td>
                    </tr>`;
                } else { alert("Alumno no encontrado"); }
            }

            function cargarDatosEst(id, codigo, nombres, apellidos, correo, carrera) {
                document.getElementById('edit_id_al').value = id;
                document.getElementById('cod_al').value = codigo;
                document.getElementById('nom_al').value = nombres;
                document.getElementById('ape_al').value = apellidos;
                document.getElementById('cor_al').value = correo;
                document.getElementById('car_al').value = carrera;
                document.getElementById('titulo-form-est').innerText = "Actualizar Alumno (ID: " + id + ")";
                document.getElementById('btn-submit-est').innerText = "Actualizar Datos";
                document.getElementById('btn-cancel-est').style.display = "block";
            }

            function cancelarEdicionEst() {
                document.getElementById('form-al-inputs').reset();
                document.getElementById('edit_id_al').value = "";
                document.getElementById('titulo-form-est').innerText = "Registrar Alumno";
                document.getElementById('btn-submit-est').innerText = "Registrar";
                document.getElementById('btn-cancel-est').style.display = "none";
            }

            async function guardarAlumno(e) {
                e.preventDefault();
                let id = document.getElementById('edit_id_al').value;
                let info = {
                    codigo: document.getElementById('cod_al').value,
                    nombres: document.getElementById('nom_al').value,
                    apellidos: document.getElementById('ape_al').value,
                    correo: document.getElementById('cor_al').value,
                    carrera: document.getElementById('car_al').value
                };
                
                let url = id ? '/estudiantes/' + id : '/estudiantes';
                let metodo = id ? 'PUT' : 'POST';

                let res = await fetch(url, {
                    method: metodo,
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(info)
                });
                
                if(res.ok) {
                    cancelarEdicionEst();
                    traerAlumnos();
                } else { alert("Error al procesar los datos"); }
            }

            async function eliminarAlumno(id) {
                if(!confirm("¿Seguro que quieres eliminar este alumno?")) return;
                let res = await fetch('/estudiantes/' + id, { method: 'DELETE' });
                if(res.ok) { traerAlumnos(); } else { alert("No se pudo borrar"); }
            }


            // --- OPERACIONES CURSOS ---
            async function traerCursos() {
                let res = await fetch('/cursos');
                let datos = await res.json();
                let tabla = document.getElementById('lista-cursos');
                tabla.innerHTML = '';
                datos.forEach(x => {
                    tabla.innerHTML += `<tr>
                        <td>${x.id}</td>
                        <td>${x.codigo}</td>
                        <td>${x.nombre}</td>
                        <td>${x.creditos}</td>
                        <td>${x.docente}</td>
                        <td>
                            <button class="btn-edit" onclick="cargarDatosCur(${x.id}, '${x.codigo}', '${x.nombre}', ${x.creditos}, '${x.docente}')">Editar</button>
                            <button class="btn-del" onclick="eliminarCurso(${x.id})">Eliminar</button>
                        </td>
                    </tr>`;
                });
            }

            async function consultarCurso() {
                let id = document.getElementById('bus_id_cu').value;
                if(!id) return alert("Pon un ID para buscar");
                let res = await fetch('/cursos/' + id);
                if(res.ok) {
                    let x = await res.json();
                    let tabla = document.getElementById('lista-cursos');
                    tabla.innerHTML = `<tr>
                        <td>${x.id}</td>
                        <td>${x.codigo}</td>
                        <td>${x.nombre}</td>
                        <td>${x.creditos}</td>
                        <td>${x.docente}</td>
                        <td>
                            <button class="btn-edit" onclick="cargarDatosCur(${x.id}, '${x.codigo}', '${x.nombre}', ${x.creditos}, '${x.docente}')">Editar</button>
                            <button class="btn-del" onclick="eliminarCurso(${x.id})">Eliminar</button>
                        </td>
                    </tr>`;
                } else { alert("Curso no encontrado"); }
            }

            function cargarDatosCur(id, codigo, nombre, creditos, docente) {
                document.getElementById('edit_id_cu').value = id;
                document.getElementById('cod_cu').value = codigo;
                document.getElementById('nom_cu').value = nombre;
                document.getElementById('cre_cu').value = creditos;
                document.getElementById('doc_cu').value = docente;
                document.getElementById('titulo-form-cur').innerText = "Actualizar Curso (ID: " + id + ")";
                document.getElementById('btn-submit-cur').innerText = "Actualizar Datos";
                document.getElementById('btn-cancel-cur').style.display = "block";
            }

            function cancelarEdicionCur() {
                document.getElementById('form-cu-inputs').reset();
                document.getElementById('edit_id_cu').value = "";
                document.getElementById('titulo-form-cur').innerText = "Registrar Curso";
                document.getElementById('btn-submit-cur').innerText = "Registrar";
                document.getElementById('btn-cancel-cur').style.display = "none";
            }
            async function guardarCurso(e) {
                e.preventDefault();
                let id = document.getElementById('edit_id_cu').value;
                let info = {
                    codigo: document.getElementById('cod_cu').value,
                    nombre: document.getElementById('nom_cu').value,
                    creditos: parseInt(document.getElementById('cre_cu').value),
                    docente: document.getElementById('doc_cu').value
                };
                
                let url = id ? '/cursos/' + id : '/cursos';
                let metodo = id ? 'PUT' : 'POST';

                let res = await fetch(url, {
                    method: metodo,
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(info)
                });
                if(res.ok) {
                    cancelarEdicionCur();
                    traerCursos();
                } else { alert("Error al procesar los datos"); }
            }

            async function eliminarCurso(id) {
                if(!confirm("¿Seguro que quieres eliminar este curso?")) return;
                let res = await fetch('/cursos/' + id, { method: 'DELETE' });
                if(res.ok) { traerCursos(); } else { alert("No se pudo borrar"); }
            }

            window.onload = function() {
                traerAlumnos();
                traerCursos();
            };
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=diseno)

@app.api_route("/estudiantes/{path:path}", methods=verbos)
async def api_est_ruta(req: Request, path: str):
    return await enviar_peticion(req, f"{URL_ALUMNOS}/estudiantes/{path}")

@app.api_route("/estudiantes", methods=verbos)
async def api_est_raiz(req: Request):
    return await enviar_peticion(req, f"{URL_ALUMNOS}/estudiantes")

@app.api_route("/cursos/{path:path}", methods=verbos)
async def api_cur_ruta(req: Request, path: str):
    return await enviar_peticion(req, f"{URL_CURSOS}/cursos/{path}")

@app.api_route("/cursos", methods=verbos)
async def api_cur_raiz(req: Request):
    return await enviar_peticion(req, f"{URL_CURSOS}/cursos")