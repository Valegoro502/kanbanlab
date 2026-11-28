/* =====================================================================
   KanbanLab - Frontend (JavaScript puro, sin frameworks)

   1. Comunicación con la API REST (fetch)
   2. Carga de datos
   3. Dibujo del tablero en pantalla (DOM)
   4. Drag & Drop (API nativa del navegador)
   5. Filtros
   6. Formularios (ventanas <dialog>)
   7. Inicio de la aplicación
   ===================================================================== */

const estado = {
  tableros: [],        // lista de tableros (para el selector)
  tablero: null,       // tablero actual, con sus columnas y tarjetas
  filtroTexto: "",
  filtroPrioridad: "",
};

const $ = (selector) => document.querySelector(selector);

const ETIQUETAS_PRIORIDAD = { baja: "Baja", media: "Media", alta: "Alta" };


/* ---------- 1. Comunicación con la API REST ---------- */

async function api(metodo, url, datos) {
  const opciones = { method: metodo, headers: {} };
  if (datos !== undefined) {
    opciones.headers["Content-Type"] = "application/json";
    opciones.body = JSON.stringify(datos);
  }
  const respuesta = await fetch(url, opciones);
  const json = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) {
    throw new Error(json.error || `Error ${respuesta.status}`);
  }
  return json;
}


/* ---------- 2. Carga de datos ---------- */

async function cargarTableros(idPreferido) {
  estado.tableros = await api("GET", "/api/tableros");
  dibujarSelector();

  if (estado.tableros.length === 0) {
    estado.tablero = null;
    dibujarTablero();
    return;
  }
  // Se abre el tablero pedido, o el último usado, o el primero de la lista
  const ids = estado.tableros.map((t) => t.id);
  const ultimoUsado = Number(localStorage.getItem("tableroActual"));
  const id = [idPreferido, ultimoUsado].find((x) => ids.includes(x)) ?? ids[0];
  await cargarTablero(id);
}

async function cargarTablero(id) {
  estado.tablero = await api("GET", `/api/tableros/${id}`);
  localStorage.setItem("tableroActual", id);
  $("#select-tablero").value = id;
  dibujarTablero();
}

// Después de cada cambio se vuelve a pedir el tablero al servidor,
// así la pantalla siempre muestra lo que realmente está guardado.
async function recargar() {
  await cargarTablero(estado.tablero.id);
}

function buscarColumna(id) {
  return estado.tablero.columnas.find((c) => c.id === id);
}


/* ---------- 3. Dibujo del tablero en pantalla ---------- */

function dibujarSelector() {
  const select = $("#select-tablero");
  select.innerHTML = "";
  for (const tablero of estado.tableros) {
    const opcion = document.createElement("option");
    opcion.value = tablero.id;
    opcion.textContent = tablero.nombre;
    select.append(opcion);
  }
}

function dibujarTablero() {
  const hayTablero = estado.tablero !== null;
  $("#estado-vacio").hidden = hayTablero;
  $("#barra-herramientas").hidden = !hayTablero;
  $("#select-tablero").hidden = !hayTablero;
  $("#btn-editar-tablero").hidden = !hayTablero;
  $("#btn-eliminar-tablero").hidden = !hayTablero;

  const contenedor = $("#tablero");
  contenedor.innerHTML = "";
  if (!hayTablero) return;

  $("#titulo-tablero").textContent = estado.tablero.nombre;
  $("#descripcion-tablero").textContent = estado.tablero.descripcion;
  for (const columna of estado.tablero.columnas) {
    contenedor.append(crearColumna(columna));
  }
  aplicarFiltros();
}

function crearColumna(columna) {
  const nodo = $("#tpl-columna").content.firstElementChild.cloneNode(true);
  nodo.dataset.columnaId = columna.id;
  nodo.querySelector(".columna-titulo").textContent = columna.titulo;

  const lista = nodo.querySelector(".lista-tarjetas");
  for (const tarjeta of columna.tarjetas) {
    lista.append(crearTarjeta(tarjeta));
  }

  nodo.querySelector('[data-accion="renombrar"]').addEventListener("click", () => abrirDialogoColumna(columna));
  nodo.querySelector('[data-accion="eliminar"]').addEventListener("click", () => eliminarColumna(columna));
  nodo.querySelector(".btn-agregar-tarjeta").addEventListener("click", () => abrirDialogoTarjeta(null, columna.id));
  activarZonaDeSoltado(lista);
  return nodo;
}

