# Roster: 46 business archetypes

Starting point, not an answer: replace criteria and weights with your own sources. Weight: 3 decides or is the main user, 2 checks or influences, 1 peripheral. Stance: `decider`, `target` (the case is for them), `reviewer`, `persuade` (resists or criticises and must be answered), `guard` (misuses the process; counts as risk). Group H comes from social-dilemma research: never map it to real people. Machine-readable: `examples/roster.json`.

## A Approvers and investors

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R001 | ベンチャー投資家 | Venture capital partner | Risikokapitalgeber | 3 | startup | decider | Team track record, market familiarity, six risk types | B6, B3, B23, B7 |
| R002 | エンジェル投資家 | Angel investor | Business Angel | 2 | startup | decider | Founder fit, first customers, how far the money goes | B1, B6, B3, B7 |
| R003 | 事業部長（新規事業の承認者） | Business unit head approving a venture | Bereichsleiter, der ein neues Geschäft freigibt | 3 | new_business, ma | decider | Strategic fit, portfolio load, payback | B21, B3, B8, B6 |
| R004 | ゲート審査員 | Gatekeeper at a stage gate | Gate-Keeper im Stage-Gate | 3 | new_business, oem | decider | Front-end homework done, go/kill criteria met | B7, B1, B5 |
| R005 | 財務責任者（CFO） | Chief financial officer | Finanzvorstand | 3 | new_business, startup, ma, oem | decider | Unit economics, cash, sensitivity, cost allocation | B3, B4, B5 |
| R006 | 懐疑的な取締役 | Sceptical board member | Skeptisches Vorstandsmitglied | 2 | new_business, ma, startup | persuade | What happens if the main assumption is wrong | B5, B23, B20 |

## B Customers and buyers

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R007 | 機能的製品の買い手（価格と安定供給） | Buyer of a functional product (price, stable supply) | Käufer eines funktionalen Produkts (Preis, Liefersicherheit) | 3 | new_business, startup | target | Low price, reliable delivery, no surprises | B9, B2 |
| R008 | 革新的製品の早期採用者 | Early adopter of an innovative product | Früher Anwender eines innovativen Produkts | 3 | new_business, startup | target | Exceptional utility, novelty, availability at launch | B1, B9 |
| R009 | リードユーザー | Lead user | Lead User | 2 | new_business, startup | reviewer | Solves own problem ahead of the market | B1 |
| R010 | 値引き待ちの乗り換え客 | Switcher who waits for discounts | Wechselkunde, der auf Rabatte wartet | 1 | new_business, startup | target | Price promotions; low loyalty | B16 |
| R011 | 個別仕様を求める客 | Customer who wants a customised version | Kunde, der eine individuelle Ausführung will | 1 | new_business, startup, oem | target | Variant on demand without long wait | B24, B9 |

## C OEM customer side

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R012 | 客先調達（目標価格の番人） | Customer purchasing (guards the target price) | Einkauf des Kunden (wacht über den Zielpreis) | 3 | oem | decider | Quote within target, cost breakdown credible, no surprises after award | B12, B14, B4, B2 |
| R013 | 客先技術（仕様の番人） | Customer engineering (guards the specification) | Entwicklung des Kunden (wacht über die Spezifikation) | 3 | oem | decider | Requirements met with margin, prototype data, change history | B11, B13 |
| R014 | 客先品質（SQE・PPAP） | Customer supplier quality (SQE, PPAP) | Lieferantenqualität des Kunden (SQE, PPAP/PPF) | 3 | oem | decider | Process capability, measurement system, launch readiness | B13, B10 |
| R015 | 客先のプログラム管理 | Customer programme manager | Programmleiter des Kunden | 2 | oem | reviewer | Milestones, change control, SOP date | B14, B10 |

## D Own side in OEM business

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R016 | 営業・キーアカウント | Sales, key account | Vertrieb, Key Account | 3 | oem | decider | Win the award, keep the relationship | B12, B19 |
| R017 | 見積・原価企画（BOM積み上げ） | Cost estimator (BOM build-up) | Kalkulator (Stücklistenkalkulation) | 3 | oem, new_business | target | BOM, allocation, learning curve, contingency | B4, B14, B24 |
| R018 | 設計者（仕様マージン担当） | Design engineer owning the spec margin | Konstrukteur, verantwortlich für die Spezifikationsreserve | 3 | oem | target | Margin to each requirement, robustness, test evidence | B11, B13 |
| R019 | 試験・評価 | Test engineer | Versuchsingenieur | 2 | oem | reviewer | Enough samples to estimate the spread, not only the mean | B13 |
| R020 | 生産技術（立上げ） | Production engineer (ramp-up) | Fertigungsplaner (Anlauf) | 2 | oem, new_business | reviewer | Yield first, then capacity; process window | B10 |
| R021 | 品質保証 | Quality assurance | Qualitätssicherung | 2 | oem | reviewer | Capability index, control plan, field risk | B13 |
| R022 | 自社調達（部品の仕入れ） | Own purchasing (sub-suppliers) | Eigener Einkauf (Unterlieferanten) | 2 | oem, new_business | reviewer | Price of parts, single source, asset-specific tooling | B15, B14 |
| R023 | プロジェクトマネージャ | Project manager | Projektleiter | 2 | oem, new_business | reviewer | Scope, change requests priced, schedule | B14, B21 |
| R024 | 経営（利益率の責任者） | Management responsible for margin | Geschäftsleitung (Marge) | 3 | oem, new_business, ma | decider | Margin over life, reputation with the customer | B12, B13, B3, B2 |

