---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Käynnistä sovellus komennolla uv run python src/web_app.py.
2. Testaus tehdään selaimella Playwright MCP:n avulla.
3. Testauksessa testataan kaikki 3 pelimoodit. Tilanteet myös testataan esim. kun virhellinen syöte tai peli loppuu kun johto on vähintään 2. 
4. Raportoi lopputulokset listana estatuista tilanteista ja niiden lopputuloksista.