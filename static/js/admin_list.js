// Modal de crear/editar producto sobre el listado del admin.
// Mejora progresiva: los botones son links a /admin/nuevo|editar; si hay JS,
// interceptamos y abrimos el modal. El form se envía normal (POST) y la página
// recarga mostrando el flash.
(function () {
  const modal = document.getElementById("prodModal");
  const form = document.getElementById("prodForm");
  if (!modal || !form) return;

  const titulo = document.getElementById("prodModalTitle");
  const submitBtn = document.getElementById("prodSubmit");
  const preview = form.querySelector(".form-preview");
  const imgHint = form.querySelector(".img-hint");
  const datos = JSON.parse(
    document.getElementById("productos-admin-data").textContent
  );
  const porId = Object.fromEntries(datos.map((p) => [p.id, p]));
  const specs = wireSpecs(form, { ensureOne: false });

  function setCampo(nombre, valor) {
    const el = form.querySelector('[name="' + nombre + '"]');
    if (el) el.value = valor;
  }

  function abrir() {
    modal.classList.add("open");
    document.body.style.overflow = "hidden";
  }
  function cerrar() {
    modal.classList.remove("open");
    document.body.style.overflow = "";
  }

  function abrirCrear(action) {
    form.reset();
    form.action = action;
    titulo.textContent = "Nuevo producto";
    submitBtn.textContent = "Crear producto";
    setCampo("precio", 0);
    specs.clear();
    specs.addRow();
    if (preview) {
      preview.hidden = true;
      preview.removeAttribute("src");
    }
    if (imgHint) imgHint.hidden = true;
    abrir();
  }

  function abrirEditar(action, id) {
    const p = porId[id];
    if (!p) {
      window.location = action; // fallback: ir a la página
      return;
    }
    form.reset();
    form.action = action;
    titulo.textContent = "Editar producto";
    submitBtn.textContent = "Guardar cambios";
    setCampo("nombre", p.nombre);
    setCampo("categoria", p.categoria);
    setCampo("precio", p.precio);
    setCampo("descripcion", p.descripcion);
    form.querySelector('[name="destacado"]').checked = !!p.destacado;
    form.querySelector('[name="oferta"]').checked = !!p.oferta;
    specs.clear();
    const entradas = Object.entries(p.specs || {});
    if (entradas.length) entradas.forEach(([k, v]) => specs.addRow(k, v));
    else specs.addRow();
    if (preview) {
      if (p.img) {
        preview.src = p.img;
        preview.hidden = false;
        if (imgHint) imgHint.hidden = false;
      } else {
        preview.hidden = true;
        preview.removeAttribute("src");
        if (imgHint) imgHint.hidden = true;
      }
    }
    abrir();
  }

  // Botón "+ Nuevo producto".
  const btnNuevo = document.getElementById("btnNuevo");
  if (btnNuevo) {
    btnNuevo.addEventListener("click", function (e) {
      e.preventDefault();
      abrirCrear(btnNuevo.getAttribute("href"));
    });
  }

  // Botones "Editar" de cada fila.
  document.querySelectorAll("a[data-edit]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      abrirEditar(a.getAttribute("href"), Number(a.dataset.edit));
    });
  });

  // Cierre.
  modal.addEventListener("click", function (e) {
    if (e.target === modal) cerrar();
  });
  modal.querySelectorAll(".modal-close, [data-close]").forEach(function (el) {
    el.addEventListener("click", cerrar);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && modal.classList.contains("open")) cerrar();
  });

  // --- Modal de confirmación de borrado -------------------------------------
  const delModal = document.getElementById("delModal");
  if (delModal) {
    const delNombre = document.getElementById("delNombre");
    const delConfirm = document.getElementById("delConfirm");
    let formPendiente = null;

    function abrirDel() {
      delModal.classList.add("open");
      document.body.style.overflow = "hidden";
    }
    function cerrarDel() {
      delModal.classList.remove("open");
      document.body.style.overflow = "";
      formPendiente = null;
    }

    // Interceptar el envío de cada form de borrado.
    document.querySelectorAll(".del-form").forEach(function (f) {
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        formPendiente = f;
        delNombre.textContent = f.dataset.nombre || "";
        abrirDel();
      });
    });

    // Confirmar: enviar el form (form.submit() no dispara el listener de submit).
    delConfirm.addEventListener("click", function () {
      if (formPendiente) formPendiente.submit();
    });

    delModal.addEventListener("click", function (e) {
      if (e.target === delModal) cerrarDel();
    });
    delModal.querySelectorAll(".modal-close, [data-close]").forEach(function (el) {
      el.addEventListener("click", cerrarDel);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && delModal.classList.contains("open")) cerrarDel();
    });
  }
})();
