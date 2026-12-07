# 💎 Gems' Paradise

A login system with a gem search screen.
**Python (FastAPI)** backend + **JavaScript** frontend + **PostgreSQL** database.

- Register / Login / Logout with hashed passwords (`scrypt`, never plain text)
- Password rules: starts with an uppercase letter, at least 8 characters, at least one number
- Duplicate usernames refused (server check + `UNIQUE` constraint)
- After login: search any gem (Ruby, ပတ္တမြား, Beryl, blue…) and open a detail page with
  Myanmar name, mineral family, colour, hardness, formula, sources and indicative price per carat

## How it works

```
Browser (HTML + JavaScript)  --fetch() JSON-->  Python FastAPI (main.py)  --SQL-->  PostgreSQL
```

| URL | What it is |
|---|---|
| `/login`, `/register`, `/dashboard`, `/gem/{id}` | HTML pages |
| `POST /api/register`, `POST /api/login`, `POST /api/logout` | Account API |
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

## Project structure

```
gem_price_project/
├── main.py              # FastAPI app: pages, JSON API, sessions, validation
├── database.py          # PostgreSQL connection, tables, gem data
├── requirements.txt
├── pages/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── gem.html
└── static/
    ├── style.css
    └── js/
        ├── api.js
        ├── login.js
        ├── register.js
        ├── dashboard.js
        └── gem.js
```

## ဖိုင်တစ်ခုချင်းစီ ရှင်းလင်းချက် (Burmese)

**Python (Backend)**

- **main.py** — FastAPI application ၏ အဓိကဖိုင်ဖြစ်သည်။ HTML စာမျက်နှာများကို ပို့ပေးခြင်း၊ JavaScript မှ ခေါ်သုံးမည့် JSON API များ (`/api/register`, `/api/login`, `/api/logout`, `/api/gems`) ၊ password ကို `generate_password_hash` ဖြင့် hash လုပ်ခြင်း၊ password စည်းမျဉ်းစစ်ဆေးခြင်းနှင့် login ဝင်ထားသူကို session ဖြင့် မှတ်ထားခြင်းတို့ ပါဝင်သည်။
- **database.py** — PostgreSQL နှင့် ချိတ်ဆက်ခြင်း၊ database နှင့် `users`၊ `gems` table များကို အလိုအလျောက်တည်ဆောက်ခြင်း၊ ကျောက်မျက် ၁၄ မျိုး၏ အချက်အလက်များ ထည့်သွင်းခြင်းတို့ ပြုလုပ်သည်။
- **requirements.txt** — လိုအပ်သော Python package များ (FastAPI၊ uvicorn server၊ PostgreSQL driver `psycopg`၊ session အတွက် `itsdangerous`၊ password hash အတွက် `werkzeug`) စာရင်းဖြစ်သည်။

**HTML (pages/)**

- **login.html** — Username၊ Password၊ Login ခလုတ်နှင့် "Create account" ခလုတ်ပါသော ဝင်ရောက်ရန် စာမျက်နှာ။
- **register.html** — Username၊ Password၊ Confirm password ဖြင့် အကောင့်အသစ်ဖွင့်ရန် စာမျက်နှာ။ Password စည်းမျဉ်းများကို အောက်တွင် ပြထားပြီး "Back to login" link ပါသည်။
- **dashboard.html** — Login ဝင်ပြီးနောက် ရောက်သော ကျောက်မျက်ရှာဖွေရေး စာမျက်နှာ။ ကြိုဆိုစာ၊ Logout ခလုတ်နှင့် ရှာဖွေရန် box ပါသည်။
- **gem.html** — ရွေးချယ်ထားသော ကျောက်မျက်၏ အသေးစိတ်ကို ပြသမည့် စာမျက်နှာ။

**JavaScript (static/js/)**

- **api.js** — စာမျက်နှာအားလုံး အတူသုံးသော function များ။ `fetch()` ဖြင့် Python API ကို ခေါ်ခြင်း၊ အနီ error / အစိမ်း success message ပြခြင်းနှင့် Logout လုပ်ခြင်း ပါဝင်သည်။
- **login.js** — Login form ကို `/api/login` သို့ ပို့ပြီး အောင်မြင်လျှင် dashboard သို့ သွားသည်။ မှားလျှင် "Invalid username or password" ကို ပြသည်။ အကောင့်ဖွင့်ပြီးချိန်တွင် "Account created. Please log in." ကိုလည်း ပြသည်။
- **register.js** — Register form ကို `/api/register` သို့ ပို့သည်။ Error ဖြစ်လျှင် username ကို ချန်ထားပြီး password များကို ဖျက်ပစ်သည်။
- **dashboard.js** — အသုံးပြုသူအမည်ကို ပြခြင်း၊ ရှာဖွေထားသော ကျောက်မျက်များကို `/api/gems` မှ ယူပြီး card များအဖြစ် ပြသခြင်း။
- **gem.js** — URL ထဲရှိ id ဖြင့် `/api/gems/{id}` မှ ကျောက်မျက်အချက်အလက်ကို ယူပြီး ပြသခြင်း။

**CSS**

- **static/style.css** — ခရမ်းရင့်/မြစိမ်း gradient နောက်ခံ၊ အလယ်ရှိ အဖြူရောင် card၊ input focus ring၊ ခလုတ်များ၊ alert များနှင့် ကျောက်မျက် grid ဒီဇိုင်း။
