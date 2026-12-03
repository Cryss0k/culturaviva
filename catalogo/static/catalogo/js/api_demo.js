/* Front de la API de espectáculos (DUEÑO: Cristian). Usa GET, POST, PUT y DELETE. */
(function () {
  'use strict';

  const API = '/api/espectaculos/';
  const $ = (id) => document.getElementById(id);
  const tbody = $('tabla-body');
  const form = $('form-espectaculo');
  const aviso = $('cv-estado');

  // Usa el módulo JWT de Pablo (window.CV) si existe; si no, fetch normal sin cookies de sesión.
  function apiFetch(url, opts = {}) {
    if (window.CV && typeof window.CV.apiFetch === 'function') return window.CV.apiFetch(url, opts);
    return fetch(url, { ...opts, credentials: 'omit' });
  }

  function mostrar(tipo, texto) {
    aviso.className = 'alert alert-' + tipo;
    aviso.textContent = texto;
  }

  async function leerError(resp) {
    if (resp.status === 401) return 'No autorizado (401): inicia sesión con JWT.';
    try {
      const data = await resp.json();
      return Object.entries(data)
        .map(([k, v]) => k + ': ' + (Array.isArray(v) ? v.join(' ') : v)).join(' | ');
    } catch (e) {
      return 'Error ' + resp.status;
    }
  }

  function celda(texto, clase) {
    const td = document.createElement('td');
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
  }

  function fila(e) {
    const tr = document.createElement('tr');
    tr.append(
      celda(e.id), celda(e.codigo), celda(e.titulo), celda(e.genero_nombre),
      celda(new Date(e.fecha_funcion).toLocaleString('es-CL')),
      celda('$' + Number(e.precio_entrada).toLocaleString('es-CL'), 'text-end'),
      celda(e.estado));
    const acciones = document.createElement('td');
    acciones.className = 'text-end text-nowrap';
    const editar = document.createElement('button');
    editar.className = 'btn btn-sm btn-outline-primary me-1';
    editar.textContent = 'Editar (PUT)';
    editar.addEventListener('click', () => cargarEnFormulario(e));
    const borrar = document.createElement('button');
    borrar.className = 'btn btn-sm btn-outline-danger';
    borrar.textContent = 'Eliminar (DELETE)';
    borrar.addEventListener('click', () => eliminar(e));
    acciones.append(editar, borrar);
    tr.append(acciones);
    return tr;
  }

  async function cargar() {
    const resp = await apiFetch(API);
    if (!resp.ok) {
      tbody.replaceChildren();
      mostrar('danger', 'GET ' + API + ' → ' + resp.status + '. ' + (await leerError(resp)));
      return;
    }
    const datos = await resp.json();
    tbody.replaceChildren(...datos.map(fila));
    mostrar('success', 'GET ' + API + ' → ' + resp.status + ' (' + datos.length + ' registros)');
  }

  function cargarEnFormulario(e) {
    $('f-id').value = e.id;
    $('f-codigo').value = e.codigo;
    $('f-titulo').value = e.titulo;
    $('f-genero').value = e.genero;
    $('f-descripcion').value = e.descripcion;
    $('f-elenco').value = e.elenco;
    $('f-sala').value = e.sala;
    $('f-fecha').value = e.fecha_funcion.slice(0, 16);   // hora local para datetime-local
    $('f-duracion').value = e.duracion_minutos;
    $('f-aforo').value = e.aforo;
    $('f-disponibles').value = e.entradas_disponibles;
    $('f-precio').value = e.precio_entrada;
    $('f-estado').value = e.estado;
    $('f-activo').checked = e.activo;
    $('btn-guardar').textContent = 'Guardar cambios (PUT)';
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function limpiar() {
    form.reset();
    $('f-id').value = '';
    $('btn-guardar').textContent = 'Crear (POST)';
  }

  function leerFormulario() {
    return {
      genero: Number($('f-genero').value),
      codigo: $('f-codigo').value.trim().toUpperCase(),
      titulo: $('f-titulo').value.trim(),
      descripcion: $('f-descripcion').value.trim(),
      elenco: $('f-elenco').value.trim(),
      sala: $('f-sala').value.trim(),
      fecha_funcion: $('f-fecha').value,
      duracion_minutos: Number($('f-duracion').value),
      aforo: Number($('f-aforo').value),
      entradas_disponibles: Number($('f-disponibles').value),
      precio_entrada: Number($('f-precio').value),
      estado: $('f-estado').value,
      activo: $('f-activo').checked,
    };
  }

  async function guardar(ev) {
    ev.preventDefault();
    const id = $('f-id').value;
    const metodo = id ? 'PUT' : 'POST';
    const url = id ? API + id + '/' : API;
    const resp = await apiFetch(url, {
      method: metodo,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(leerFormulario()),
    });
    if (!resp.ok) {
      mostrar('danger', metodo + ' ' + url + ' → ' + resp.status + '. ' + (await leerError(resp)));
      return;
    }
    mostrar('success', metodo + ' ' + url + ' → ' + resp.status);
    limpiar();
    await cargar();
  }

  async function eliminar(e) {
    if (!window.confirm('¿Eliminar «' + e.titulo + '»?')) return;
    const url = API + e.id + '/';
    const resp = await apiFetch(url, { method: 'DELETE' });
    if (resp.status !== 204) {
      mostrar('danger', 'DELETE ' + url + ' → ' + resp.status + '. ' + (await leerError(resp)));
      return;
    }
    mostrar('success', 'DELETE ' + url + ' → 204');
    await cargar();
  }

  form.addEventListener('submit', guardar);
  $('btn-cancelar').addEventListener('click', limpiar);
  $('btn-recargar').addEventListener('click', cargar);
  document.addEventListener('cv:auth', cargar);   // recarga al iniciar/cerrar sesión JWT
  cargar();
})();