function crearTarjeta(tarjeta) {
  const nodo = $("#tpl-tarjeta").content.firstElementChild.cloneNode(true);
  nodo.dataset.tarjetaId = tarjeta.id;
  nodo.dataset.prioridad = tarjeta.prioridad;
  nodo.dataset.texto = `${tarjeta.titulo} ${tarjeta.descripcion}`.toLowerCase();
  nodo.classList.add(`prioridad-${tarjeta.prioridad}`);

  nodo.querySelector(".etiqueta-prioridad").textContent = ETIQUETAS_PRIORIDAD[tarjeta.prioridad];
  nodo.querySelector(".tarjeta-titulo").textContent = tarjeta.titulo;

  const descripcion = nodo.querySelector(".tarjeta-descripcion");
  descripcion.textContent = tarjeta.descripcion;
  descripcion.hidden = !tarjeta.descripcion;

  const fecha = nodo.querySelector(".tarjeta-fecha");
  if (tarjeta.fecha_limite) {
    fecha.textContent = `Vence: ${formatearFecha(tarjeta.fecha_limite)}`;
    fecha.classList.toggle("vencida", tarjeta.fecha_limite < hoyISO());
  } else {
    fecha.hidden = true;
  }

  nodo.addEventListener("click", () => abrirDialogoTarjeta(tarjeta));
  nodo.addEventListener("keydown", (e) => {
    if (e.key === "Enter") abrirDialogoTarjeta(tarjeta);
  });
  activarArrastre(nodo);
  return nodo;
}

function formatearFecha(iso) {          // "2026-12-17" -> "17/12/2026"
  const [anio, mes, dia] = iso.split("-");
  return `${dia}/${mes}/${anio}`;
}

