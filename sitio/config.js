/*
 * ============================================================
 *  CONFIGURACIÓN DEL EMBUDO — Renacer OmniSalud
 *  Llena estos datos UNA sola vez y se actualizan en las 4 páginas.
 *  Lo que dejes vacío ("") aparece en amarillo como [PENDIENTE]
 *  para que no se te olvide antes de publicar.
 * ============================================================
 */
window.RENACER = {
  // --- Tu marca ---
  nombre: "Edgar",
  marca: "Renacer OmniSalud",
  programa: "Programa Renacer 12 Semanas",

  // --- Oferta (pendiente de decidir) ---
  precio: "",          // ej. "$4,997 MXN"
  precioAntes: "",     // opcional, precio tachado. ej. "$7,997 MXN"
  pagosPlazos: "",     // opcional. ej. "o 3 pagos de $1,797 MXN"
  garantiaDias: "",    // opcional. ej. "7". Si lo dejas vacío, la sección de garantía se oculta.

  // --- Links de pago (Stripe, Mercado Pago, Hotmart, PayPal...) ---
  linkPago: "",        // link del pago de contado
  linkPagoPlazos: "",  // opcional, link del pago a plazos

  // --- Clase gratuita (webinar por Zoom) ---
  fechaClase: "",      // ej. "Jueves 15 de octubre · 8:00 pm (hora CDMX)"
  linkZoom: "",        // link de la sala de Zoom
  linkWhatsapp: "",    // link al grupo de WhatsApp de recordatorios

  // --- Formularios ---
  // Endpoint donde se guardan los registros (Formspree, Make, Zapier, tu CRM...).
  // Si lo dejas vacío, el formulario solo redirige a la página de gracias (modo prueba).
  formEndpoint: "",

  // --- Contacto ---
  emailContacto: "",
  whatsappContacto: ""  // ej. "https://wa.me/5215512345678"
};
