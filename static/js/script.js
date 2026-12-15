/**
 * script.js - Interações do lado do cliente do PlantCare
 * JavaScript puro (Vanilla JS), sem dependências externas.
 */

document.addEventListener("DOMContentLoaded", function () {

  // -----------------------------------------------------------------
  // Menu de navegação responsivo (hamburger)
  // -----------------------------------------------------------------
  var navToggle = document.getElementById("navToggle");
  var mainNav = document.getElementById("mainNav");

  if (navToggle && mainNav) {
    navToggle.addEventListener("click", function () {
      var aberto = mainNav.classList.toggle("open");
      navToggle.setAttribute("aria-expanded", aberto ? "true" : "false");
    });

    // Fecha o menu ao clicar em um link (útil em telas pequenas)
    mainNav.querySelectorAll(".nav-link").forEach(function (link) {
      link.addEventListener("click", function () {
        mainNav.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  // -----------------------------------------------------------------
  // Confirmação antes de excluir registros
  // Qualquer <form data-confirm="texto"> pede confirmação ao usuário
  // antes de ser enviado (usado nos botões de excluir planta).
  // -----------------------------------------------------------------
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (evento) {
      var mensagem = form.getAttribute("data-confirm") || "Confirma esta ação?";
      if (!window.confirm(mensagem)) {
        evento.preventDefault();
      }
    });
  });

  // -----------------------------------------------------------------
  // Fecha mensagens flash automaticamente após alguns segundos
  // -----------------------------------------------------------------
  var flashes = document.querySelectorAll(".flash");
  if (flashes.length > 0) {
    setTimeout(function () {
      flashes.forEach(function (flash) {
        flash.style.transition = "opacity 0.4s ease";
        flash.style.opacity = "0";
        setTimeout(function () {
          flash.style.display = "none";
        }, 400);
      });
    }, 5000);
  }

});
