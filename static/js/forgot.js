// Forgot password page.
// Step 1: send the email to /api/forgot-password (a 6-digit code is emailed).
// Step 2: send email + code + new password to /api/reset-password.
// "Resend code" is locked for 60 seconds after each send, with a countdown.
const sendForm = document.getElementById("send-form");
const resetForm = document.getElementById("reset-form");
const resendBtn = document.getElementById("resend");
let email = "";
let countdown = null;

setupShowPassword("show-password", ["password", "confirm_password"]);

function startResendCountdown(seconds) {
  clearInterval(countdown);
  let left = seconds;
  const tick = () => {
    if (left <= 0) {
      clearInterval(countdown);
      resendBtn.disabled = false;
      resendBtn.textContent = "Resend code";
      return;
    }
    resendBtn.disabled = true;
    resendBtn.textContent = `Resend code in ${left}s`;
    left -= 1;
  };
  tick();
  countdown = setInterval(tick, 1000);
}

async function sendCode() {
  const data = await api("/api/forgot-password", { method: "POST", body: { email } });
  document.getElementById("sent-to").textContent = data.email;
  startResendCountdown(data.resend_after || 60);
  return data;
}

sendForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  email = sendForm.email.value.trim();
  try {
    const data = await sendCode();
    showAlert(data.message, "success");
    sendForm.hidden = true;
    resetForm.hidden = false;
    resetForm.code.focus();
  } catch (err) {
    showAlert(err.message);
  }
});

resetForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = {
    email,
    code: resetForm.code.value.trim(),
    password: resetForm.password.value,
    confirm_password: resetForm.confirm_password.value,
  };
  try {
    await api("/api/reset-password", { method: "POST", body });
    window.location.href = "/login?reset=1";
  } catch (err) {
    resetForm.password.value = "";
    resetForm.confirm_password.value = "";
    showAlert(err.message);
  }
});

resendBtn.addEventListener("click", async () => {
  resendBtn.disabled = true;
  try {
    await sendCode();
    resetForm.code.value = "";
    resetForm.code.focus();
    showAlert("A new code has been sent. Earlier codes no longer work.", "success");
  } catch (err) {
    resendBtn.disabled = false;
    showAlert(err.message);
  }
});

document.getElementById("change-email").addEventListener("click", (event) => {
  event.preventDefault();
  hideAlert();
  clearInterval(countdown);
  resetForm.reset();
  resetForm.password.type = resetForm.confirm_password.type = "password";
  resetForm.hidden = true;
  sendForm.hidden = false;
  sendForm.email.focus();
});
