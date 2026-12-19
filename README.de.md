# persona-biz

[日本語](README.md) · [English](README.en.md) · **Deutsch**

Prüft einen Business Case mit den Personas, die entscheiden, kaufen, prüfen, sich widersetzen oder ihn missbrauchen: ein neues Geschäft im Unternehmen (mit Passung und Beschaffung fehlender Fähigkeiten), eine Marketingabteilung mit sinkendem Absatz des eigenen Produkts, eine Startup-Idee, eine Übernahme (M&A) ein Angebot eines OEM-Zulieferers von der Anfrage (RFQ) bis zur Vergabe und zum Serienanlauf die Einführung eines neuen Systems oder KI-Werkzeugs (selbst bauen, zukaufen, selbst betreiben) der Sanierungsplan eines großen Unternehmens (Turnaround), ein kleines Unternehmen bzw. Einzelunternehmer (Small Business), eine Standortzusammenlegung oder Verlagerung, ein Programm, das laufend neue Geschäfte hervorbringen soll (Ideenwettbewerb, Accelerator, Stage-Gate), ein IT-Plan mit Investitionsportfolio, ein lokaler oder öffentlich finanzierter Betrieb (Wohlfahrt, Tempel) oder die Urproduktion. Investoren können ihn nutzen, ebenso Inhaber und Beschäftigte, die ihr eigenes Unternehmen prüfen. Die Fakten des Falls werden gegen 109 Prüfregeln (B1–B109) aus der Innovations-, Kosten-, Produktions-, Marketing-, Geschäftsmodell-, Branchen- und Sozialdilemma-Forschung geprüft und nach Persona-Gewicht gereiht. Für OEM-Angebote berechnet der Skill Spezifikationsreserve, Prozessfähigkeit und die Kosten, die Lücke zu schließen, und findet den Sweet Spot zwischen einer roten Flagge des Einkaufs und einer Vergabe ohne technische Absicherung.

## Aufgabenteilung der vier Skills

| Skill | Prüft | Mit |
|---|---|---|
| persona-builder | für wen das Produkt ist | Design-Personas aus Forschung |
| persona-validation | Endkundenprodukte | erzeugte Nutzerpopulationen |
| persona-tech | technische Werkzeuge | Aufgaben-Personas für Ingenieure |
| **persona-biz** (dieser) | Business Cases | 164 Geschäfts-Archetypen in 25 Gruppen |

## Funktionen

| Schritt | Inhalt |
|---|---|
| Szene | neues Geschäft, Marketing, Startup, M&A, OEM (RFQ → Angebot → Vergabe → Entwicklung → PPAP/PPF → SOP) |
| Fall als Fakten | Quellen mit Art und n, Kundenbelege, Preisbildung, Stückwirtschaftlichkeit, Kostenverrechnung, Gate-Hausaufgaben, Wertabschöpfung, Versorgung und Anlauf, Einzelquellen, Spezifikationsentscheidungen, protokollierter Widerspruch |
| OEM-Reserve | je Anforderung: Abstand des Mittelwerts zur Grenze, $C_{pk}$, Anteil außerhalb, Kosten bis zur geforderten Fähigkeit, im Zielpreis erreichbare Fähigkeit (Sweet Spot) |
| KI-Gesamtkosten | selbst bauen, zukaufen, selbst betreiben; aufgeteilt in Modellgebühren, Server, Wartungspersonal, Dienstleistergebühren und Ausstieg; Szenarien für Nutzung und Wartungsstunden, Modellpreisänderungen; Preise mit Quelle und Datum |
| Indirekte Signale | Stellenanzeigen, Art der Patentanmeldungen (Familien, PCT, vorzeitige Offenlegung, Lizenzen), Finanzierung (Runden, Fördermittel, Kapital, Kredite), Anlagen, Kunden; als datierte Schlüsse erfasst, die Fragen schärfen, nie beantworten |
| Bewertung | B1–B109; fehlende Information zählt als Treffer; Nutzen und Risiko getrennt gewichtet |
| Review-Sitzung | jede Persona schreibt zuerst allein, dann führt die Gruppe zusammen, dann stimmt jede allein ab; Widerspruch wird protokolliert |
| Prüfer wählen | Personas nach dem Profil des Geschäfts; unpassende Prüfungen entfallen; der Bericht beginnt mit Urteil und Kurzfassung (drei entscheidende Punkte, drei erste Fragen) |
| Von außen prüfen | nur öffentliche Informationen (outside_in); nicht öffentliche Fakten werden Fragen, keine Mängel; zuerst prüfen, ob das Unternehmen noch besteht |
| Geschäftsmodell und Verlauf | schließt die Gewinnformel, Voraussetzung des Musters (Abo, Marktplatz, lange Mietverträge, Bank), schleichender Niedergang aus drei oder mehr Jahren (B74–B76) |
| Branchenkennzahlen | Kennzahlen aus 25 Branchen gegen ihren üblichen Bereich; ein unterschrittenes regulatorisches Minimum ist ein K.-o. (B77) |
| Lokal, öffentlich, familiengeführt, Urproduktion | Nachfrage aus Statistiken, Einzugsgebiet, öffentliche Preise, Governance, Familiengehälter, Margen in der Wohlfahrt; Ertrag, Preis, Seuchen, Land, Nachfolge (B61–B73) |
| Das eigene Unternehmen prüfen | Inhaber und Beschäftigte (self); bei schlechtem Ergebnis werden Verkleinern, Verkaufen, Fusion und geordnete Schließung nach Lage gereiht, nicht nach Wunsch; auch Optionen für Beschäftigte |

