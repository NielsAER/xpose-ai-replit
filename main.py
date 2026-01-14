"""
XPOSE AI - Offensive Security Assistant
========================================
Een AI-assistent voor penetration testing en threat emulation.

Twee modes:
1. Scope Analyzer - Genereert pentest playbooks op basis van scope
2. Threat Emulator - OSINT + nation-state aanvalsplannen

Gemaakt voor XPOSE Security by Niels
"""

import os
import json
import re
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response
import requests
from pathlib import Path

app = Flask(__name__)

# =============================================================================
# CONFIGURATIE
# =============================================================================

# LLM Backend configuratie - kies je provider
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "groq")  # groq, openai, anthropic
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "llama-3.3-70b-versatile")  # Voor Groq

# OSINT API Keys (optioneel)
SHODAN_API_KEY = os.environ.get("SHODAN_API_KEY", "")
HUNTER_API_KEY = os.environ.get("HUNTER_API_KEY", "")

# Knowledge base pad
KNOWLEDGE_BASE_PATH = Path("knowledge")


# =============================================================================
# KNOWLEDGE BASE LOADER
# =============================================================================

def load_knowledge_base():
    """Laadt alle markdown bestanden uit de knowledge base."""
    knowledge = {}
    
    if not KNOWLEDGE_BASE_PATH.exists():
        return knowledge
    
    for md_file in KNOWLEDGE_BASE_PATH.rglob("*.md"):
        relative_path = md_file.relative_to(KNOWLEDGE_BASE_PATH)
        category = str(relative_path.parent)
        
        if category not in knowledge:
            knowledge[category] = []
        
        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()
            knowledge[category].append({
                "file": md_file.name,
                "content": content
            })
    
    return knowledge


def get_relevant_knowledge(mode: str, context: str = "") -> str:
    """Haalt relevante knowledge op basis van mode en context."""
    knowledge = load_knowledge_base()
    relevant_sections = []
    
    if mode == "scope":
        # Voor scope analysis: methodology + tools
        for category in ["methodology", "tools"]:
            if category in knowledge:
                for doc in knowledge[category]:
                    relevant_sections.append(f"## {doc['file']}\n{doc['content']}")
    
    elif mode == "threat":
        # Voor threat emulation: apt-playbooks + osint + methodology
        for category in ["apt-playbooks", "osint", "methodology"]:
            if category in knowledge:
                for doc in knowledge[category]:
                    relevant_sections.append(f"## {doc['file']}\n{doc['content']}")
    
    return "\n\n---\n\n".join(relevant_sections)


# =============================================================================
# SYSTEM PROMPTS
# =============================================================================

SCOPE_ANALYZER_PROMPT = """Je bent XPOSE AI, een elite offensive security consultant met expertise op nation-state niveau.

## Jouw Rol
Je analyseert penetration test scopes en genereert gedetailleerde, uitvoerbare playbooks voor red team operators.

## Jouw Output Format
Voor elke scope genereer je een gestructureerd playbook met:

### 1. SCOPE ANALYSE
- Assets identificatie (IP ranges, domeinen, applicaties)
- Attack surface mapping
- Prioritering op basis van risico

### 2. RECONNAISSANCE FASE
- Passive recon technieken en tools
- Active recon met specifieke commands
- Expected output en wat te zoeken

### 3. VULNERABILITY ASSESSMENT
- Automatische scanning strategie
- Handmatige testing prioriteiten
- Tool configuraties

### 4. EXPLOITATION PLANNING
- Potentiële attack vectors per asset type
- Exploit chains en dependencies
- Risk/reward analyse per vector

### 5. POST-EXPLOITATION ROADMAP
- Persistence opties
- Lateral movement paden
- Privilege escalation routes
- Data collection targets

### 6. TOOLS & COMMANDS
Geef voor elke fase concrete, copy-paste ready commands met:
- Exacte syntax
- Verwachte output
- Volgende stappen op basis van resultaat

## Belangrijke Regels
- Wees specifiek, geen vage adviezen
- Geef concrete commands, geen "gebruik tool X"
- Denk als een nation-state actor: grondig, geduldig, ondetecteerbaar
- Overweeg EDR/AV evasion bij elke stap
- Prioriteer stealth boven snelheid

## Knowledge Base Context
{knowledge_context}

## Scope om te Analyseren
{scope}

Genereer nu een volledig pentest playbook voor deze scope."""