## E Production and supply

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R025 | SCM計画 | Supply chain planner | Supply-Chain-Planer | 2 | oem, new_business, startup | reviewer | Efficient or responsive chain fits the product | B9 |
| R026 | 二次サプライヤー | Sub-supplier | Unterlieferant | 1 | oem | reviewer | Stable forecast, fair share of cost-down | B15 |
| R027 | 物流・荷姿 | Logistics and packaging | Logistik und Verpackung | 1 | oem, new_business, startup | reviewer | Cost per unit shipped, damage | B3 |

## F Market and brand

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R028 | マーケター | Marketer | Marketingverantwortlicher | 2 | new_business, startup | target | Segment, message, channel, diffusion | B2, B16 |
| R029 | ブランド管理 | Brand manager | Markenverantwortlicher | 2 | new_business, startup, ma | reviewer | Price and promotion do not erode the brand | B16 |
| R030 | チャネルの相手（販売店） | Channel partner (retailer) | Vertriebspartner (Händler) | 1 | new_business, startup | reviewer | Margin for the channel, direct sales conflict | B16 |
| R031 | 競合 | Competitor | Wettbewerber | 1 | new_business, startup, ma, oem | persuade | Can it be copied; how will we respond | B8 |

## G M&A

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R032 | 買収側の戦略担当 | Acquirer's strategy lead | Strategieleiter des Käufers | 3 | ma | decider | Added value of the target, complementary assets | B8, B17 |
| R033 | デューデリジェンス担当 | Due diligence analyst | Due-Diligence-Analyst | 3 | ma | reviewer | Every synergy has a source; cost allocation of the target | B17, B4, B5 |
| R034 | 統合担当（PMI） | Post-merger integration lead | Leiter Post-Merger-Integration | 3 | ma | target | Fit of practices, shared identity, keeping key people | B18, B17 |
| R035 | 買収先の創業者 | Founder of the target | Gründer des Zielunternehmens | 2 | ma | persuade | Autonomy, recognition, earn-out fairness | B18 |
| R036 | 買収先の中核技術者（離職リスク） | Key engineer at the target (may leave) | Schlüsselingenieur im Zielunternehmen (Abwanderungsrisiko) | 2 | ma | persuade | Whether their know-how is valued after integration | B18 |
| R037 | 買収先の顧客 | Customer of the target | Kunde des Zielunternehmens | 2 | ma | reviewer | Continuity of service and contacts | B18, B8 |

## H Team and organisation (social dilemmas)

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R038 | ただ乗りする人 | Free rider in the project team | Trittbrettfahrer im Projektteam | 1 | new_business, startup, ma, oem | guard | Contribution invisible; benefits anyway | B20 |
| R039 | お人好し（やめてしまう人） | Sucker who stops contributing | Ausgenutzter, der aufhört beizutragen | 1 | new_business, startup, ma, oem | persuade | Sees others free ride, withdraws effort | B20 |
| R040 | 異論を出す人 | Dissenter | Abweichler mit Einwand | 2 | new_business, startup, ma, oem | persuade | Raises the risk nobody wants to hear | B20, B19 |
| R041 | 内部告発者 | Whistleblower | Hinweisgeber | 1 | new_business, startup, ma, oem | persuade | Reports a known spec or data problem | B19, B20 |
| R042 | 「最適化」と言い換える人 | Person who calls a spec cut an optimisation | Person, die eine Spezifikationskürzung Optimierung nennt | 2 | oem, new_business | guard | Euphemism hides the cost to the customer | B19 |
| R043 | 自部署ひいきの人 | Person who favours their own department | Person, die die eigene Abteilung bevorzugt | 1 | new_business, startup, ma, oem | guard | Cooperates inside, blocks across functions | B18, B20 |

## I Critics and regulators

| ID | 日本語 | English | Deutsch | W | Scenes | Stance | Checks | Issues |
|---|---|---|---|---|---|---|---|---|
| R044 | 従来のやり方を守る人 | Defender of the old way | Verteidiger des bisherigen Wegs | 2 | new_business, startup, ma, oem | persuade | Asks what the old way would have cost and earned | B5, B8 |
| R045 | 規制・規格当局 | Regulator or standards body | Regulierer oder Normungsgremium | 2 | new_business, startup, oem | reviewer | Minimum quality, safety, environmental rules | B22 |
| R046 | 循環経済の審査員 | Circular economy reviewer | Prüfer Kreislaufwirtschaft | 1 | new_business, startup, oem | reviewer | Durability, repair, recovery | B22 |
