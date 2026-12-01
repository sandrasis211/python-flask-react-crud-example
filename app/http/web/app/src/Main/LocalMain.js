import React, { useState, useEffect } from "react";

const API = "http://localhost:8084";
const empty = {repo_name: "", description: "", language: ""};

export default function LocalMain() {
  const [token, setToken] = useState(sessionStorage.getItem("token") || "");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(empty);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState("");

  async function api(path, method = "GET", data) {
    const response = await fetch(API + path, {
      method,
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: data ? JSON.stringify(data) : undefined
    });
    const result = await response.json();
    if (!response.ok) throw new Error(JSON.stringify(result.error || result));
    return result;
  }

  async function load() {
    try {
      setItems(await api("/kudos"));
      setError("");
    } catch (e) { setError(e.message); }
  }

  useEffect(() => {
    if (token) load();
  }, [token]);

  async function auth(path) {
    try {
      const result = await api(path, "POST", {email, password});
      sessionStorage.setItem("token", result.token);
      setToken(result.token);
      setError("");
      setPassword("");
    } catch (e) { setError(e.message); }
  }

  async function save(e) {
    e.preventDefault();
    try {
      const id = editing === null ? Date.now() : editing;
      await api(
        editing === null ? "/kudos" : "/kudo/" + id,
        editing === null ? "POST" : "PUT",
        {...form, id}
      );
      setForm(empty);
      setEditing(null);
      load();
    } catch (e) { setError(e.message); }
  }

  async function remove(id) {
    try {
      await api("/kudo/" + id, "DELETE");
      load();
    } catch (e) { setError(e.message); }
  }

  async function logout() {
    try { await api("/logout", "POST"); }
    finally {
      sessionStorage.removeItem("token");
      setToken("");
      setItems([]);
      setForm(empty);
      setEditing(null);
    }
  }

  return (
    <main style={{maxWidth: 900, margin: "40px auto", padding: 24,
      fontFamily: "Arial"}}>
      <h1>Python Flask + React</h1>
      <p>Gestion de repositorios favoritos</p>
      {error && <p style={{color: "red"}}>{error}</p>}

      {!token ? (
        <div>
          <h2>Inicio de sesion</h2>
          <input placeholder="Correo" type="email"
            value={email} onChange={e => setEmail(e.target.value)} />
          <input placeholder="Contrasena" type="password"
            value={password} onChange={e => setPassword(e.target.value)} />
          <button onClick={() => auth("/login")}>Ingresar</button>
          <button onClick={() => auth("/register")}>Registrarse</button>
        </div>
      ) : (
        <div>
          <button onClick={logout}>Cerrar sesion</button>
          <hr />
          <form onSubmit={save}>
            {Object.keys(empty).map(key => (
              <input key={key} placeholder={key}
                required={key === "repo_name"}
                style={{display:"block", width:"95%", padding:10, margin:8}}
                value={form[key] || ""}
                onChange={e => setForm({...form,[key]:e.target.value})} />
            ))}
            <button type="submit">
              {editing === null ? "Registrar" : "Actualizar"}
            </button>
          </form>
          <hr />
          <h2>Repositorios registrados</h2>
          <table width="100%" cellPadding="12">
            <thead><tr>
              <th>Nombre</th><th>Descripcion</th>
              <th>Lenguaje</th><th>Acciones</th>
            </tr></thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td>{item.repo_name}</td>
                  <td>{item.description}</td>
                  <td>{item.language}</td>
                  <td>
                    <button onClick={() => {
                      setEditing(item.id);
                      setForm(item);
                    }}>Editar</button>
                    <button onClick={() => remove(item.id)}>
                      Eliminar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}
