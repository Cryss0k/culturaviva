/* Módulo de autenticación JWT del front (DUEÑO: Pablo).
 * Contrato: window.CV = { login, logout, token, apiFetch } y evento "cv:auth".
 * El token vive en memoria (no en localStorage): recargar la página pide login de nuevo. */
(function () {
  'use strict';

  const URL_TOKEN = '/api/auth/token/';
  const URL_REFRESH = '/api/auth/token/refresh/';
  let access = null;
  let refresh = null;

  function notificar() {
    document.dispatchEvent(new CustomEvent('cv:auth', { detail: { autenticado: Boolean(access) } }));
  }

  async function login(username, password) {
    const resp = await fetch(URL_TOKEN, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
      credentials: 'omit',
    });
    if (!resp.ok) {
      throw new Error(resp.status === 401 ? 'Usuario o contraseña incorrectos.' : 'Error ' + resp.status);
    }
    const data = await resp.json();
    access = data.access;
    refresh = data.refresh;
    pintar();
    notificar();
  }

  function logout() {
    access = null;
    refresh = null;
    pintar();
    notificar();
  }

  async function renovar() {
    if (!refresh) return false;
    const resp = await fetch(URL_REFRESH, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh }),
      credentials: 'omit',
    });
    if (!resp.ok) { logout(); return false; }
    access = (await resp.json()).access;
    return true;
  }

  async function apiFetch(url, opts = {}) {
    const enviar = () => {
      const headers = new Headers(opts.headers || {});
      if (access) headers.set('Authorization', 'Bearer ' + access);
      return fetch(url, { ...opts, headers, credentials: 'omit' });
    };
    let resp = await enviar();
    if (resp.status === 401 && refresh && (await renovar())) resp = await enviar();
    return resp;
  }

  function pintar() {
    const el = document.getElementById('cv-login');
    if (!el) return;
    el.replaceChildren();

    if (access) {
      const insignia = document.createElement('span');
      insignia.className = 'badge bg-success me-2';
      insignia.textContent = 'Sesión JWT activa';
      const salir = document.createElement('button');
      salir.type = 'button';
      salir.className = 'btn btn-sm btn-outline-secondary';
      salir.textContent = 'Cerrar sesión';
      salir.addEventListener('click', logout);
      el.append(insignia, salir);
      return;
    }

    const form = document.createElement('form');
    form.className = 'd-flex flex-wrap gap-2 align-items-center';
    const usuario = document.createElement('input');
    usuario.className = 'form-control form-control-sm w-auto';
    usuario.placeholder = 'Usuario';
    usuario.autocomplete = 'username';
    const clave = document.createElement('input');
    clave.type = 'password';
    clave.className = 'form-control form-control-sm w-auto';
    clave.placeholder = 'Contraseña';
    clave.autocomplete = 'current-password';
    const entrar = document.createElement('button');
    entrar.type = 'submit';
    entrar.className = 'btn btn-sm btn-primary';
    entrar.textContent = 'Ingresar (JWT)';
    const mensaje = document.createElement('span');
    mensaje.className = 'text-danger small';
    form.append(usuario, clave, entrar, mensaje);
    form.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      mensaje.textContent = '';
      try {
        await login(usuario.value, clave.value);
      } catch (e) {
        mensaje.textContent = e.message;
      }
    });
    el.append(form);
  }

  window.CV = { login, logout, token: () => access, apiFetch };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', pintar);
  } else {
    pintar();
  }
})();
