# 💎 Gems' Paradise

A login system with a gem search screen.
**Python (FastAPI)** backend + **JavaScript** frontend + **PostgreSQL** database.

- Register / Login / Logout with hashed passwords (`scrypt`, never plain text)
- Password rules: starts with an uppercase letter, at least 8 characters, at least one number
- Duplicate usernames refused (server check + `UNIQUE` constraint)
- Register asks for **email (required, unique)** and **phone number (required, unique)** with a
  **country dropdown for every country**; numbers are validated with Google's
  `phonenumbers` library and saved in international form (e.g. `+818016544695`)
- **Show password** checkbox on login, register and reset pages
- **Forgot password**: enter your email → a 6-digit code is emailed (Gmail, free) →
  enter the code and a new password. Codes are hashed, expire after 10 minutes,
  allow 5 wrong tries. **Resend code** button with a 60-second countdown;
  a new code cancels the old one
- After login: search any gem (Ruby, ပတ္တမြား, Beryl, blue…) and open a detail page with
  Myanmar name, mineral family, colour, hardness, formula, sources and indicative price per carat

## How it works

```
Browser (HTML + JavaScript)  --fetch() JSON-->  Python FastAPI (main.py)  --SQL-->  PostgreSQL
```

| URL | What it is |
|---|---|
| `/login`, `/register`, `/forgot-password`, `/dashboard`, `/gem/{id}` | HTML pages |
| `POST /api/register`, `POST /api/login`, `POST /api/logout` | Account API |
| `POST /api/forgot-password`, `POST /api/reset-password` | Password reset by email code |
| `GET /api/me`, `GET /api/gems?q=ruby`, `GET /api/gems/{id}` | Data API (login required) |
| `/docs` | Automatic API documentation from FastAPI |

## Run on Windows

1. Install **Python 3.10+** (tick "Add python.exe to PATH") and make sure PostgreSQL is running.
2. In the project folder:

   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Tell the app how to reach PostgreSQL: copy `.env.example` to `.env` and put your
   `postgres` password in place of `YOUR_PASSWORD`. (`.env` is never uploaded to GitHub.)

   ```
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/gems_paradise
   ```

   The `gems_paradise` database, the `users` and `gems` tables, and the gem data are created
   automatically on first run.
4. Start the server:

   ```powershell
   python main.py
   ```

5. Open http://127.0.0.1:8000

Optional: set `$env:SECRET_KEY = "some-long-random-text"` so logins survive a restart.

### Email codes (Forgot password)

- **Development (default):** with no Gmail settings, the code is printed in the terminal
  where `python main.py` runs, e.g. `[DEV EMAIL] to you@example.com: ... Your password reset code is: 482913`.
- **Real email (free):** use a Gmail account.
  1. Turn on **2-Step Verification** for that Google account.
  2. Create an **App password** at https://myaccount.google.com/apppasswords (any name, e.g. "Gems Paradise").
  3. Add to `.env` and restart the server:

     ```
     GMAIL_ADDRESS=yourname@gmail.com
     GMAIL_APP_PASSWORD=abcd efgh ijkl mnop
     ```

  Codes then arrive in the user's inbox (check spam the first time).

## Deploy free on Render

The repo contains a `render.yaml` Blueprint (free web service + free PostgreSQL).

1. Push this project to GitHub.
2. Sign in at https://dashboard.render.com with GitHub → **New** → **Blueprint** →
   pick this repository → **Apply**.
3. When it is live, open `https://gems-paradise.onrender.com` (Render shows the exact URL).

Free plan notes: the site sleeps after 15 minutes without visitors (the first visit then
takes about a minute), and the free database expires after 30 days unless upgraded.
To email real reset codes, set `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD` under the
service's **Environment** tab; otherwise codes appear in the service **Logs**.

## Project structure

```
gem_price_project/
├── main.py              # FastAPI app: pages, JSON API, sessions, validation
├── database.py          # PostgreSQL connection, tables, gem data
├── mailer.py            # emails reset codes (Gmail, or prints in dev)
├── requirements.txt
├── render.yaml          # Render deploy settings (free web service + database)
├── pages/
│   ├── login.html
│   ├── register.html
│   ├── forgot.html
│   ├── dashboard.html
│   └── gem.html
└── static/
    ├── style.css
    └── js/
        ├── api.js
        ├── login.js
        ├── register.js
        ├── forgot.js
        ├── dashboard.js
        └── gem.js
```

## ဖိုင်တစ်ခုချင်းစီ ရှင်းလင်းချက် (Burmese)

**Python (Backend)**

