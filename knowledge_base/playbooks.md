# Tier 1 SOC playbooks

Source: the author's own triage playbooks, matching the SOC Triage Agent project.

## Brute force: no successful logon
Many failed logons (event ID 4625) from one source, with no successful logon afterwards, means the attack has not worked yet. Check the source IP against threat intelligence. If it is malicious, block the source IP and monitor the targeted account. If the source is an internal server, it is usually a service with an old saved password; tell the system owner. Verdict: suspicious if the source is malicious, benign if it is a known internal system.

## Brute force: successful logon
If an attacker logged in successfully after a brute force, treat the account as compromised. Disable the account, reset its password and revoke any active sessions. Block the source IP. Then review what the account did after the successful logon (event ID 4624): which systems it accessed, any new accounts or scheduled tasks it created, and any data it touched. Get human approval before disabling the account, and escalate to Tier 2. Verdict: malicious.

## Password spraying
If one source IP has failed logons across many different accounts, suspect password spraying. Block the source IP, check whether any of those accounts then logged in successfully, and force a password reset for any account that did. Recommend multi-factor authentication for the targeted accounts.

## Port scan from the internet
A port scan against internet-facing systems is reconnaissance. Check the source IP against threat intelligence and block it at the perimeter firewall if it is malicious. If the scanner is the organisation's own authorised vulnerability scanner, close the alert as benign. Check that only the expected ports are open. Verdict: suspicious for a malicious source, benign for an authorised scanner.

## DNS command and control
If a host is making hundreds of DNS queries to a suspicious domain, check the domain against threat intelligence. If it is a known command-and-control domain, isolate the host from the network so the malware cannot receive instructions or spread, block the domain, and escalate for malware investigation. Preserve evidence from the host before it is rebuilt. Verdict: malicious.

## Reported phishing email
When a user reports a phishing email, check the sender, the links and any attachments without clicking them, using a sandbox or URL reputation service. Search the mail system for the same message sent to other people and remove it from all mailboxes. If anyone clicked the link or entered their password, reset that password and check their account for suspicious logons. Thank the user for reporting.

## Suspicious PowerShell execution
For an alert about unusual PowerShell, look at the full command line. Encoded commands, downloads from the internet, and PowerShell started by Word or Excel are strong warning signs. Check which user ran it, on which host, and what it connected to. If it looks malicious, isolate the host and escalate to Tier 2. If it was a known admin script, record that and close the alert.

## Windows security event IDs reference
Useful Windows security event IDs for triage: 4624 is a successful logon, 4625 is a failed logon, 4740 is an account locked out, 4720 is a user account created, 4672 means special (admin) privileges were assigned at logon, and 4688 is a new process created. A burst of 4625 followed by a 4624 for the same account is the classic sign of a successful brute force.

## Escalation to Tier 2
Escalate to Tier 2 when an account or host is confirmed or likely compromised, when the alert does not match any playbook, when there is no indicator to investigate, or when containment would disrupt the business. Never close an alert you cannot explain. Hand over the timeline, the evidence collected, and what has already been done.
