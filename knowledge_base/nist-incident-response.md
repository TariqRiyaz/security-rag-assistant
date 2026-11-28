# Incident response lifecycle (summary of NIST guidance)

Source: plain-English summary of NIST Special Publication 800-61 (Computer Security Incident Handling Guide). NIST publications are US government works in the public domain. Revision 2 describes four phases; Revision 3 (2025) reorganises the guidance around the NIST Cybersecurity Framework 2.0 functions. This summary follows the classic phases because they are what most SOC playbooks still use.

## Overview of the incident response lifecycle
Incident response runs as a cycle: preparation, detection and analysis, containment, eradication and recovery, then post-incident activity. Lessons from each incident feed back into preparation, so the team gets better over time. Not every alert is an incident; an incident is an event that actually harms, or threatens to harm, the confidentiality, integrity or availability of information.

## Preparation
Preparation happens before anything goes wrong. The team needs documented playbooks, clear roles and contact lists, logging turned on for important systems, tools for collecting evidence, and practice through exercises. An asset inventory matters here too: you cannot tell whether activity is normal if you do not know what systems you own and who owns them.

## Detection and analysis
Detection is noticing that something may be wrong, usually through SIEM alerts, endpoint tools, or user reports. Analysis is deciding whether it is a real incident and how serious it is. Analysts check threat intelligence, correlate logs across systems, build a timeline, and separate true positives from false positives. Everything found should be written down as it happens.

## Prioritising incidents
Incidents are prioritised by impact, not by the order they arrive. Consider the functional impact on the business (are services down?), the information impact (was sensitive data accessed or stolen?), and recoverability (how hard and slow will it be to recover?). A compromised domain controller outranks a blocked port scan.

## Containment
Containment stops the damage from spreading while the incident is investigated. Examples are disabling a compromised account, blocking a malicious IP address, or isolating an infected host from the network. Contain first, then remove the cause. Choose a containment strategy based on the risk of leaving the attacker in place versus the business cost of the action, and get approval for disruptive actions.

## Eradication
Eradication removes the cause of the incident: deleting malware, closing the vulnerability that was exploited, removing attacker persistence such as new accounts or scheduled tasks, and resetting every credential the attacker may have obtained. Eradication only works if analysis found the full scope; missing one backdoor means the attacker returns.

## Recovery
Recovery returns systems to normal operation safely. Restore from clean backups or rebuild systems, patch them, re-enable accounts with new credentials, and monitor closely afterwards for signs that the attacker is still present. Bring systems back in stages, most critical first, and confirm each one is working and clean.

## Post-incident activity and lessons learned
After the incident, hold a lessons learned review: what happened, what was done, what worked, what did not, and what should change. Update playbooks, detection rules and controls so the same incident is caught faster or prevented next time. Keep the incident report as a record.

## Evidence handling and chain of custody
Preserve evidence before cleaning up a compromised system, because eradication can destroy the logs, memory and files needed to understand what happened. Collect evidence in a way that keeps it intact, record who collected it, when and how, and track every hand-over. This record is the chain of custody, and it matters if the incident leads to legal action or an insurance claim.

## Incident documentation and communication
Record every action with a timestamp in the incident ticket. Communicate on a need-to-know basis: the incident team, system owners, management, and where required legal, regulators or affected customers. Avoid discussing an active incident over systems the attacker may control.
