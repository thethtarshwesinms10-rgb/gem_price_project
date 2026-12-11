// Register page: send the form to /api/register. The server checks, in order:
// required fields -> phone -> email -> password rules -> passwords match
// -> username free -> phone free.
setupShowPassword("show-password", ["password", "confirm_password"]);
setupCountrySelect("country");

document.getElementById("register-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.target;
  const body = {
    username: form.username.value.trim(),
    email: form.email.value.trim(),
    phone: form.phone.value.trim(),
    country: form.country.value,
    password: form.password.value,
    confirm_password: form.confirm_password.value,
  };

  try {
    await api("/api/register", { method: "POST", body });
    window.location.href = "/login?registered=1";
  } catch (err) {
    // Keep what the user typed, but never the passwords.
    form.password.value = "";
    form.confirm_password.value = "";
    showAlert(err.message);
  }
});
