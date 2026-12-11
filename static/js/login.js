// Login page: show the "account created" message, then send the form to /api/login.
const params = new URLSearchParams(location.search);
if (params.get("registered") === "1") {
  showAlert("Account created. Please log in.", "success");
} else if (params.get("reset") === "1") {
  showAlert("Password updated. Please log in.", "success");
}
if (location.search) history.replaceState(null, "", "/login"); // don't show it again on refresh

setupShowPassword("show-password", ["password"]);

document.getElementById("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.target;
  const username = form.username.value.trim();
  const password = form.password.value;

  if (!username || !password.trim()) {
    showAlert("All fields are required.");
    return;
  }

  try {
    await api("/api/login", { method: "POST", body: { username, password } });
    window.location.href = "/dashboard";
  } catch (err) {
    form.password.value = ""; // never keep the password
    showAlert(err.message);
  }
});
