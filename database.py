"""PostgreSQL connection, table setup and gem seed data for Gems' Paradise."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo
from psycopg.rows import dict_row

# Read settings (DATABASE_URL, SECRET_KEY) from the .env file next to this file.
load_dotenv(Path(__file__).resolve().parent / ".env")

# Connection string. Set DATABASE_URL in .env (or as an environment variable).
DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/gems_paradise"
)

# Indicative retail price ranges (USD per carat) for good commercial quality.
# Fine / record stones can be far higher.
GEMS = [
    ("Ruby", "ပတ္တမြား", "Corundum", "Red to pinkish / purplish red", "9",
     "Al2O3 (Cr)", "Myanmar (Mogok), Thailand, Sri Lanka, Mozambique",
     1000, 15000,
     "The king of gems. Burmese 'pigeon's blood' rubies from Mogok are the most "
     "prized red stones in the world. Strong red fluorescence comes from chromium."),
    ("Sapphire", "နီလာ", "Corundum", "Blue (also pink, yellow, white)", "9",
     "Al2O3 (Fe, Ti)", "Sri Lanka, Myanmar, Kashmir, Madagascar",
     500, 10000,
     "Same mineral as ruby. Royal-blue Burmese and Kashmir sapphires command "
     "top prices. Very hard and durable, ideal for everyday rings."),
    ("Emerald", "မြ", "Beryl", "Green to bluish green", "7.5 - 8",
     "Be3Al2Si6O18 (Cr, V)", "Colombia, Zambia, Brazil",
     500, 8000,
     "The green variety of beryl. Almost all emeralds have inclusions "
     "(called 'jardin'), and most are oiled to improve clarity."),
    ("Diamond", "စိန်", "Diamond", "Colourless, also fancy colours", "10",
     "C", "Botswana, Russia, Canada, South Africa",
     2000, 20000,
     "The hardest natural material. Valued by the 4Cs: cut, colour, clarity "
     "and carat weight."),
    ("Pearl", "ပုလဲ", "Organic (nacre)", "White, cream, golden, black", "2.5 - 4.5",
     "CaCO3 (aragonite) + conchiolin", "Myanmar (Mergui), Australia, Japan, Tahiti",
     50, 2000,
     "Formed inside oysters. Myanmar's South Sea pearls from the Mergui "
     "Archipelago are known for their size and silky lustre. Priced per piece "
     "more often than per carat."),
    ("Coral", "သန္တာ", "Organic (calcite)", "Red, pink, orange, white", "3 - 4",
     "CaCO3", "Mediterranean, Japan, Taiwan",
     20, 500,
     "Skeleton of marine animals. Deep 'oxblood' red is the most valuable "
     "colour. One of the nine Navaratna gems."),
    ("Hessonite Garnet", "ဂေါမုတ်", "Garnet (grossular)", "Honey to cinnamon orange", "6.5 - 7.5",
     "Ca3Al2(SiO4)3", "Sri Lanka, India, Tanzania",
     20, 300,
     "Orange-brown grossular garnet with a typical 'treacle' look inside. "
     "One of the nine Navaratna gems."),
    ("Cat's Eye Chrysoberyl", "ကြောင်မျက်", "Chrysoberyl", "Honey yellow to green", "8.5",
     "BeAl2O4", "Sri Lanka, India, Brazil",
     300, 5000,
     "Shows a sharp band of light (chatoyancy) across a cabochon. The finest "
     "show a 'milk and honey' effect."),
    ("Topaz", "ဥဿဖရား", "Topaz", "Yellow, blue, pink, colourless", "8",
     "Al2SiO4(F,OH)2", "Brazil, Myanmar, Sri Lanka, Pakistan",
     10, 1500,
     "Most blue topaz is irradiated colourless topaz. Imperial (orange-pink) "
     "topaz is the most valuable."),
    ("Jadeite Jade", "ကျောက်စိမ်း", "Pyroxene (jadeite)", "Green, lavender, white, black", "6.5 - 7",
     "NaAlSi2O6", "Myanmar (Hpakant, Kachin State)",
     10, 50000,
     "Myanmar produces almost all gem-quality jadeite. Translucent 'imperial' "
     "emerald-green jade is one of the most expensive gems on earth. Usually "
     "priced per piece, not per carat."),
    ("Spinel", "စပိုင်နယ်", "Spinel", "Red, pink, blue, purple", "8",
     "MgAl2O4", "Myanmar (Mogok), Tanzania, Vietnam, Sri Lanka",
     200, 5000,
     "Long mistaken for ruby (the 'Black Prince's Ruby' is a spinel). Bright "
     "red and pink Mogok spinels are highly prized and never heat-treated."),
    ("Peridot", "ပယ်ရီဒေါ့", "Olivine", "Yellowish green", "6.5 - 7",
     "(Mg,Fe)2SiO4", "Myanmar (Mogok), Pakistan, USA (Arizona)",
     50, 600,
     "One of the few gems that comes in only one colour. Large clean Burmese "
     "peridots are very sought after."),
    ("Amethyst", "ကျောက်ခရမ်း", "Quartz", "Purple", "7",
     "SiO2 (Fe)", "Brazil, Uruguay, Zambia",
     5, 100,
     "The purple variety of quartz. Affordable and widely available; deep "
     "'Siberian' purple with red flashes is the best colour."),
    ("Aquamarine", "အကွာမရင်း", "Beryl", "Light to medium blue", "7.5 - 8",
     "Be3Al2Si6O18 (Fe)", "Brazil, Madagascar, Nigeria, Pakistan",
     50, 1000,
     "The blue variety of beryl, sister of emerald. Usually very clean, "
     "and the deeper the blue the higher the price."),
]


def get_db():
    """FastAPI dependency: one connection per request, closed afterwards."""
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    try:
        yield conn
    finally:
        conn.close()


def ensure_database():
    """Create the target database if it does not exist yet.

    On a host such as Render the database already exists (and creating one is not
    allowed), so first just try to connect to it.
    """
    try:
        psycopg.connect(DATABASE_URL).close()
        return
    except psycopg.OperationalError as e:
        if "does not exist" not in str(e):
            raise
    dbname = conninfo_to_dict(DATABASE_URL).get("dbname", "gems_paradise")
    admin_url = make_conninfo(DATABASE_URL, dbname="postgres")
    with psycopg.connect(admin_url, autocommit=True) as conn:
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (dbname,)
        ).fetchone()
        if not exists:
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))


def init_db():
    """Create tables and seed gem data (safe to run many times)."""
    ensure_database()
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id            SERIAL PRIMARY KEY,
                username      VARCHAR(80) UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )""")
        # Columns added later: safe on an existing table.
        conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS email VARCHAR(254)")
        conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS phone VARCHAR(20)")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS users_phone_key ON users (phone)")
        # One account per email (case-insensitive). Skipped with a warning if old
        # data already has the same email twice.
        try:
            with conn.transaction():
                conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS users_email_key "
                             "ON users (lower(email))")
        except psycopg.errors.UniqueViolation:
            print("WARNING: some accounts share an email; users_email_key not created.")
        # One row per "forgot password" code. Only a hash of the code is stored.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS password_resets (
                id         SERIAL PRIMARY KEY,
                user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                code_hash  TEXT NOT NULL,
                expires_at TIMESTAMPTZ NOT NULL,
                attempts   INTEGER NOT NULL DEFAULT 0,
                used       BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )""")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS gems (
                id            SERIAL PRIMARY KEY,
                name          VARCHAR(80) UNIQUE NOT NULL,
                myanmar_name  VARCHAR(80),
                family        VARCHAR(80),
                color         TEXT,
                hardness      VARCHAR(20),
                formula       TEXT,
                origins       TEXT,
                price_min     INTEGER,
                price_max     INTEGER,
                description   TEXT
            )""")
        with conn.cursor() as cur:
            cur.executemany(
                """INSERT INTO gems (name, myanmar_name, family, color, hardness,
                       formula, origins, price_min, price_max, description)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                   ON CONFLICT (name) DO NOTHING""",
                GEMS,
            )