## Was bei OEM-Angeboten passiert (Beispiel)

Wird die Stückliste aus Kostengründen gekürzt, kann der Mittelwert die Anforderung noch erfüllen, während die Streuung einen Teil der Serie hinausschiebt. Im fiktiven Beispiel (`examples/case.oem_rfq.example.json`) ergibt ein Luftstrom-Mittelwert von 45,6 m³/h bei einer Untergrenze von 45,0 und σ = 0,6 ein $C_{pk}=0{,}33$: etwa 16 % der Teile liegen unter der Grenze. Das geforderte $C_{pk}\ge1{,}67$ kostet 0,04 EUR über dem Zielpreis; innerhalb des Zielpreises ist $C_{pk}\approx1{,}58$ erreichbar. Diese Lücke ist zu verhandeln. Siehe `references/oem.md`.

## Was eine KI-Einführung zeigt (Beispiel)

Die meisten Dienstleister kombinieren öffentliche Modell-APIs. Im fiktiven Beispiel (`examples/case.system.example.json`) machen Modellgebühren bei jeder Option etwa ein Zehntel der Monatskosten aus; der Rest ist Wartungspersonal oder Lizenz und Wartungsvertrag des Dienstleisters. Bei den angenommenen Wartungsstunden ist Eigenbau günstiger, bei doppelten Stunden der Zukauf. Neben den Kosten bewertet der Review Datenabfluss, Reichweite der KI (Prompt-Injection), Governance, Ausstieg und gehaltenes Know-how (B25–B33). Siehe `references/ai.md`.

## Verwendung

Den Ordner als Claude-Skill hinzufügen (`SKILL.md` ist der Einstieg) oder die Skripte nutzen (nur Standardbibliothek):

```bash
python3 scripts/margin.py examples/case.oem_rfq.example.json -o MARGIN.md --lang en
python3 scripts/ai_tco.py examples/case.system.example.json -o TCO.md --lang en
python3 scripts/score_case.py examples/case.oem_rfq.example.json -o REVIEW.md --lang de
cd examples && ./selftest.sh
```

## Aufbau

