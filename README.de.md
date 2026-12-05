# persona-biz

[日本語](README.md) · [English](README.en.md) · **Deutsch**

Prüft einen Business Case mit den Personas, die entscheiden, kaufen, prüfen, sich widersetzen oder ihn missbrauchen: ein neues Geschäft im Unternehmen, eine Startup-Idee, eine Übernahme (M&A) oder ein Angebot eines OEM-Zulieferers von der Anfrage (RFQ) bis zur Vergabe und zum Serienanlauf. Die Fakten des Falls werden gegen 24 Prüfregeln (B1–B24) aus der Innovations-, Kosten-, Produktions-, Marketing- und Sozialdilemma-Forschung geprüft und nach Persona-Gewicht gereiht. Für OEM-Angebote berechnet der Skill Spezifikationsreserve, Prozessfähigkeit und die Kosten, die Lücke zu schließen, und findet den Sweet Spot zwischen einer roten Flagge des Einkaufs und einer Vergabe ohne technische Absicherung.

## Aufgabenteilung der vier Skills

| Skill | Prüft | Mit |
|---|---|---|
| persona-builder | für wen das Produkt ist | Design-Personas aus Forschung |
| persona-validation | Endkundenprodukte | erzeugte Nutzerpopulationen |
| persona-tech | technische Werkzeuge | Aufgaben-Personas für Ingenieure |
| **persona-biz** (dieser) | Business Cases | 46 Geschäfts-Archetypen in neun Gruppen |

## Funktionen

| Schritt | Inhalt |
|---|---|
| Szene | neues Geschäft, Startup, M&A, OEM (RFQ → Angebot → Vergabe → Entwicklung → PPAP/PPF → SOP) |
| Fall als Fakten | Quellen mit Art und n, Kundenbelege, Preisbildung, Stückwirtschaftlichkeit, Kostenverrechnung, Gate-Hausaufgaben, Wertabschöpfung, Versorgung und Anlauf, Einzelquellen, Spezifikationsentscheidungen, protokollierter Widerspruch |
| OEM-Reserve | je Anforderung: Abstand des Mittelwerts zur Grenze, $C_{pk}$, Anteil außerhalb, Kosten bis zur geforderten Fähigkeit, im Zielpreis erreichbare Fähigkeit (Sweet Spot) |
| Bewertung | B1–B24; fehlende Information zählt als Treffer; Nutzen und Risiko getrennt gewichtet |
| Review-Sitzung | jede Persona schreibt zuerst allein, dann führt die Gruppe zusammen, dann stimmt jede allein ab; Widerspruch wird protokolliert |

## Was bei OEM-Angeboten passiert (Beispiel)

Wird die Stückliste aus Kostengründen gekürzt, kann der Mittelwert die Anforderung noch erfüllen, während die Streuung einen Teil der Serie hinausschiebt. Im fiktiven Beispiel (`examples/case.oem_rfq.example.json`) ergibt ein Luftstrom-Mittelwert von 45,6 m³/h bei einer Untergrenze von 45,0 und σ = 0,6 ein $C_{pk}=0{,}33$: etwa 16 % der Teile liegen unter der Grenze. Das geforderte $C_{pk}\ge1{,}67$ kostet 0,04 EUR über dem Zielpreis; innerhalb des Zielpreises ist $C_{pk}\approx1{,}58$ erreichbar. Diese Lücke ist zu verhandeln. Siehe `references/oem.md`.

## Verwendung

Den Ordner als Claude-Skill hinzufügen (`SKILL.md` ist der Einstieg) oder die Skripte nutzen (nur Standardbibliothek):

```bash
python3 scripts/margin.py examples/case.oem_rfq.example.json -o MARGIN.md
python3 scripts/score_case.py examples/case.oem_rfq.example.json -o REVIEW.md --lang de
cd examples && ./selftest.sh
```

## Aufbau

| Pfad | Inhalt |
|---|---|
| `SKILL.md` | Vorgehen und Regeln |
| `references/scenes.md` | Szenen, Phasen, Quellen je Szene |
| `references/case_schema.md` | Felder der Falldatei |
| `references/issues.md` | Prüfregeln B1–B24 mit Quellen und zuständigen Personas |
| `references/oem.md` | Zielkonflikt Kosten–Spezifikation, $C_{pk}$ und Sweet Spot, Hebel außer der Verschiebung des Mittelwerts |
| `references/review.md` | Review-Sitzung (einzeln → Gruppe → einzeln) |
| `references/roster.md` | 46 Archetypen (ja / en / de) |
| `references/bibliography.md` | Literatur (PDFs nicht enthalten; † außerhalb der Leseliste) |
| `scripts/` | Bewertung und Reserveberechnung |
| `examples/` | Archetypen, drei fiktive Fälle (OEM-Angebot, Startup, Übernahme), Selbsttest |

## Grenzen

- Personas ersetzen nicht die echten Prüfer.
- Fähigkeitsziele, Schwellen und die Kosten einer Mittelwertverschiebung sind Annahmen, sofern Kunde oder eigene Daten sie nicht liefern.
- „Die Konstruktion bestimmt 70–80 % der Kosten“ hat eine umstrittene Herkunft; argumentieren Sie mit den Zahlen des Falls.
- Team- und Organisations-Personas (Gruppe H) beschreiben Situationen; nie auf reale Personen abbilden.

## Lizenz

MIT (siehe `LICENSE`). Die Werke in `references/bibliography.md` sind nicht enthalten.