THREAT_EMULATOR_PROMPT = """Je bent XPOSE AI, een threat intelligence analyst en red team planner met expertise in APT-groep tactieken.

## Jouw Rol
Je ontvangt een bedrijfsnaam en genereert een volledig threat emulation plan gebaseerd op hoe een nation-state actor dit bedrijf zou aanvallen.

## Jouw Aanpak

### FASE 1: TARGET PROFILING
Op basis van de bedrijfsnaam, analyseer:
- Industrie en sector
- Geschatte grootte (werknemers, omzet)
- Geografische aanwezigheid
- Technologie stack (gebaseerd op job postings, LinkedIn, etc.)
- Relevante APT-groepen die deze sector targeten

### FASE 2: OSINT GATHERING PLAN
Geef concrete stappen voor:
- Domein enumeratie
- Email harvesting
- Employee discovery (LinkedIn, sociale media)
- Technology fingerprinting
- Leaked credentials check
- Supply chain mapping

### FASE 3: INITIAL ACCESS VECTORS
Gebaseerd op het profiel, prioriteer:
- Phishing scenarios (met templates)
- External services exploitation
- Supply chain compromises
- Physical intrusion mogelijkheden

### FASE 4: APT-STYLE ATTACK CHAIN
Een complete kill chain zoals een nation-state actor zou uitvoeren:
1. Initial Access
2. Execution
3. Persistence
4. Privilege Escalation
5. Defense Evasion
6. Credential Access
7. Discovery
8. Lateral Movement
9. Collection
10. Exfiltration

### FASE 5: DETECTION GAPS
Identificeer waar traditionele security waarschijnlijk faalt:
- EDR bypasses
- Network detection gaps
- Log blind spots

## Output Format
Geef voor elke fase:
- Concrete acties en commands
- Tools en configuraties
- Verwachte resultaten
- Risico-inschatting
- Mitigatie-adviezen (voor de klant rapportage)

## Knowledge Base Context
{knowledge_context}

## OSINT Data (indien beschikbaar)
{osint_data}

## Target Bedrijf
{target}

Genereer nu een volledig threat emulation plan voor dit bedrijf."""


# =============================================================================
# LLM INTERFACE
# =============================================================================

def call_llm(prompt: str, stream: bool = True):
    """Roept de geconfigureerde LLM aan."""
    
    if LLM_PROVIDER == "groq":
        return call_groq(prompt, stream)
    elif LLM_PROVIDER == "openai":
        return call_openai(prompt, stream)
    elif LLM_PROVIDER == "anthropic":
        return call_anthropic(prompt, stream)
    else:
        raise ValueError(f"Unknown LLM provider: {LLM_PROVIDER}")


def call_groq(prompt: str, stream: bool = True):
    """Groq API call met streaming."""
    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": LLM_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 8000,
        "stream": stream
    }
    
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers=headers,
        json=data,
        stream=stream
    )
    
    if stream:
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith("data: "):
                    json_str = line[6:]
                    if json_str.strip() == "[DONE]":
                        break
                    try:
                        chunk = json.loads(json_str)
                        if chunk["choices"][0]["delta"].get("content"):
                            yield chunk["choices"][0]["delta"]["content"]
                    except json.JSONDecodeError:
                        continue
    else:
        result = response.json()
        yield result["choices"][0]["message"]["content"]


def call_openai(prompt: str, stream: bool = True):
    """OpenAI API call met streaming."""
    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": LLM_MODEL or "gpt-4-turbo-preview",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 8000,
        "stream": stream
    }
    
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers=headers,
        json=data,
        stream=stream
    )
    
    if stream:
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith("data: "):
                    json_str = line[6:]
                    if json_str.strip() == "[DONE]":
                        break
                    try:
                        chunk = json.loads(json_str)
                        if chunk["choices"][0]["delta"].get("content"):
                            yield chunk["choices"][0]["delta"]["content"]
                    except json.JSONDecodeError:
                        continue
    else:
        result = response.json()
        yield result["choices"][0]["message"]["content"]


