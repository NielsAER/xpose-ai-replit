# OSINT Methodology

## Company Profiling

### Basic Information
```bash
# LinkedIn company page scraping hints
# Bekijk: Aantal werknemers, locaties, groei

# Crunchbase/PitchBook
# Funding rounds, investors, financials

# Glassdoor
# Employee reviews, salary info, tech stack hints
```

### Domain Intelligence
```bash
# DNS records
dig target.com ANY +noall +answer
dig target.com MX +short
dig target.com NS +short

# Subdomains via certificate transparency
curl -s "https://crt.sh/?q=%.target.com&output=json" | jq -r '.[].name_value' | sort -u

# SecurityTrails (historische DNS)
curl -s "https://api.securitytrails.com/v1/domain/target.com" -H "APIKEY: $KEY"

# Passive DNS
# Bekijk historical changes voor acquisition/merger hints
```

### Technology Stack Discovery
```bash
# BuiltWith
curl "https://api.builtwith.com/v20/api.json?KEY=$KEY&LOOKUP=target.com"

# Wappalyzer (browser extension of CLI)
wappalyzer https://target.com

# WhatWeb
whatweb -a 3 https://target.com

# Check job postings voor tech stack hints
# Indeed, LinkedIn jobs, Glassdoor
```

### Email Discovery
```bash
# Hunter.io
curl "https://api.hunter.io/v2/domain-search?domain=target.com&api_key=$KEY"

# Phonebook.cz
# Gratis email pattern discovery

# Clearbit Connect (Chrome extension)

# Email patterns testen
# firstname.lastname@
# f.lastname@
# firstname_lastname@
```

### Employee Enumeration
```bash
# LinkedIn Sales Navigator
# Boolean search: company:"Target Corp" AND title:"engineer"

# theHarvester
theHarvester -d target.com -b linkedin

# CrossLinked (LinkedIn scraper)
crosslinked -f '{first}.{last}@target.com' -t 10 'Target Corporation'

# Name formats genereren
# John Smith -> jsmith, john.smith, johnsmith, j.smith
```

## Infrastructure Mapping

### IP Space Discovery
```bash
# BGP/ASN lookup
whois -h whois.radb.net -- '-i origin AS12345'

# Hurricane Electric BGP Toolkit
curl "https://bgp.he.net/AS12345#_prefixes"

# Shodan ASN search
shodan search "asn:AS12345"
```

### Cloud Footprint
```bash
# AWS S3 bucket enumeration
aws s3 ls s3://target-bucket --no-sign-request
# Common patterns: target, target-backup, target-dev, target-prod

# Azure blob enumeration
# https://target.blob.core.windows.net/

# GCP bucket enumeration
gsutil ls gs://target-bucket

# Subdomain patterns for cloud
# app.target.com -> AWS
# api.target.com -> GCP
# Check CNAME records voor hints
```

### GitHub Intelligence
```bash
# Dorking
site:github.com "target.com"
site:github.com "target" password OR secret OR api_key

# GitHub search
org:targetcorp filename:.env
org:targetcorp extension:sql

# Trufflehog
trufflehog github --org=targetcorp

# GitLeaks
gitleaks detect --source=/path/to/repo
```

## Social Engineering Reconnaissance

### Social Media Profiling
```bash
# Key employees identificeren
# - C-level voor whale phishing
# - IT/Security voor targeted attacks
# - Recent hires (minder security aware)

# Platforms te checken
# LinkedIn, Twitter, Facebook, Instagram
# Conference presentations
# Blog posts, podcasts

# Tools
# Maltego, SpiderFoot
# Social Analyzer
```

### Physical Security Recon
```bash
# Google Maps / Street View
# - Entrances
# - Security cameras
# - Building layout

# Job postings voor fysieke locaties

# Badge photos op social media
# - Badge design
# - Lanyard colors
# - Dress code
```

## Credential Discovery

### Breach Data
```bash
# Have I Been Pwned API
curl "https://haveibeenpwned.com/api/v3/breachedaccount/user@target.com"

# DeHashed (paid)
# IntelX
# WeLeakInfo alternatives

# Paste sites
# Pastebin, Ghostbin, etc.
```

### Password Patterns
```bash
# Bedrijfsnaam + jaar: Target2024!
# Seizoen + jaar: Winter2024!
# Maand + jaar: January2024!
# Sport teams, local references

# Keyboard walks
qwerty, 123456, etc.
```

## OSINT Automation

### Recon-ng
```bash
recon-ng
> marketplace install all
> workspaces create target
> db insert domains target.com
> modules load recon/domains-hosts/google_site_web
> run
```

### Amass
```bash
amass enum -active -d target.com -config config.ini -o amass_results.txt
amass intel -asn 12345
```

### SpiderFoot
```bash
# Web UI
python3 ./sf.py -l 127.0.0.1:5001

# CLI scan
python3 ./sf.py -m all -s target.com -o output.json
```

## Output Format

### Target Profile Template
```markdown
# Target: [Company Name]

## Company Overview
- Industry:
- Size: X employees
- Locations:
- Revenue:

## Technical Infrastructure
- Domains:
- IP Ranges:
- Cloud providers:
- Tech stack:

## Key Personnel
- CEO/Leadership:
- IT/Security contacts:
- Recent hires:

## Attack Surface
- External services:
- Email patterns:
- Identified vulnerabilities:

## Recommended Attack Vectors
1.
2.
3.
```