- **main.py** — FastAPI application ၏ အဓိကဖိုင်ဖြစ်သည်။ HTML စာမျက်နှာများကို ပို့ပေးခြင်း၊ JavaScript မှ ခေါ်သုံးမည့် JSON API များ (`/api/register`, `/api/login`, `/api/logout`, `/api/gems`) ၊ password ကို `generate_password_hash` ဖြင့် hash လုပ်ခြင်း၊ password စည်းမျဉ်းစစ်ဆေးခြင်း၊ ဖုန်းနံပါတ်/email စစ်ဆေးခြင်း (username၊ email၊ ဖုန်း တစ်ခုစီ တစ်ကြိမ်သာ သုံးခွင့်)၊ Forgot password အတွက် code ထုတ်ပေးခြင်းနှင့် စစ်ဆေးခြင်း (`/api/forgot-password`, `/api/reset-password`) နှင့် login ဝင်ထားသူကို session ဖြင့် မှတ်ထားခြင်းတို့ ပါဝင်သည်။
- **database.py** — PostgreSQL နှင့် ချိတ်ဆက်ခြင်း၊ database နှင့် `users`၊ `gems` table များကို အလိုအလျောက်တည်ဆောက်ခြင်း၊ ကျောက်မျက် ၁၄ မျိုး၏ အချက်အလက်များ ထည့်သွင်းခြင်းတို့ ပြုလုပ်သည်။ `users` table တွင် `email`၊ `phone` column များ ထပ်ထည့်ပြီး reset code များ (hash လုပ်ထားသည်) သိမ်းရန် `password_resets` table ကို တည်ဆောက်သည်။
- **mailer.py** — Forgot password code ကို email ဖြင့် ပို့ပေးသောဖိုင်။ `.env` ထဲတွင် `GMAIL_ADDRESS` နှင့် `GMAIL_APP_PASSWORD` ထည့်ထားလျှင် Gmail မှတစ်ဆင့် အခမဲ့ ပို့ပြီး၊ မထည့်ထားလျှင် (development) server terminal တွင် code ကို print ထုတ်ပြသည်။
- **requirements.txt** — လိုအပ်သော Python package များ (FastAPI၊ uvicorn server၊ PostgreSQL driver `psycopg`၊ session အတွက် `itsdangerous`၊ password hash အတွက် `werkzeug`၊ `.env` ဖတ်ရန် `python-dotenv`၊ ဖုန်းနံပါတ်စစ်ရန် `phonenumbers`) စာရင်းဖြစ်သည်။

**HTML (pages/)**

- **login.html** — Username၊ Password၊ "Show password" checkbox၊ "Forgot password?" link၊ Login ခလုတ်နှင့် "Create account" ခလုတ်ပါသော ဝင်ရောက်ရန် စာမျက်နှာ။
- **register.html** — Username၊ Email (မဖြစ်မနေ ဖြည့်ရမည်)၊ နိုင်ငံရွေးချယ်ရန် dropdown နှင့် Phone number (မဖြစ်မနေ ဖြည့်ရမည်)၊ Password၊ Confirm password နှင့် password နှစ်ခုလုံးကို မြင်နိုင်စေသော "Show password" checkbox ဖြင့် အကောင့်အသစ်ဖွင့်ရန် စာမျက်နှာ။ Password စည်းမျဉ်းများကို အောက်တွင် ပြထားပြီး "Back to login" link ပါသည်။
- **forgot.html** — Password မေ့သွားလျှင် သုံးရန် စာမျက်နှာ။ အဆင့် ၁ - Email ထည့်ပြီး "Send code" နှိပ်ရသည်။ အဆင့် ၂ - Email ဖြင့်ရသော ဂဏန်း ၆ လုံး code၊ password အသစ်နှင့် confirm ကို ထည့်ရသည်။
- **dashboard.html** — Login ဝင်ပြီးနောက် ရောက်သော ကျောက်မျက်ရှာဖွေရေး စာမျက်နှာ။ ကြိုဆိုစာ၊ Logout ခလုတ်နှင့် ရှာဖွေရန် box ပါသည်။
- **gem.html** — ရွေးချယ်ထားသော ကျောက်မျက်၏ အသေးစိတ်ကို ပြသမည့် စာမျက်နှာ။

**JavaScript (static/js/)**

- **api.js** — စာမျက်နှာအားလုံး အတူသုံးသော function များ။ `fetch()` ဖြင့် Python API ကို ခေါ်ခြင်း၊ အနီ error / အစိမ်း success message ပြခြင်းနှင့် Logout လုပ်ခြင်း၊ "Show password" checkbox ဖြင့် password ကို ပြ/ဖျောက် လုပ်ခြင်း (`setupShowPassword`) နှင့် နိုင်ငံအားလုံးပါသော dropdown (`setupCountrySelect`) ပါဝင်သည်။
- **login.js** — Login form ကို `/api/login` သို့ ပို့ပြီး အောင်မြင်လျှင် dashboard သို့ သွားသည်။ မှားလျှင် "Invalid username or password" ကို ပြသည်။ အကောင့်ဖွင့်ပြီးချိန်တွင် "Account created. Please log in." ကိုလည်း ပြသည်။
- **register.js** — Register form (email၊ phone အပါအဝင်) ကို `/api/register` သို့ ပို့သည်။ Error ဖြစ်လျှင် username ကို ချန်ထားပြီး password များကို ဖျက်ပစ်သည်။
- **forgot.js** — Email ကို `/api/forgot-password` သို့ ပို့ပြီး code ပို့ခိုင်းသည်။ ထို့နောက် code နှင့် password အသစ်ကို `/api/reset-password` သို့ ပို့သည်။ အောင်မြင်လျှင် login စာမျက်နှာတွင် "Password updated. Please log in." ကို ပြသည်။ "Resend code" ခလုတ်ဖြင့် code အသစ် ပြန်တောင်းနိုင်ပြီး ၆၀ စက္ကန့် countdown ပြသည်။ Code အသစ်ရလျှင် အဟောင်း အလုပ်မလုပ်တော့ပါ။
- **dashboard.js** — အသုံးပြုသူအမည်ကို ပြခြင်း၊ ရှာဖွေထားသော ကျောက်မျက်များကို `/api/gems` မှ ယူပြီး card များအဖြစ် ပြသခြင်း။
- **gem.js** — URL ထဲရှိ id ဖြင့် `/api/gems/{id}` မှ ကျောက်မျက်အချက်အလက်ကို ယူပြီး ပြသခြင်း။

**CSS**

- **static/style.css** — ခရမ်းရင့်/မြစိမ်း gradient နောက်ခံ၊ အလယ်ရှိ အဖြူရောင် card၊ input focus ring၊ ခလုတ်များ၊ alert များနှင့် ကျောက်မျက် grid ဒီဇိုင်း။
