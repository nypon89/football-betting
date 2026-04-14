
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
