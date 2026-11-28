# ISO/IEC 27001:2022 Annex A control map

Source: the author's own plain-English summaries of selected ISO/IEC 27001:2022 Annex A controls, with links to incident-response activities. These are not the text of the standard. Control numbers and titles are given for reference only; consult the official standard for the authoritative requirements.

## 5.7 Threat intelligence
In plain words: collect and analyse information about threats so you can act on it. Related: checking IPs and domains against threat intelligence during triage; brute force, port scan and DNS command-and-control alerts.

## 5.9 Inventory of information and other associated assets
In plain words: keep an up-to-date list of systems and information, with an owner for each. Related: telling an internal backup server or authorised scanner apart from an attacker; false positives.

## 5.15 Access control
In plain words: set rules for who can access what, based on business need. Related: compromised accounts, least privilege, reviewing what an attacker could reach.

## 5.16 Identity management
In plain words: manage every identity, including service accounts, from creation to removal. Related: disabling a compromised account; detecting new accounts created by an attacker.

## 5.17 Authentication information
In plain words: manage passwords and other login secrets properly, and tell people how to handle them. Related: resetting a password after brute force, password spraying or phishing; compromised credentials.

## 5.18 Access rights
In plain words: grant, review, change and remove access rights according to policy. Related: removing access an attacker gained; reviewing what a compromised account was allowed to do.

## 5.24 Information security incident management planning and preparation
In plain words: plan for incidents in advance, with defined processes, roles and responsibilities. Related: preparation phase, playbooks, escalation paths.

## 5.25 Assessment and decision on information security events
In plain words: assess security events and decide whether each one is an incident. Related: triage, true positive versus false positive, verdicts of benign, suspicious or malicious.

## 5.26 Response to information security incidents
In plain words: respond to incidents by following documented procedures. Related: containment, eradication and recovery; disabling compromised accounts, isolating hosts, blocking IPs; brute force with a successful logon.

## 5.27 Learning from information security incidents
In plain words: use what you learn from incidents to improve your controls. Related: lessons learned review, updating playbooks and detection rules.

## 5.28 Collection of evidence
In plain words: have procedures to identify, collect and preserve evidence about security events. Related: preserving logs and disk images before cleanup, chain of custody.

## 6.3 Information security awareness, education and training
In plain words: give people the security training they need for their role. Related: phishing awareness, teaching users to report suspicious emails.

## 6.8 Information security event reporting
In plain words: give people a simple way to report suspected security events quickly. Related: users reporting phishing emails; reporting channels.

## 8.2 Privileged access rights
In plain words: restrict and manage admin and other privileged access. Related: compromised admin or service accounts, special privileges at logon (event ID 4672).

## 8.5 Secure authentication
In plain words: use secure login methods, such as multi-factor authentication, based on how sensitive the access is. Related: stopping brute force and password spraying, protecting compromised accounts.

## 8.7 Protection against malware
In plain words: protect against malware with technology and user awareness. Related: DNS command-and-control, suspicious PowerShell, malicious attachments.

## 8.8 Management of technical vulnerabilities
In plain words: find out about vulnerabilities in your systems, judge your exposure, and fix them. Related: closing the weakness an attacker exploited during eradication; port scans revealing exposed services.

## 8.15 Logging
In plain words: produce, store, protect and review logs of important activity. Related: Windows security event logs such as 4624 and 4625, building incident timelines, evidence.

## 8.16 Monitoring activities
In plain words: monitor networks, systems and applications for unusual behaviour and act on it. Related: SIEM alerts, detecting brute force, unusual logins and suspicious DNS traffic.

## 8.20 Networks security
In plain words: secure and manage networks and network devices. Related: blocking malicious IPs at the firewall, perimeter defence against scanning.

## 8.22 Segregation of networks
In plain words: separate groups of systems and users into different network segments. Related: isolating an infected host, limiting how far an attacker can spread.

## 8.23 Web filtering
In plain words: control access to external websites to reduce exposure to malicious content. Related: blocking command-and-control domains and phishing links.
