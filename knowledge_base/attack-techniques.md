# Attacker techniques (MITRE ATT&CK)

Source: plain-English summaries of selected MITRE ATT&CK techniques. ATT&CK is a free knowledge base of attacker behaviour published by The MITRE Corporation; see attack.mitre.org for the full, authoritative descriptions. © The MITRE Corporation. Used with attribution.

## T1110 Brute Force
Brute force (T1110) is repeatedly guessing passwords until one works. In Windows logs it shows up as many failed logons (event ID 4625) for an account, sometimes followed by a successful logon (event ID 4624). Defences include account lockout, multi-factor authentication, strong password policy, and alerting on bursts of failed logons.

## T1110.003 Password Spraying
Password spraying (T1110.003) is a type of brute force that tries one or two common passwords against many accounts, instead of many passwords against one account. Because each account only sees a few failures, it avoids lockout. Look for one source IP failing logons across many different accounts in a short time.

## T1078 Valid Accounts
Valid accounts (T1078) means the attacker is using a real, legitimate account, often after stealing or guessing its password. Activity looks normal because the credentials are genuine, so detection relies on unusual behaviour: odd login times or locations, a service account logging in interactively, or access to systems the account never normally touches. A successful brute force usually leads straight to this technique.

## T1046 Network Service Discovery
Network service discovery (T1046) is scanning to find which hosts are up and which ports and services are open. It is reconnaissance: usually a step before an attack, not a compromise in itself. Internet-facing systems are scanned constantly, and internal scanning from an unexpected host is more worrying than scanning from the internet.

## T1071.004 Application Layer Protocol: DNS
Using DNS for command and control (T1071.004) means malware talks to its controller by hiding messages in DNS queries and responses. DNS is rarely blocked, so it is a popular channel. Warning signs are a host making hundreds of queries to one unusual domain, very long or random-looking subdomains, and domains flagged by threat intelligence.

## T1566 Phishing
Phishing (T1566) is sending deceptive messages, usually email, to trick people into clicking a malicious link, opening a malicious attachment, or handing over credentials. It is one of the most common ways attackers get initial access. Defences include email filtering, user awareness training, and an easy way for users to report suspicious messages.

## T1059.001 PowerShell
PowerShell (T1059.001) is abused by attackers to run commands and download tools while blending in with normal administration. Warning signs include encoded commands (the -EncodedCommand flag), PowerShell launched by Office documents, downloads from the internet, and execution on machines where it is not normally used. PowerShell script block logging makes this much easier to investigate.
