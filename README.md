<div align="center">
  <a href="https://tefamsl.github.io/Portfolio/">
    <img src="./assets/header.svg?v=2" width="100%" alt="Mohamed Sayid Lotfy — Infrastructure &amp; Security Engineer (CCNA)" />
  </a>
</div>

<p align="center">
  <a href="https://tefamsl.github.io/Portfolio/"><img src="https://img.shields.io/badge/Portfolio-131E33?style=flat-square&logo=googlechrome&logoColor=2DD4BF" alt="Portfolio"/></a>
  <a href="https://www.linkedin.com/in/mohamedelsayid"><img src="https://img.shields.io/badge/LinkedIn-131E33?style=flat-square&logo=linkedin&logoColor=38BDF8" alt="LinkedIn"/></a>
  <a href="mailto:mohamed-sayid@outlook.com"><img src="https://img.shields.io/badge/Email-131E33?style=flat-square&logo=maildotru&logoColor=2DD4BF" alt="Email"/></a>
  <a href="https://www.linkedin.com/in/mohamedelsayid/details/certifications/"><img src="https://img.shields.io/badge/CCNA_Verified-131E33?style=flat-square&logo=cisco&logoColor=38BDF8" alt="CCNA"/></a>
</p>

<br />

Infrastructure and security engineer with 5+ years of production experience across enterprise, healthcare, and financial IT — currently leading a 5-person operations team across 5 sites. My day-to-day work focuses on firewall segmentation, Cisco automation with Python and Ansible, Active Directory hardening, and Veeam disaster recovery, alongside remote consulting for teams in Egypt, Canada, and Argentina.

---

### Homelab Architecture

<div align="center">
  <img src="./assets/homelab-blueprint.svg?v=3" width="100%" alt="14-VM Homelab Topology: Cloudflare Zero Trust, pfSense Suricata, VMware ESXi 8.0, Proxmox VE, Wazuh SIEM, Active Directory, Ansible, Terraform, EVE-NG" />
</div>

---

### Core Stack

| Domain | Platforms & Tooling |
| :--- | :--- |
| **Networking & Perimeter** | Cisco IOS / IOS-XE, FortiGate, pfSense (Suricata IDS/IPS), Sophos, WireGuard, OpenVPN, IPsec IKEv2, Cloudflare Zero Trust |
| **Systems & Virtualization** | Windows Server, Active Directory, GPO, WSUS, BitLocker, Linux (Ubuntu / RHEL), VMware ESXi 8.0, Proxmox VE, Hyper-V, Veeam DR |
| **Automation & Cloud IaC** | Python (Netmiko, Paramiko), Ansible, Terraform (HCL), PowerShell, Bash, Docker, Kubernetes, Helm, Azure, AWS, GitHub Actions |
| **Security & Observability** | Wazuh SIEM, Elastic Stack, Prometheus, Grafana, Syslog, Sigma / YARA, NIST SP 800-61 Incident Response |
| **Web & Delivery** | React 19, Vite, HTML5 / CSS3 / JavaScript, Cloudflare Pages & Workers, Vercel |

---

### Selected Projects & Repositories

#### Live Products, SaaS & Web

