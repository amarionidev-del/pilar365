// Pilar 325 — filtros, ordenamiento y modal de detalle.
// Las tarjetas vienen renderizadas desde Flask; acá sólo se muestran/ocultan,
// se reordenan y se abre el modal. No hay carrito de ventas.

const PRODUCTOS = JSON.parse(
  document.getElementById("productos-data").textContent
);
const PRODUCTOS_POR_ID = Object.fromEntries(PRODUCTOS.map((p) => [p.id, p]));

const grid = document.getElementById("grid");
const countEl = document.getElementById("count");
const cards = Array.from(grid.querySelectorAll(".card"));

let catActiva = "todos";
let orden = "destacado";

function aplicar() {
  // 1) Filtrar por categoría.
  let visibles = cards.filter(
    (c) => catActiva === "todos" || c.dataset.categoria === catActiva
  );

  // 2) Ordenar las visibles.
  const num = (c) => Number(c.dataset.precio);
  if (orden === "menor") {
    visibles.sort((a, b) => num(a) - num(b));
  } else if (orden === "mayor") {
    visibles.sort((a, b) => num(b) - num(a));
  } else if (orden === "az") {
    visibles.sort((a, b) =>
      a.dataset.nombre.localeCompare(b.dataset.nombre, "es")
    );
  } else {
    visibles.sort(
      (a, b) => Number(b.dataset.destacado) - Number(a.dataset.destacado)
    );
  }

  // 3) Reflejar en el DOM: ocultar las que no entran, reordenar las visibles.
  cards.forEach((c) => (c.style.display = "none"));
  visibles.forEach((c) => {
    c.style.display = "";
    grid.appendChild(c);
  });

  const n = visibles.length;
  countEl.textContent = n + " producto" + (n !== 1 ? "s" : "");
}

// --- Filtros por categoría ---------------------------------------------------
document.querySelectorAll(".filter-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    catActiva = btn.dataset.cat;
    document
      .querySelectorAll(".filter-btn")
      .forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    aplicar();
  });
});

// --- Ordenamiento ------------------------------------------------------------
document.getElementById("sortSelect").addEventListener("change", (e) => {
  orden = e.target.value;
  aplicar();
});

// --- Modal de detalle --------------------------------------------------------
function openModal(id) {
  const p = PRODUCTOS_POR_ID[id];
  if (!p) return;
  document.getElementById("modalCat").textContent = p.categoria
    .replace(/-/g, " ")
    .toUpperCase();
  document.getElementById("modalName").textContent = p.nombre;
  document.getElementById("modalDesc").textContent = p.descripcion;
  document.getElementById("modalPrice").textContent = p.precio;
  document.getElementById("modalWa").href = p.wa;
  document.getElementById("modalImg").innerHTML =
    '<img src="' + p.img + '" alt="' + p.nombre + '">';
  document.getElementById("modalSpecs").innerHTML = Object.entries(p.specs)
    .map(
      ([k, v]) =>
        '<div class="spec"><div class="spec-label">' +
        k +
        '</div><div class="spec-val">' +
        v +
        "</div></div>"
    )
    .join("");
  document.getElementById("modal").classList.add("open");
  document.body.style.overflow = "hidden";
}

function closeModal() {
  document.getElementById("modal").classList.remove("open");
  document.body.style.overflow = "";
}

function closeModalOutside(e) {
  if (e.target === document.getElementById("modal")) closeModal();
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeModal();
});

// --- Scroll reveal ----------------------------------------------------------
// Aparición suave de tarjetas y secciones al entrar en viewport.
(function () {
  const elementos = document.querySelectorAll(".reveal");
  if (!("IntersectionObserver" in window) || !elementos.length) {
    elementos.forEach((el) => el.classList.add("in"));
    return;
  }
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) entry.target.classList.add("in");
      });
    },
    { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
  );
  // Stagger sutil entre tarjetas de la grilla.
  let i = 0;
  elementos.forEach((el) => {
    if (el.classList.contains("card")) {
      el.style.transitionDelay = (i % 8) * 45 + "ms";
      i++;
    }
    io.observe(el);
  });
})();

// Estado inicial.
aplicar();
