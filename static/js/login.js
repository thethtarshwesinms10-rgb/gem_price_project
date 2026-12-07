// Login page: show the "account created" message, then send the form to /api/login.
if (new URLSearchParams(location.search).get("registered") === "1") {
  showAlert("Account created. Please log in.", "success");
  history.replaceState(null, "", "/login"); // don't show it again on refresh
}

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
