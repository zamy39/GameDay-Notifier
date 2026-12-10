# Game Day & Motorsport Notifier 🏒🏎️

Desktop notification apps that alert you on computer startup if your selected team or racing series has an event today, and again 10 minutes before the game or session starts. Both local event times and Finnish times (`Europe/Helsinki`) are included.

I kept forgetting about upcoming sports and motorsport events while busy on my computer, so I built these tools to notify me automatically.

## Included Apps
* **Game Day Notifier (`Game_Notifier.py`):** Designed for team sports (e.g. NHL, PWHL, Liiga). Supports multiple `.ics` calendars simultaneously.
* **Motorsport Notifier (`Motorsports/Motorsport_notifier.py`):** Designed for motorsport series (e.g. F1, WRC, MotoGP, WEC). Supports worldwide track timezones, event end times (`DTEND`), and an option to skip practice sessions.

---

## How to use
1. **Download the app** for Windows (`.exe`) or Linux from the [Releases](../../releases) page (or run the Python scripts directly after installing dependencies: `pip install -r requirements.txt`).
   * *(Linux users: Remember to make the downloaded file executable via file properties or `chmod +x`.)*
2. Open the program, add a title (team or series name), and click **+ Add .ics file(s)...** to select one or more iCalendar files (`.ics`).
3. *(Optional)* Check **"Start automatically when computer boots up"** (and for motorsports, choose whether to skip practice sessions) and click **Save**.

---

## Suomeksi

Työpöytäsovellukset, jotka muistuttavat tietokoneen käynnistyksessä, jos valitulla joukkueella tai autourheilusarjalla on tapahtuma kyseisenä päivänä, ja ilmoittavat uudelleen 10 minuuttia ennen ottelun tai session alkua. Mukana sekä paikallinen että Suomen aika. Unohdin toistuvasti tapahtumia tietokoneella ollessani, joten tein ohjelmat muistuttamaan niistä automaattisesti.

### Mukana olevat ohjelmat
* **Game Day Notifier (`Game_Notifier.py`):** Joukkuelajeille (esim. NHL, PWHL, Liiga). Tukee usean `.ics`-kalenterin seuraamista samanaikaisesti.
* **Motorsport Notifier (`Motorsports/Motorsport_notifier.py`):** Autourheilulle (esim. F1, WRC, MotoGP, WEC). Tukee maailmanlaajuisia aikavyöhykkeitä, kisan lopetusaikoja (`DTEND`) sekä harjoitusten suodatusta.

### Kuinka käyttää
1. **Lataa valmis ohjelma** Windowsille (`.exe`) tai Linuxille [Releases](../../releases)-sivulta (tai aja Python-skriptit asennettuasi kirjastot: `pip install -r requirements.txt`).
   * *(Linux-käyttäjät: Muista antaa ladatulle tiedostolle suoritusoikeus tiedoston ominaisuuksista tai komennolla `chmod +x`.)*
2. Avaa ohjelma, lisää otsikko (joukkueen tai sarjan nimi) ja valitse yksi tai useampi iCalendar-tiedosto (`.ics`) painamalla **+ Add .ics file(s)...**.
3. *(Valinnainen)* Valitse **"Start automatically when computer boots up"** (sekä autourheilussa halutessasi harjoitusten ohitus) ja paina **Save**.