| Pfad | Inhalt |
|---|---|
| `SKILL.md` | Vorgehen und Regeln |
| `references/scenes.md` | Szenen, Phasen, Quellen je Szene |
| `references/case_schema.md` | Felder der Falldatei |
| `references/issues.md` | Prüfregeln B1–B109 mit Quellen und zuständigen Personas |
| `references/ai.md` | KI selbst bauen, zukaufen, selbst betreiben: Kostenformel, Belege, Risiken, Fragen an Dienstleister |
| `references/evaluation.md` | Von Fragen zur Bewertung (Dimensionen, Konfidenz, indirekte vs. direkte Belege) |
| `references/technology.md` | Technologiebewertung: Alternativen inkl. China, tatsächlicher Bedarf der Anwendung, unabhängige Vergleiche, Beweislast |
| `references/reliability.md` | Zuverlässigkeit über die Lebensdauer: galvanische Korrosion, Migration, thermische Ermüdung, Verstopfung; je feiner, desto weniger Reserve |
| `references/alternatives.md` | Alternativen bei schwachem Zielmarkt: wo der Schlüsselparameter gebraucht wird, andere Wege |
| `references/tech_panel.md` | Technik-Panel (Katalog in `examples/tech_concerns/`; Chemikalienrecht JP, US, EU, CN, KR sowie IMDS/JAPIA; Warnung bei fehlenden Tags): Bedenken jeder Disziplin aus Werkstoffen, Verfahren und Domänen (Kupfer, Sintern, Flüssigkühlung, SaaS), zugeordnet zu persona-tech-Archetypen |
| `references/corporate_unit.md` | Neues Geschäft im Unternehmen (Einheit, Sparte, Joint Venture): Abbruchkriterien und Finanzierungshorizont, Sponsor-Abhängigkeit, Kannibalisierung, wie das Kerngeschäft geführt (B78–B80); Ausstiege: am Gate stoppen, ausgliedern oder verkaufen, eingliedern, fortführen |
| `references/public_backing.md` | Ein Verlustgeschäft, das öffentliches Geld am Leben hält (Staatsfonds, Förderbank, Bürgschaften): kein datierter Ausstieg, langsame Entscheidungen, Sunk-Cost- oder Politik-Begründungen (B86; weiche Budgetrestriktion, Eskalation); Optionen: Ausstieg mit dem öffentlichen Eigentümer vereinbaren, politisches Ziel vom Unternehmen trennen, Technologie verkaufen oder lizenzieren |
| `references/product_strategy.md` | Passung eines neuen Geschäfts zum Unternehmen (Vertriebsweg, Kundenüberschneidung, Marke, Entscheider, fehlende Fähigkeiten), Beschaffung (selbst bauen, kaufen, Partner, einlizenzieren), Eintagsfliegen (B81–B83); Marketing: neue und junge Käufer oder alternde Stammkundschaft, Rückstand gegenüber Wettbewerbern bei Spezifikation, Preis und Modellzyklus (B84, B85); Optionen: Produktlücke schließen, Marke oder Patente lizenzieren, Wettbewerber beliefern, Service für den Bestand, ehrlich abschöpfen und aussteigen |
| `references/industry.md` | Die wenigen Kennzahlen, von denen jede Branche lebt (25 Branchen); ein unterschrittenes regulatorisches Minimum ist ein K.-o. (B77) |
| `references/business_model.md` | Aufbau eines Geschäftsmodells (Nutzenversprechen, Gewinnformel, Ressourcen, Prozesse; Voraussetzungen je Muster) und Verlauf (schleichender Niedergang) (B74–B76) |
| `references/remedies.md` | Optionen bei schlechtem Ergebnis: sanieren, verkleinern, verkaufen, fusionieren, Modell ändern, Zeit kaufen, geordnet schließen; und für Beschäftigte. Nach Lage gereiht, nicht nach Wunsch |
| `references/primary.md` | Urproduktion (Landwirtschaft, Tierhaltung, Indoor-Farming, Fischerei, Aquakultur, Forst): Ertrag eines guten Jahres und Preis eines Spitzenjahres, Weitergabe der Betriebsmittelkosten, Seuchen, Land, Wasser und Quoten, wer die Arbeit macht (B68–B73) |
| `references/cast.md` | Zuerst die Personas für den Fall wählen (passende Gruppen, jede anwendbare Prüfung abgedeckt); der Bericht beginnt mit einer Zusammenfassung |
| `references/local_business.md` | Lokale, öffentlich finanzierte und Familienbetriebe: amtliche Preise und Revisionen, Governance und Ruf, Inhaber- und Familienvergütung, Einzugsgebiet (Huff) und Zugang |
| `references/demand.md` | Nachfrage aus den treibenden Statistiken (Geburten, Haushalte, Sterbefälle, Umbettungen), Planabweichung, wie viele lokale Anbieter überleben (`scripts/demand_model.py`) |
| `references/small_business.md` | KMU und Einzelunternehmer: Schlüsselperson, Kundenkonzentration, Nachfolge und Bürgschaften, Preisweitergabe, Qualifikation, Plattformabhängigkeit, Inhaberlohn, Working Capital |
| `references/relocation.md` | Prüfung einer Standortzusammenlegung oder Verlagerung: wer umzieht, Zeit zur Entscheidung, schriftliche Beschäftigungszusagen, Einsparungen aus Abgängen (ein Personalabbau unter anderem Namen), Neufreigabe durch Kunden und Sicherheitsbestand, Know-how, rechtliches Verfahren und Kommune (B87–B93); auch für Beschäftigte, die den Plan ihres Arbeitgebers prüfen |
| `references/program.md` | Prüfung eines Programms, das laufend neue Geschäfte hervorbringen soll (Ideenwettbewerb, Accelerator, Stage-Gate): Abhängigkeit von einer Person, begründete Abbrüche, Ergebnisse statt Aktivität, ein Zuhause für die Gewinner, Kosten für Teilnehmende, einheitliche Bewertung, Finanzierungsdauer, Rechte an Ideen, Erneuerung der Einreichungen, Übergabe vom externen Partner (B94–B103, `scripts/program.py`) |
| `references/it_strategy.md` | Prüfung des IT-Plans und Investitionsportfolios eines Unternehmens: Rangfolge nach Geschäftsbedarf, Regeln für schnelle und langsame Bereiche, gemessener Nutzen, Betriebsplan beim Insourcing, Kundenbedingungen in Lieferantenverträgen, selbstgebaute Werkzeuge, IT-Trennung beim Verkauf eines Bereichs (B104–B109, `scripts/it_portfolio.py`) |
| `references/language.md` | Sprache des Berichts: Japanisch als Voreinstellung, Englisch mit `--lang en`, `--lang de` nur für die Titel der Personas; der Text des Falls bleibt, wie er geschrieben wurde |
| `references/turnaround.md` | Prüfung eines Sanierungsplans: Einmaleffekte, Kostentempo und Aufschub, Liquidität, Umsatzmotor, künftige Entwicklungsfähigkeit |
| `references/signals.md` | Katalog indirekter Signale mit anderen Erklärungen |
| `references/oem.md` | Zielkonflikt Kosten–Spezifikation, $C_{pk}$ und Sweet Spot, Hebel außer der Verschiebung des Mittelwerts |
| `references/review.md` | Review-Sitzung (einzeln → Gruppe → einzeln) |
| `references/roster.md` | 164 Archetypen (ja / en / de) |
| `references/bibliography.md` | Literatur (PDFs nicht enthalten; † außerhalb der Leseliste) |
| `scripts/` | Bewertung und Reserveberechnung |
| `examples/` | Archetypen, Branchen- und Nachfragekataloge, 18 fiktive Fälle (IT-Investitionsplan, interner Ideenwettbewerb, Standortzusammenlegung, OEM-Angebot, Startup, Übernahme, KI-Einführung, Sanierung, Kleinunternehmen, Kita, Tempel, Tagespflege, Reisbetrieb, zwei Selbstprüfungen, eine Einheit im Unternehmen, ein neues Geschäft ohne Passung, eine Marketing-Wiederbelebung), Selbsttest |

