# LEARN – everHome-Erweiterung einfach erklärt

## Wozu das Ganze? (11. Dezember 2026)

Die Rollos haben Funkmotoren von 3T Motors. Home Assistant (HA) kann diese Funksprache
nicht selbst sprechen, die everHome CloudBox aber schon. Diese Erweiterung ist der
**Dolmetscher**: HA schreibt einen Brief an die everHome-Cloud („Rollo Küche runter“),
die Cloud gibt ihn an die CloudBox weiter, und die CloudBox funkt das Rollo an.

## Die Bausteine

| Datei | Was sie tut | Bild |
|---|---|---|
| `manifest.json` | Steckbrief der Erweiterung für HA | Ausweis |
| `application_credentials.py` | Sagt HA, wo die everHome-Anmeldeseite ist | Adresse des Bürgeramts |
| `config_flow.py` | Der Einrichtungs-Dialog in HA (Anmelden bei everHome) | Antragsformular |
| `api.py` | Schickt die Briefe an die Cloud (Geräteliste holen, Befehl senden) | Briefträger |
| `coordinator.py` | Holt alle 30 Sekunden die Geräteliste | Jemand, der regelmäßig den Briefkasten leert |
| `cover.py` | Macht aus jedem everHome-Rollo ein normales HA-Rollo | Übersetzer |
| `logic.py` | Reine Regeln: Welcher Befehl heißt „hoch“? Ist das Rollo zu? | Wörterbuch |
| `tests/test_logic.py` | Prüft das Wörterbuch mit erfundenen Beispielgeräten | Vokabeltest |

## Anmeldung (OAuth2)

Wie „Mit Google anmelden“: Du erlaubst einmal auf der everHome-Seite den Zugriff.
HA bekommt dafür einen **Hausausweis** (Token), der nach einiger Zeit abläuft. HA
erneuert ihn selbst. Client ID und Client Secret liegen nur in HA, nie in diesem Repo.

## Was noch unbekannt ist

everHome schreibt in seiner Doku nicht, wie die Befehle für hoch, runter und stopp
heißen. Die Erweiterung probiert die üblichen Namen (`up`, `down`, `stop`, bei der
Markise `out`/`in`). Jedes Rollo zeigt in HA unter `everhome_actions`, was everHome
wirklich anbietet. Damit können wir nachbessern.

Funkmotoren melden meist keine Position. Dann merkt sich HA einfach den letzten Befehl.
