
# Football Betting Analytics

Detta projekt hämtar fotbollsdata via API-Football, lagrar historik i SQLite
och genererar dagliga analyser för betting (hörnor, kort, tempo m.m.).

## 🔄 Daglig uppdatering (one-click)

För att uppdatera all data och generera dagens bästa bet, kör följande
kommandon i projektets rotmapp:

```bash
python src/fetch_leagues.py
python src/fetch_matches.py
python src/fetch_statistics.py
python src/todays_bet.py
``



## 🎯 Stryktips-modul

Projektet innehåller en komplett Stryktips-motor som:

- analyserar matcher baserat på statistik (hörnor, tempo, kort, hemma/borta)
- kombinerar detta med streckprocent
- upptäcker över- och understreckade tecken
- genererar ett reducerat system med exakt valt antal rader (t.ex. 864)

### 📊 Streckdata

Streckprocent anges manuellt i en CSV-fil: 
data/streckprocent.csv

Efter att statistik och streck är uppdaterade, kör: 
python src/stryktips.py

Antal rader styrs i stryktips.py: