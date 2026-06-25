// Lógica de filas dinámicas de especificaciones (Clave / Valor).
// Reutilizable: se acota a un "scope" (la página de formulario o el modal).
function wireSpecs(scope, options) {
  options = options || {};
  const rows = scope.querySelector(".specs-rows");
  const tpl = scope.querySelector(".spec-row-tpl");
  const addBtn = scope.querySelector(".spec-add");
  if (!rows || !tpl || !addBtn) return null;

  function addRow(clave, valor) {
    const frag = tpl.content.cloneNode(true);
    const row = frag.querySelector(".spec-row");
    if (clave != null) row.querySelector('[name="spec_clave"]').value = clave;
    if (valor != null) row.querySelector('[name="spec_valor"]').value = valor;
    rows.appendChild(frag);
    return rows.lastElementChild;
  }

  // Conectar los handlers una sola vez por scope.
  if (!addBtn.dataset.wired) {
    addBtn.dataset.wired = "1";
    addBtn.addEventListener("click", function () {
      const row = addRow();
      const input = row.querySelector("input");
      if (input) input.focus();
    });
    rows.addEventListener("click", function (e) {
      if (e.target.classList.contains("spec-del")) {
        e.target.closest(".spec-row").remove();
      }
    });
  }

  if (options.ensureOne !== false && !rows.querySelector(".spec-row")) addRow();

  return {
    addRow: addRow,
    clear: function () {
      rows.innerHTML = "";
    },
  };
}
