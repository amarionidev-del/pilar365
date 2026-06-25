// Página de formulario (fallback sin JS del modal): activa las filas de specs.
(function () {
  const form = document.querySelector(".admin-form");
  if (form) wireSpecs(form);
})();