## Als Claude-Skill installieren

```bash
python3 scripts/build_skill.py          # prüft SKILL.md und schreibt dist/persona-biz.skill
python3 scripts/build_skill.py --check  # nur prüfen
```

- **Claude (App)**: `dist/persona-biz.skill` als Skill hinzufügen, sofern Ihre Organisation Uploads erlaubt. Ein Skill gleichen Namens wird vollständig ersetzt.
- **Claude Code**: entpacken und den Ordner `persona-biz/` nach `~/.claude/skills/` (persönlich) oder in `.claude/skills/` eines Projekts legen.
- Geprüft wird: `name` aus Kleinbuchstaben, Ziffern und Bindestrichen, höchstens 64 Zeichen; `description` höchstens 1.024 Zeichen, ohne spitze Klammern. `.git`, `dist` und Caches werden nicht gepackt.

## Grenzen

- Personas ersetzen nicht die echten Prüfer.
- Fähigkeitsziele, Schwellen und die Kosten einer Mittelwertverschiebung sind Annahmen, sofern Kunde oder eigene Daten sie nicht liefern.
- „Die Konstruktion bestimmt 70–80 % der Kosten“ hat eine umstrittene Herkunft; argumentieren Sie mit den Zahlen des Falls.
- Team- und Organisations-Personas (Gruppe H) beschreiben Situationen; nie auf reale Personen abbilden.
- Branchenbereiche und Mustergrenzen (Kündigungsrate 3 % usw.) sind meist Faustregeln; mit Statistiken von Branche, Land und Größenklasse prüfen.
- Die meisten Tests an realen Unternehmen sind im Nachhinein gelaufen; ob die Prüfung ein Scheitern vorher erkannt hätte, ist gesondert zu prüfen.
- Die Optionen (verkleinern, verkaufen, schließen) zeigen, was die Zahlen stützen; sie sind keine Beratung.
- KI-Kostenvergleiche hängen stark von Preisen und Wartungsstunden ab; Preise jedes Mal mit Quelle und Datum prüfen.

## Lizenz

MIT (siehe `LICENSE`). Die Werke in `references/bibliography.md` sind nicht enthalten.