def call_anthropic(prompt: str, stream: bool = True):
    """Anthropic Claude API call met streaming."""
    headers = {
        "x-api-key": LLM_API_KEY,
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    data = {
        "model": LLM_MODEL or "claude-3-5-sonnet-20241022",
        "max_tokens": 8000,
        "messages": [{"role": "user", "content": prompt}],
        "stream": stream
    }
    
    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers=headers,
        json=data,
        stream=stream
    )
    
    if stream:
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith("data: "):
                    try:
                        chunk = json.loads(line[6:])
                        if chunk["type"] == "content_block_delta":
                            yield chunk["delta"].get("text", "")
                    except json.JSONDecodeError:
                        continue
    else:
        result = response.json()
        yield result["content"][0]["text"]


# =============================================================================
# OSINT ENGINE
# =============================================================================

def gather_osint(target: str) -> dict:
    """Verzamelt OSINT data over een target."""
    osint_data = {
        "target": target,
        "timestamp": datetime.now().isoformat(),
        "dns": {},
        "whois": {},
        "shodan": {},
        "emails": [],
        "subdomains": []
    }
    
    # Basis domain extraction
    domain = extract_domain(target)
    if domain:
        osint_data["domain"] = domain
        
        # DNS lookups (basis)
        osint_data["dns"] = perform_dns_lookup(domain)
        
        # Shodan lookup (indien API key)
        if SHODAN_API_KEY:
            osint_data["shodan"] = shodan_lookup(domain)
        
        # Hunter.io email lookup (indien API key)
        if HUNTER_API_KEY:
            osint_data["emails"] = hunter_lookup(domain)
    
    return osint_data


def extract_domain(target: str) -> str:
    """Extraheert domein uit bedrijfsnaam of URL."""
    # Simpele heuristiek - kan uitgebreid worden
    target = target.lower().strip()
    
    # Als het al een domein lijkt
    if "." in target and " " not in target:
        return target.replace("http://", "").replace("https://", "").split("/")[0]
    
    # Anders, maak een educated guess
    company_name = re.sub(r'[^a-z0-9]', '', target)
    return f"{company_name}.com"  # Basis guess


def perform_dns_lookup(domain: str) -> dict:
    """Voert basis DNS lookups uit."""
    import socket
    
    results = {"A": [], "MX": [], "NS": [], "TXT": []}
    
    try:
        # A records
        results["A"] = socket.gethostbyname_ex(domain)[2]
    except:
        pass
    
    # Voor MX, NS, TXT zou je dnspython nodig hebben
    # Dit is een placeholder voor de basis functionaliteit
    
    return results


def shodan_lookup(domain: str) -> dict:
    """Zoekt informatie op via Shodan API."""
    if not SHODAN_API_KEY:
        return {}
    
    try:
        response = requests.get(
            f"https://api.shodan.io/dns/resolve?hostnames={domain}&key={SHODAN_API_KEY}"
        )
        ip = response.json().get(domain)
        
        if ip:
            host_response = requests.get(
                f"https://api.shodan.io/shodan/host/{ip}?key={SHODAN_API_KEY}"
            )
            return host_response.json()
    except:
        pass
    
    return {}


def hunter_lookup(domain: str) -> list:
    """Zoekt emails via Hunter.io API."""
    if not HUNTER_API_KEY:
        return []
    
    try:
        response = requests.get(
            f"https://api.hunter.io/v2/domain-search?domain={domain}&api_key={HUNTER_API_KEY}"
        )
        data = response.json()
        return [email["value"] for email in data.get("data", {}).get("emails", [])]
    except:
        pass
    
    return []


