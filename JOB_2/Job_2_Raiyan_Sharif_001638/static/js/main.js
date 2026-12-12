// Green Life Clinic - small client-side helpers
document.addEventListener("DOMContentLoaded", function () {
  // Auto-hide success alerts after 5 seconds
  document.querySelectorAll(".alert-success").forEach(function (el) {
    setTimeout(function () {
      if (window.bootstrap) bootstrap.Alert.getOrCreateInstance(el).close();
    }, 5000);
  });

  // Bootstrap client-side validation on the enquiry form
  const form = document.getElementById("enquiryForm");
  if (form) {
    form.addEventListener("submit", function (event) {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();
      }
      form.classList.add("was-validated");
    });
  }
});
