# Indoor Comfort Classifier from Room Conditions

A no-sensor working prototype using:
- Java + JDBC + SQLite: manual room-reading entry
- Python + Streamlit + Pandas + Plotly: analysis and live dashboard
- One shared SQLite database: `data/comfort.db`

## Important data note
This prototype does not measure the room by itself. Enter readings from a room thermometer/hygrometer or another trustworthy source. CO2 and AQI can be manually entered only when you have readings from a suitable monitor. The **Generate demo data** button creates clearly labelled simulated records for testing; do not present those as measured data. Outdoor weather data is not a substitute for indoor measurements.

## Requirements
- JDK 17 or later
- Maven
- Python 3.10 or later
- VS Code (Java Extension Pack and Python extension recommended)

## 1. Open the project
Extract the ZIP and open the `indoor_comfort_classifier` folder in VS Code.

## 2. Start the Python dashboard
Open VS Code Terminal in the project root:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Windows CMD:
```bat
.venv\Scripts\activate.bat
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install packages and launch:
```bash
pip install -r python/requirements.txt
python -m streamlit run python/dashboard.py
```

The browser opens the dashboard at `http://localhost:8501`.

## 3. Add readings from the dashboard
Use **Add a room reading** in the sidebar. Enter:
- Temperature in °C
- Relative humidity in %
- CO2 in ppm
- AQI (US AQI scale)
- Source: `MANUAL` if taken from a real instrument, or `SIMULATED` for test values

Click **Save reading**. The dashboard refreshes and the new record appears in the table and charts.

For a quick test, click **Generate demo data**. Those rows are marked `SIMULATED`.

## 4. Add readings using Java + JDBC
The Java console program writes to the exact same `data/comfort.db` database.

From the project root, run:
```bash
cd java
mvn -q compile exec:java
```

Follow the prompts. Enter `MANUAL` only when you have actual readings; use `SIMULATED` for practice data. Go back to the project root before starting Streamlit if needed.

## 5. Classification rules
The app uses simple, transparent prototype thresholds (not a medical or regulatory certification):

**Comfortable**
- Temperature: 20–26 °C
- Humidity: 30–60%
- CO2: at most 1000 ppm
- AQI: at most 50

**Slightly Uncomfortable**
- All values remain within the wider limits: temperature 18–29 °C, humidity 25–70%, CO2 at most 1500 ppm, AQI at most 100
- But at least one value is outside the comfortable band

**Uncomfortable**
- Any value is outside those wider limits.

These are simplified project rules. Real comfort depends on air speed, clothing, activity, radiant temperature, building conditions, and individual preference. AQI is an outdoor-oriented index and is only a rough indicator if used indoors.

## 6. Database
SQLite file: `data/comfort.db`. It is created automatically on first run. Both Java and Python use the same table.

## Troubleshooting
- `python is not recognized`: install Python and enable “Add Python to PATH”, then reopen VS Code.
- `mvn is not recognized`: install Maven and add it to PATH, or open the Java folder in VS Code and use the Maven extension.
- Java DB appears separate: run Java from the project root using `cd java`; the code resolves `../data/comfort.db` from the Java project folder.
- Port already in use: run `python -m streamlit run python/dashboard.py --server.port 8502`.