function hoyISO() {                     // fecha local de hoy en formato AAAA-MM-DD
  const d = new Date();
  const mes = String(d.getMonth() + 1).padStart(2, "0");
  const dia = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${mes}-${dia}`;
}

let temporizadorAviso;
function mostrarAviso(mensaje, esError = false) {
  const aviso = $("#aviso");
  aviso.textContent = mensaje;
  aviso.classList.toggle("error", esError);
  aviso.classList.add("visible");
  clearTimeout(temporizadorAviso);
  temporizadorAviso = setTimeout(() => aviso.classList.remove("visible"), 2500);
}


/* ---------- 4. Drag & Drop (API nativa del navegador) ---------- */

let tarjetaArrastrada = null;
let soltadaEnColumna = false;

function activarArrastre(nodo) {
  nodo.addEventListener("dragstart", (e) => {
    tarjetaArrastrada = nodo;
    soltadaEnColumna = false;
    e.dataTransfer.effectAllowed = "move";
    e.dataTransfer.setData("text/plain", nodo.dataset.tarjetaId); // necesario en Firefox
    // Se espera un instante para que la "imagen fantasma" no salga transparente
    setTimeout(() => nodo.classList.add("arrastrando"), 0);
  });

  nodo.addEventListener("dragend", () => {
    nodo.classList.remove("arrastrando");
    document.querySelectorAll(".lista-tarjetas.sobre").forEach((l) => l.classList.remove("sobre"));
    tarjetaArrastrada = null;
    // Si se soltó fuera de una columna, se vuelve a dibujar todo como estaba
    if (!soltadaEnColumna) dibujarTablero();
  });
}

function activarZonaDeSoltado(lista) {
  // dragover: mientras se arrastra por encima, se ubica la tarjeta donde iría
  lista.addEventListener("dragover", (e) => {
    if (!tarjetaArrastrada) return;
    e.preventDefault(); // indica al navegador que aquí se puede soltar
    lista.classList.add("sobre");
    const siguiente = tarjetaDebajoDelCursor(lista, e.clientY);
    if (siguiente) {
      lista.insertBefore(tarjetaArrastrada, siguiente);
    } else {
      lista.append(tarjetaArrastrada);
    }
  });

  lista.addEventListener("dragleave", (e) => {
    if (!lista.contains(e.relatedTarget)) lista.classList.remove("sobre");
  });

  // drop: se calcula la nueva posición y se guarda en el servidor
  lista.addEventListener("drop", async (e) => {
    e.preventDefault();
    if (!tarjetaArrastrada) return;
    soltadaEnColumna = true;

    const tarjetaId = Number(tarjetaArrastrada.dataset.tarjetaId);
    const columnaId = Number(lista.closest(".columna").dataset.columnaId);
    const orden = [...lista.querySelectorAll(".tarjeta")].indexOf(tarjetaArrastrada);

    try {
      await api("PATCH", `/api/tarjetas/${tarjetaId}/mover`, { columna_id: columnaId, orden });
      mostrarAviso("Cambio guardado ✓");
    } catch (error) {
      mostrarAviso(error.message, true);
    }
    await recargar();
  });
}

// Devuelve la primera tarjeta cuyo centro está por debajo del cursor
// (la tarjeta arrastrada se insertará justo antes de ella).
function tarjetaDebajoDelCursor(lista, y) {
  const candidatas = [...lista.querySelectorAll(".tarjeta:not(.arrastrando)")].filter((t) => !t.hidden);
  return candidatas.find((t) => {
    const caja = t.getBoundingClientRect();
    return y < caja.top + caja.height / 2;
  }) ?? null;
}


/* ---------- 5. Filtros (búsqueda por texto y prioridad) ---------- */

function aplicarFiltros() {
  const texto = estado.filtroTexto.trim().toLowerCase();
  const prioridad = estado.filtroPrioridad;
  const hayFiltro = texto !== "" || prioridad !== "";

  for (const columna of document.querySelectorAll(".columna")) {
    const tarjetas = [...columna.querySelectorAll(".tarjeta")];
    let visibles = 0;
    for (const tarjeta of tarjetas) {
      const coincide =
        tarjeta.dataset.texto.includes(texto) &&
        (prioridad === "" || tarjeta.dataset.prioridad === prioridad);
      tarjeta.hidden = !coincide;
      if (coincide) visibles++;
    }
    columna.querySelector(".contador").textContent =
      hayFiltro ? `${visibles}/${tarjetas.length}` : tarjetas.length;
  }
}


/* ---------- 6. Formularios (ventanas <dialog>) ---------- */

// ----- Tableros -----
function abrirDialogoTablero(tablero = null) {
  const form = $("#form-tablero");
  form.reset();
  form.dataset.id = tablero ? tablero.id : "";
  $("#dialog-tablero-titulo").textContent = tablero ? "Editar tablero" : "Nuevo tablero";
  if (tablero) {
    form.elements.nombre.value = tablero.nombre;
    form.elements.descripcion.value = tablero.descripcion;
  }
  $("#dialog-tablero").showModal();
}

async function guardarTablero(e) {
  e.preventDefault();
  const form = e.target;
  const datos = {
    nombre: form.elements.nombre.value,
    descripcion: form.elements.descripcion.value,
  };
  try {
    if (form.dataset.id) {
      await api("PUT", `/api/tableros/${form.dataset.id}`, datos);
      await cargarTableros(Number(form.dataset.id));
    } else {
      const nuevo = await api("POST", "/api/tableros", datos);
      await cargarTableros(nuevo.id);
    }
    $("#dialog-tablero").close();
    mostrarAviso("Tablero guardado ✓");
  } catch (error) {
    mostrarAviso(error.message, true);
  }
}

async function eliminarTablero() {
  const { id, nombre } = estado.tablero;
  if (!confirm(`¿Eliminar el tablero "${nombre}" con todas sus columnas y tarjetas?`)) return;
  try {
    await api("DELETE", `/api/tableros/${id}`);
    await cargarTableros();
    mostrarAviso("Tablero eliminado");
  } catch (error) {
    mostrarAviso(error.message, true);
  }
}

// ----- Columnas -----
function abrirDialogoColumna(columna = null) {
  const form = $("#form-columna");
  form.reset();
  form.dataset.id = columna ? columna.id : "";
  $("#dialog-columna-titulo").textContent = columna ? "Renombrar columna" : "Nueva columna";
  if (columna) form.elements.titulo.value = columna.titulo;
  $("#dialog-columna").showModal();
}

async function guardarColumna(e) {
  e.preventDefault();
  const form = e.target;
  const datos = { titulo: form.elements.titulo.value };
  try {
    if (form.dataset.id) {
      await api("PUT", `/api/columnas/${form.dataset.id}`, datos);
    } else {
      await api("POST", `/api/tableros/${estado.tablero.id}/columnas`, datos);
    }
    $("#dialog-columna").close();
    await recargar();
    mostrarAviso("Columna guardada ✓");
  } catch (error) {
    mostrarAviso(error.message, true);
  }
}

async function eliminarColumna(columna) {
  const cantidad = columna.tarjetas.length;
  const aviso = cantidad > 0 ? ` y sus ${cantidad} tarjeta(s)` : "";
  if (!confirm(`¿Eliminar la columna "${columna.titulo}"${aviso}?`)) return;
  try {
    await api("DELETE", `/api/columnas/${columna.id}`);
    await recargar();
    mostrarAviso("Columna eliminada");
  } catch (error) {
    mostrarAviso(error.message, true);
  }
}

// ----- Tarjetas -----
function abrirDialogoTarjeta(tarjeta, columnaId) {
  const form = $("#form-tarjeta");
  const campos = form.elements;
  const editando = tarjeta !== null;
  form.reset();
  form.dataset.id = editando ? tarjeta.id : "";
  form.dataset.columnaId = editando ? tarjeta.columna_id : columnaId;
  $("#dialog-tarjeta-titulo").textContent = editando ? "Editar tarjeta" : "Nueva tarjeta";

  // Selector de columna: permite mover la tarjeta sin arrastrarla
  campos.columna.innerHTML = "";
  for (const columna of estado.tablero.columnas) {
    const opcion = document.createElement("option");
    opcion.value = columna.id;
    opcion.textContent = columna.titulo;
    campos.columna.append(opcion);
  }
  campos.columna.value = form.dataset.columnaId;
  $("#campo-columna").hidden = !editando;
  $("#btn-eliminar-tarjeta").hidden = !editando;

  campos.prioridad.value = "media";
  if (editando) {
    campos.titulo.value = tarjeta.titulo;
    campos.descripcion.value = tarjeta.descripcion;
    campos.prioridad.value = tarjeta.prioridad;
    campos.fecha_limite.value = tarjeta.fecha_limite || "";
  }
  $("#dialog-tarjeta").showModal();
}

async function guardarTarjeta(e) {
  e.preventDefault();
  const form = e.target;
  const campos = form.elements;
  const datos = {
    titulo: campos.titulo.value,
    descripcion: campos.descripcion.value,
    prioridad: campos.prioridad.value,
    fecha_limite: campos.fecha_limite.value || null,
  };
  try {
    if (form.dataset.id) {
      await api("PUT", `/api/tarjetas/${form.dataset.id}`, datos);
      // Si se eligió otra columna, la tarjeta se mueve al final de esa columna
      const nuevaColumnaId = Number(campos.columna.value);
      if (nuevaColumnaId !== Number(form.dataset.columnaId)) {
        const orden = buscarColumna(nuevaColumnaId).tarjetas.length;
        await api("PATCH", `/api/tarjetas/${form.dataset.id}/mover`, { columna_id: nuevaColumnaId, orden });
      }
    } else {
      await api("POST", `/api/columnas/${form.dataset.columnaId}/tarjetas`, datos);
    }
    $("#dialog-tarjeta").close();
    await recargar();
    mostrarAviso("Tarjeta guardada ✓");
  } catch (error) {
    mostrarAviso(error.message, true);
  }
}

async function eliminarTarjeta() {
  const form = $("#form-tarjeta");
  if (!confirm("¿Eliminar esta tarjeta?")) return;
  try {
    await api("DELETE", `/api/tarjetas/${form.dataset.id}`);
    $("#dialog-tarjeta").close();
    await recargar();
    mostrarAviso("Tarjeta eliminada");
  } catch (error) {
    mostrarAviso(error.message, true);
  }
}


/* ---------- 7. Inicio de la aplicación ---------- */

function registrarEventos() {
  $("#select-tablero").addEventListener("change", (e) => cargarTablero(Number(e.target.value)));
  $("#btn-nuevo-tablero").addEventListener("click", () => abrirDialogoTablero());
  $("#btn-crear-primero").addEventListener("click", () => abrirDialogoTablero());
  $("#btn-editar-tablero").addEventListener("click", () => abrirDialogoTablero(estado.tablero));
  $("#btn-eliminar-tablero").addEventListener("click", eliminarTablero);
  $("#btn-nueva-columna").addEventListener("click", () => abrirDialogoColumna());
  $("#btn-eliminar-tarjeta").addEventListener("click", eliminarTarjeta);

  $("#form-tablero").addEventListener("submit", guardarTablero);
  $("#form-columna").addEventListener("submit", guardarColumna);
  $("#form-tarjeta").addEventListener("submit", guardarTarjeta);

  $("#filtro-texto").addEventListener("input", (e) => {
    estado.filtroTexto = e.target.value;
    aplicarFiltros();
  });
  $("#filtro-prioridad").addEventListener("change", (e) => {
    estado.filtroPrioridad = e.target.value;
    aplicarFiltros();
  });

  // Botones "Cancelar" de todas las ventanas modales
  document.querySelectorAll("[data-cerrar]").forEach((boton) => {
    boton.addEventListener("click", () => boton.closest("dialog").close());
  });
}

async function iniciar() {
  registrarEventos();
  try {
    await cargarTableros();
  } catch (error) {
    mostrarAviso("No se pudo conectar con el servidor", true);
  }
}

iniciar();
