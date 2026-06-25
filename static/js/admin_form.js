// Campos dinámicos de especificaciones (Clave / Valor) en el formulario.
(function () {
  const cont = document.getElementById("specs-rows");
  const tpl = document.getElementById("spec-row-tpl");
  const addBtn = document.getElementById("spec-add");
  if (!cont || !tpl || !addBtn) return;

  function agregarFila() {
    const fila = tpl.content.cloneNode(true);
    cont.appendChild(fila);
    // Foco en el primer input de la fila recién agregada.
    const inputs = cont.querySelectorAll(".spec-row:last-child input");
    if (inputs.length) inputs[0].focus();
  }

  addBtn.addEventListener("click", agregarFila);

  // Quitar fila (delegación de eventos).
  cont.addEventListener("click", function (e) {
    if (e.target.classList.contains("spec-del")) {
      e.target.closest(".spec-row").remove();
    }
  });

  // Si no hay ninguna fila (producto nuevo), arrancamos con una vacía.
  if (!cont.querySelector(".spec-row")) agregarFila();
})();
