# XPOSE AI - Offensive Security Assistant

Een AI-gestuurde assistent voor penetration testing en threat emulation, gebouwd voor XPOSE Security.

## Features

### 🎯 Scope Analyzer
- Analyseer pentest scopes en genereer gedetailleerde playbooks
- Copy-paste ready commands voor elke fase
- EDR/AV evasion technieken inbegrepen
- MITRE ATT&CK mapped

### 🕵️ Threat Emulator
- Automatische OSINT gathering
- Nation-state style aanvalsplannen
- APT-groep TTP emulatie
- Complete kill chain planning

## Quick Start op Replit

### 1. Maak een nieuwe Replit
1. Ga naar [replit.com](https://replit.com)
2. Klik "Create Repl"
3. Kies "Import from GitHub" of "Python"
4. Upload alle bestanden uit deze folder

### 2. Configureer Secrets
In Replit, ga naar "Secrets" (🔒 icoon) en voeg toe:

```
LLM_PROVIDER=groq
LLM_API_KEY=<jouw-groq-api-key>
LLM_MODEL=llama-3.3-70b-versatile
```

**Optioneel voor OSINT:**
```
SHODAN_API_KEY=<jouw-shodan-key>
HUNTER_API_KEY=<jouw-hunter-key>
```

### 3. Krijg een Groq API Key (Gratis)
1. Ga naar [console.groq.com](https://console.groq.com)
2. Maak een account
3. Genereer een API key
4. Kopieer naar Replit Secrets

### 4. Run
Klik de "Run" knop. De app start op port 5000.

## Alternatieve LLM Providers

### OpenAI
```
LLM_PROVIDER=openai
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4-turbo-preview
```

### Anthropic (Claude)
```
LLM_PROVIDER=anthropic
LLM_API_KEY=sk-ant-...
LLM_MODEL=claude-3-5-sonnet-20241022
```

## Knowledge Base Uitbreiden

Voeg je eigen methodologie toe in de `knowledge/` folder:

```
knowledge/
├── methodology/          # Pentest phases
│   ├── 01-reconnaissance.md
│   ├── 02-initial-access.md
│   └── ...
├── apt-playbooks/        # APT group TTPs
│   ├── apt29-cozy-bear.md
│   └── ...
├── osint/                # OSINT techniques
│   └── company-profiling.md
└── tools/                # Tool references
    └── tools-reference.md
```

## API Endpoints

### POST /api/analyze-scope
```json
{
  "scope": "192.168.1.0/24\nwebapp.target.com",
  "includeEvasion": true,
  "includeTools": true
}
```

### POST /api/threat-emulation
```json
{
  "target": "ACME Corporation",
  "include_osint": true
}
```

### GET /api/health
Returns system status en configuratie.

## Deployment

### Replit Deployment
1. Ga naar "Deploy" tab
2. Kies "Reserved VM" of "Autoscale"
3. Configure domain
4. Deploy

### Self-Hosted
```bash
pip install -r requirements.txt
gunicorn --bind 0.0.0.0:5000 main:app
```

## Security Notes

⚠️ **Alleen voor geautoriseerde penetration testing!**

- Gebruik alleen op systemen waarvoor je toestemming hebt
- Bewaar geen gevoelige klantdata in de knowledge base
- Configureer API keys als secrets, niet in code
- Log geen credentials of gevoelige output

## Customization

### System Prompts Aanpassen
Edit de `SCOPE_ANALYZER_PROMPT` en `THREAT_EMULATOR_PROMPT` variabelen in `main.py`.

### OSINT Bronnen Toevoegen
Breid de `gather_osint()` functie uit met extra API's:
- SecurityTrails
- Censys
- VirusTotal
- etc.

### UI Customization
Edit `templates/index.html` voor:
- Extra modes toevoegen
- Output formatting
- Branding

## License

Proprietary - XPOSE Security

---

Gemaakt voor XPOSE Security's red team operations.
