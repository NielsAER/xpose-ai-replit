# APT29 (Cozy Bear) - Playbook

## Attribution
- **Origin**: Russia (SVR - Foreign Intelligence Service)
- **Active Since**: 2008
- **Targets**: Government, diplomatic, think tanks, healthcare, energy
- **Notable Operations**: SolarWinds (2020), DNC hack (2016), COVID-19 research (2020)

## Characteristics
- Extremely stealthy en geduldig
- Heavy focus op supply chain attacks
- Geavanceerde custom malware
- Uitgebreide living-off-the-land technieken
- Lange dwell times (maanden tot jaren)

## Kill Chain

### 1. Initial Access
**Primaire vectoren:**
- Supply chain compromise (software updates)
- Spear-phishing met malicious links
- Exploitation van public-facing applicaties (Exchange, VPN)

**Technieken:**
```bash
# Typische phishing setup
# Gecompromitteerde legitieme site als staging
# Link naar malicious ISO/LNK file

# SolarWinds-style supply chain
# Inject malicious code in build pipeline
# Signed malware via legitimate update mechanism
```

### 2. Execution
**WellMess/WellMail malware:**
```bash
# Golang-based RAT
# Communication via HTTP/HTTPS
# AES-encrypted C2 traffic
# DNS tunneling als backup
```

**SUNBURST characteristics:**
- Dormant periode van 12-14 dagen
- Process name masquerading
- Steganography voor data hiding

### 3. Persistence
**Favoriete technieken:**
```powershell
# WMI Event Subscriptions
$Filter = Set-WmiInstance -Namespace "root\subscription" -Class __EventFilter -Arguments @{Name="f"; EventNameSpace="root\cimv2"; QueryLanguage="WQL"; Query="SELECT * FROM __InstanceModificationEvent WITHIN 60 WHERE TargetInstance ISA 'Win32_PerfFormattedData_PerfOS_System'"}

# Scheduled Tasks (named to blend in)
schtasks /create /tn "Microsoft\Windows\UpdateOrchestrator\Schedule Scan" /tr "C:\ProgramData\update.exe" /sc daily

# Registry Run keys met legitimate-looking names
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "SecurityHealth" /d "rundll32.exe shell32.dll,ShellExec_RunDLL C:\ProgramData\health.exe"
```

### 4. Defense Evasion
**Signature APT29 technieken:**
```powershell
# In-memory execution only
# Avoid touching disk where possible

# Timestomping
(Get-Item C:\temp\payload.exe).LastWriteTime = (Get-Date "01/01/2020")

# Code signing met gestolen certificates

# Process hollowing
# Living-off-the-land binaries exclusively

# SUNBURST-style process checks
# Vermijd execution als:
# - Security tools detected
# - Analysis environment detected
# - Non-target organization
```

### 5. Credential Access
```powershell
# Token stealing over password dumping
# Kerberos ticket extraction

# SAML token forging (Golden SAML)
# Vereist toegang tot AD FS signing certificate

# Azure AD token manipulation
# OAuth token theft
```

### 6. Lateral Movement
**Preferred methods:**
```powershell
# WinRM met gestolen credentials
Enter-PSSession -ComputerName target -Credential $cred

# Admin shares
copy payload.exe \\target\C$\Windows\Temp\

# WMI remote execution
wmic /node:target process call create "cmd /c payload.exe"

# Vermijd noisy technieken zoals PsExec
```

### 7. Collection & Exfiltration
```bash
# Data staging in gecomprimeerde, encrypted archives
# Exfil via HTTPS naar gecompromitteerde legitieme sites
# Low-and-slow exfiltration
# DNS tunneling als backup channel

# SUNBURST exfil method:
# Data encoded in HTTP response bodies
# Mimics legitimate Orion API traffic
```

## Detection Opportunities

### Network Indicators
- Unusual DNS patterns (DNS tunneling)
- HTTPS traffic naar ongebruikelijke endpoints
- Anomalous API calls naar cloud services

### Host Indicators
- WMI event subscriptions
- Suspicious scheduled tasks
- Anomalous process parent-child relationships
- In-memory only execution patterns

### MITRE ATT&CK Mapping
- T1195.002 - Supply Chain Compromise
- T1566.002 - Spear-phishing Link
- T1059.001 - PowerShell
- T1047 - WMI
- T1053.005 - Scheduled Task
- T1550.001 - Application Access Token
- T1021.006 - WinRM
- T1041 - Exfiltration Over C2

## Emulation Recommendations

1. **Start met supply chain perspective**
   - Identificeer software die target gebruikt
   - Zoek naar update mechanisms

2. **Phishing als alternatief**
   - Research medewerkers grondig
   - Custom lures gebaseerd op actual events

3. **Post-exploitation: stealth first**
   - Avoid common tools (Mimikatz, Cobalt Strike)
   - Custom tooling of living-off-the-land

4. **Persistence: blend in**
   - Scheduled tasks met legitieme namen
   - WMI subscriptions

5. **Exfil: patience**
   - Low-bandwidth, long-duration
   - Encrypted, mimicking legitimate traffic