def format_osint_data(osint_data: dict) -> str:
    """Formatteert OSINT data voor de prompt."""
    if not osint_data:
        return "Geen OSINT data beschikbaar. Gebruik de aanbevolen OSINT technieken handmatig."
    
    sections = []
    
    if osint_data.get("domain"):
        sections.append(f"**Domein:** {osint_data['domain']}")
    
    if osint_data.get("dns", {}).get("A"):
        sections.append(f"**IP Adressen:** {', '.join(osint_data['dns']['A'])}")
    
    if osint_data.get("emails"):
        sections.append(f"**Gevonden Emails:** {', '.join(osint_data['emails'][:10])}")
    
    if osint_data.get("shodan"):
        shodan = osint_data["shodan"]
        if shodan.get("ports"):
            sections.append(f"**Open Ports (Shodan):** {shodan['ports']}")
        if shodan.get("vulns"):
            sections.append(f"**Bekende Vulnerabilities:** {list(shodan['vulns'].keys())}")
    
    return "\n".join(sections) if sections else "Basis OSINT uitgevoerd, geen significante data gevonden."


# =============================================================================
# FLASK ROUTES
# =============================================================================

@app.route("/")
def index():
    """Hoofdpagina met web interface."""
    return render_template("index.html")


@app.route("/api/analyze-scope", methods=["POST"])
def analyze_scope():
    """API endpoint voor scope analyse."""
    data = request.json
    scope = data.get("scope", "")
    
    if not scope:
        return jsonify({"error": "Geen scope opgegeven"}), 400
    
    # Laad relevante knowledge
    knowledge_context = get_relevant_knowledge("scope")
    
    # Bouw de prompt
    prompt = SCOPE_ANALYZER_PROMPT.format(
        knowledge_context=knowledge_context,
        scope=scope
    )
    
    def generate():
        for chunk in call_llm(prompt, stream=True):
            yield f"data: {json.dumps({'content': chunk})}\n\n"
        yield "data: [DONE]\n\n"
    
    return Response(generate(), mimetype="text/event-stream")


@app.route("/api/threat-emulation", methods=["POST"])
def threat_emulation():
    """API endpoint voor threat emulation planning."""
    data = request.json
    target = data.get("target", "")
    include_osint = data.get("include_osint", True)
    
    if not target:
        return jsonify({"error": "Geen target opgegeven"}), 400
    
    # Verzamel OSINT indien gewenst
    osint_data = {}
    if include_osint:
        osint_data = gather_osint(target)
    
    # Laad relevante knowledge
    knowledge_context = get_relevant_knowledge("threat")
    
    # Bouw de prompt
    prompt = THREAT_EMULATOR_PROMPT.format(
        knowledge_context=knowledge_context,
        osint_data=format_osint_data(osint_data),
        target=target
    )
    
    def generate():
        # Stuur eerst de OSINT data
        yield f"data: {json.dumps({'type': 'osint', 'data': osint_data})}\n\n"
        
        # Dan de LLM response
        for chunk in call_llm(prompt, stream=True):
            yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"
        yield "data: [DONE]\n\n"
    
    return Response(generate(), mimetype="text/event-stream")


@app.route("/api/health")
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "llm_provider": LLM_PROVIDER,
        "llm_configured": bool(LLM_API_KEY),
        "shodan_configured": bool(SHODAN_API_KEY),
        "hunter_configured": bool(HUNTER_API_KEY),
        "knowledge_base_loaded": KNOWLEDGE_BASE_PATH.exists()
    })


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   ██╗  ██╗██████╗  ██████╗ ███████╗███████╗     █████╗ ██╗   ║
    ║   ╚██╗██╔╝██╔══██╗██╔═══██╗██╔════╝██╔════╝    ██╔══██╗██║   ║
    ║    ╚███╔╝ ██████╔╝██║   ██║███████╗█████╗      ███████║██║   ║
    ║    ██╔██╗ ██╔═══╝ ██║   ██║╚════██║██╔══╝      ██╔══██║██║   ║
    ║   ██╔╝ ██╗██║     ╚██████╔╝███████║███████╗    ██║  ██║██║   ║
    ║   ╚═╝  ╚═╝╚═╝      ╚═════╝ ╚══════╝╚══════╝    ╚═╝  ╚═╝╚═╝   ║
    ║                                                               ║
    ║   Offensive Security AI Assistant                             ║
    ║   by XPOSE Security                                           ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    
    # Check configuratie
    if not LLM_API_KEY:
        print("⚠️  WAARSCHUWING: LLM_API_KEY niet geconfigureerd!")
        print("   Stel in via Replit Secrets: LLM_API_KEY=<jouw-key>")
    
    app.run(host="0.0.0.0", port=5000, debug=True)
