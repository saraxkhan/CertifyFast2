const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
let positions = {};

canvas.addEventListener("click", e => {
  const field = document.getElementById("field").value;
  const rect = canvas.getBoundingClientRect();
  const x = e.clientX - rect.left;
  const y = e.clientY - rect.top;

  positions[field] = { x, y };

  ctx.fillText(field, x, y);
});

function save() {
  document.getElementById("positions").value = JSON.stringify(positions);
  document.getElementById("form").submit();
}


