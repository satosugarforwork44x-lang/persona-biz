# Report language

`--lang ja` (default) writes the whole report in Japanese, `--lang en` in English. `--lang de` gives German persona titles; the rest stays English. The case's own text (names, quotes, sources, signals) is printed as it was written: write the case in Japanese to get a report without any English.

| What | Where it is translated | Why there |
|---|---|---|
| Sentences built from the case's numbers (the evidence behind each judgement, headings, notes) | side by side in the code: `L("English", "日本語")` | both versions use the same values and are edited together |
| Fixed texts (issue titles, dimensions, options, fixes, what each persona checks, technical concerns, industry indicators, business types) | `examples/ja.json`, looked up by the English text: `T(text)` | the English stays the only key; nothing is stored twice |
| Values inside a sentence (yes/no, missing, lists, known words) | `V(value)`, words in `examples/ja.json` | the case's own words pass through unchanged |

Rules:

- The rules compute in English, and `--json` is always English: option names, verdicts and ratings are compared as English text, so never compare or store a translated one.
- A text without a translation is printed in English, not dropped. `examples/selftest.sh` fails when a fixed text has no Japanese or when a fixed English text is left in a Japanese report.
- A changed English text needs its key changed in `examples/ja.json`.
- From Python, put both steps in one block: `with i18n.using("ja"): res = score(case, roster)`, then `to_md(res, case, "ja")`. Scoring outside the block gives Japanese headings over English evidence.
- Japanese wording: plain words for readers outside the field, conclusion first. Standard names (Cpk, REACH, EBITDA, KPI) stay.