| Project | Scope | Live |
| :--- | :--- | :---: |
| [**claramed**](https://github.com/TefaMSL/claramed) | Multi-tenant clinical practice management SaaS with live scheduling, forecast analytics, and printable Rx on Cloudflare Workers + D1 | [claramed.msayid47.workers.dev](https://claramed.msayid47.workers.dev) |
| [**VIION Group**](https://viion-group.msayid47.workers.dev) | Bilingual (EN/AR) healthcare IT operations portal and engineering dashboard with severity-based SLA tracking on Cloudflare Workers | [viion-group.msayid47.workers.dev](https://viion-group.msayid47.workers.dev) |
| [**naseej-admin-demo**](https://github.com/TefaMSL/naseej-admin-demo) | Arabic RTL SaaS ERP and operations dashboard for multi-branch inventory and orders built with React 19 and Vite 8 | [naseejadmin.vercel.app](https://naseejadmin.vercel.app/) |
| [**business-web-templates**](https://github.com/TefaMSL/business-web-templates) | Zero-dependency multi-page HTML5/CSS3 templates (bilingual AR/EN corporate site and healthcare clinic portal) | [Live Showcase](https://tefamsl.github.io/business-web-templates/) |

#### Infrastructure, DevOps & Cloud Automation

| Repository | Scope | Build |
| :--- | :--- | :---: |
| [**infra-devops-toolkit**](https://github.com/TefaMSL/infra-devops-toolkit) | Cisco Netmiko/Paramiko backups, Linux hardening scripts, AD/Hyper-V PowerShell audits, and Prometheus/Grafana stack | [![Lint](https://github.com/TefaMSL/infra-devops-toolkit/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/TefaMSL/infra-devops-toolkit/actions) |
| [**terraform-cloud-security-blueprints**](https://github.com/TefaMSL/terraform-cloud-security-blueprints) | Terraform modules for Azure Hub-Spoke, AWS VPC, and Cloudflare WAF paired with PowerShell posture checks | [![CI](https://github.com/TefaMSL/terraform-cloud-security-blueprints/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/terraform-cloud-security-blueprints/actions) |
| [**ansible-enterprise-automation**](https://github.com/TefaMSL/ansible-enterprise-automation) | Python dynamic inventory and TCP preflight CLI, Ansible Vault checks, and hybrid Linux/Windows playbooks | [![CI](https://github.com/TefaMSL/ansible-enterprise-automation/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/ansible-enterprise-automation/actions) |
| [**devops-homelab-iac**](https://github.com/TefaMSL/devops-homelab-iac) | Proxmox VE, Azure, and Cloudflare Zero Trust Tunnel provisioning in Terraform with Ansible configuration roles | [![CI](https://github.com/TefaMSL/devops-homelab-iac/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/devops-homelab-iac/actions) |
| [**ci-cd-docker-k8s-lab**](https://github.com/TefaMSL/ci-cd-docker-k8s-lab) | Python API with unit tests, multi-stage Docker build, Trivy vulnerability scanning, Kubernetes manifests, and Helm chart | [![CI/CD](https://github.com/TefaMSL/ci-cd-docker-k8s-lab/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/TefaMSL/ci-cd-docker-k8s-lab/actions) |
| [**cisco-firewall-vpn-automation**](https://github.com/TefaMSL/cisco-firewall-vpn-automation) | Cisco IOS-XE & FortiGate ACL/VPN policy auditor, hardened IKEv2 VTI config generator (Python), and Ansible compliance playbook | [![CI](https://github.com/TefaMSL/cisco-firewall-vpn-automation/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/cisco-firewall-vpn-automation/actions) |
| [**network-automation-labs**](https://github.com/TefaMSL/network-automation-labs) | NetDevOps scripts for OSPF/BGP checks, VLAN provisioning, CIS ACL auditing, and FortiGate/pfSense backups | [![CI](https://github.com/TefaMSL/network-automation-labs/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/network-automation-labs/actions) |
| [**devops-homelab-log**](https://github.com/TefaMSL/devops-homelab-log) | Operational runbooks and troubleshooting notes across Cisco IOS, Linux, Active Directory, Docker, Kubernetes, and SecOps | `35+ runbooks` |

#### Security, SOC & Incident Response

| Repository | Scope | Build |
| :--- | :--- | :---: |
| [**blue-team-security-auditor**](https://github.com/TefaMSL/blue-team-security-auditor) | Python TLS/header checker, log IOC hunter, OpenSSH/Docker/K8s linters, AD PowerShell baseline, and Linux CIS audit | [![CI](https://github.com/TefaMSL/blue-team-security-auditor/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/blue-team-security-auditor/actions) |
| [**incident-response-playbooks**](https://github.com/TefaMSL/incident-response-playbooks) | NIST SP 800-61 playbooks, Windows/Linux live DFIR triage collectors, Sigma/YARA rules, and forensic timeline merger | [![CI](https://github.com/TefaMSL/incident-response-playbooks/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/incident-response-playbooks/actions) |
| [**soc-wazuh-docker-lab**](https://github.com/TefaMSL/soc-wazuh-docker-lab) | Custom Wazuh XML detection rules (Cisco, Sysmon, PowerShell), Python alert responder, and log simulator | [![CI](https://github.com/TefaMSL/soc-wazuh-docker-lab/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TefaMSL/soc-wazuh-docker-lab/actions) |

---

### Live Telemetry & Engineering Snapshot

<p align="center">
  <img width="55.5%" src="./assets/live-status.svg?v=1798867453" alt="Live Production Status" />
  <img width="43.1%" src="./assets/top-langs.svg?v=1798867453" alt="Languages" />
</p>

<p align="center">
  <img width="55.5%" src="./assets/overview.svg?v=1798867453" alt="Engineering Overview" />
  <img width="43.1%" src="./assets/focus.svg?v=1798867453" alt="Engineering Focus" />
</p>

---

### Consulting

Available for remote engagements covering firewall and VPN deployments (FortiGate, pfSense, Sophos), Cisco network architecture, Windows Server/AD hardening, Veeam immutable DR, and business websites.

Reach out via [mohamed-sayid@outlook.com](mailto:mohamed-sayid@outlook.com) or [LinkedIn](https://www.linkedin.com/in/mohamedelsayid).
