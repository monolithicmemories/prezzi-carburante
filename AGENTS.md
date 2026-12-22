# Carburante — prezzi di gasolio e benzina vicino a un luogo

Creato il 2026-12-22. Rispondere in italiano semplice, un passo alla volta.

## Obiettivo
Pagina web per iPhone: scelgo carburante (gasolio per il camper, benzina per la Kuga), il luogo e il raggio, e vedo i distributori dal più economico.

## Dati
- Fonte: Open Data MIMIT (Osservaprezzi carburanti): `anagrafica_impianti_attivi.csv` e `prezzo_alle_8.csv`, aggiornati ogni giorno.
- `scripts/aggiorna.py` li scarica e scrive `docs/dati.json` (solo Gasolio e Benzina; le varianti premium sono escluse).
- Pubblicazione: GitHub Pages dalla cartella `docs/` del ramo main; `.github/workflows/aggiorna.yml` aggiorna i dati ogni mattina.

## Regole
- Il repo è **pubblico**: dentro solo dati pubblici del Ministero e codice. Mai dati personali, posizioni, password, token.
- Nessuna posizione dell'utente viene salvata o inviata: il calcolo si fa sul telefono.
- Discutere prima, nessun invio o commit senza richiesta. I commit usano l'indirizzo email noreply di GitHub.
