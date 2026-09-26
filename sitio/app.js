/* Lógica compartida de las 4 páginas. No necesitas editar este archivo:
   los datos se cambian en config.js */
(function () {
  var C = window.RENACER || {};

  // Rellena textos: <span data-cfg="precio"></span>
  document.querySelectorAll("[data-cfg]").forEach(function (el) {
    var key = el.getAttribute("data-cfg");
    var val = C[key];
    if (val) {
      el.textContent = val;
    } else if (!el.hasAttribute("data-optional")) {
      el.textContent = "[PENDIENTE: " + key + "]";
      el.classList.add("pendiente");
    } else {
      el.remove();
    }
  });

  // Rellena links: <a data-cfg-href="linkZoom">
  document.querySelectorAll("[data-cfg-href]").forEach(function (el) {
    var key = el.getAttribute("data-cfg-href");
    if (C[key]) {
      el.href = C[key];
    } else {
      el.addEventListener("click", function (e) {
        e.preventDefault();
        alert("Falta configurar \"" + key + "\" en config.js");
      });
      el.classList.add("sin-link");
    }
  });

  // Muestra bloques solo si el dato existe: <div data-if="garantiaDias">
  document.querySelectorAll("[data-if]").forEach(function (el) {
    if (!C[el.getAttribute("data-if")]) el.remove();
  });

  // Año del footer
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  // Guarda el nombre para personalizar la siguiente página
  function recordar(form) {
    try {
      var n = form.querySelector("[name=nombre]");
      var m = form.querySelector("[name=email]");
      if (n) sessionStorage.setItem("renacer_nombre", n.value.trim().split(" ")[0]);
      if (m) sessionStorage.setItem("renacer_email", m.value.trim());
    } catch (e) {}
  }

  // Formulario de registro a la clase (landing)
  document.querySelectorAll("form[data-registro]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      recordar(form);
      var btn = form.querySelector("button[type=submit]");
      if (btn) { btn.disabled = true; btn.textContent = "Guardando tu lugar…"; }
      var destino = form.getAttribute("data-destino") || "gracias.html";
      if (!C.formEndpoint) { location.href = destino; return; }
      fetch(C.formEndpoint, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: new FormData(form)
      }).finally(function () { location.href = destino; });
    });
  });

  // Formulario de compra: guarda datos y manda al link de pago
  document.querySelectorAll("form[data-compra]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      recordar(form);
      var plan = (form.querySelector("[name=plan]:checked") || {}).value || "contado";
      var link = plan === "plazos" && C.linkPagoPlazos ? C.linkPagoPlazos : C.linkPago;
      if (!link) {
        alert("Falta configurar el link de pago (linkPago) en config.js");
        return;
      }
      var btn = form.querySelector("button[type=submit]");
      if (btn) { btn.disabled = true; btn.textContent = "Llevándote al pago seguro…"; }
      var ir = function () { location.href = link; };
      if (!C.formEndpoint) return ir();
      var datos = new FormData(form);
      datos.append("etapa", "inicio-de-compra");
      fetch(C.formEndpoint, { method: "POST", headers: { Accept: "application/json" }, body: datos })
        .finally(ir);
    });
  });

  // Página de gracias: personaliza nombre y modo (registro o compra)
  var nombreEl = document.querySelectorAll("[data-nombre]");
  if (nombreEl.length) {
    var nombre = "";
    try { nombre = sessionStorage.getItem("renacer_nombre") || ""; } catch (e) {}
    nombreEl.forEach(function (el) { el.textContent = nombre ? ", " + nombre : ""; });
  }
  var modo = new URLSearchParams(location.search).get("compra") ? "compra" : "registro";
  document.querySelectorAll("[data-modo]").forEach(function (el) {
    if (el.getAttribute("data-modo") !== modo) el.remove();
  });

  // Preguntas frecuentes: solo una abierta a la vez
  document.querySelectorAll(".faq details").forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (!d.open) return;
      document.querySelectorAll(".faq details").forEach(function (o) { if (o !== d) o.open = false; });
    });
  });
})();
