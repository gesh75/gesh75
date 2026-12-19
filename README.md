# Georgi Gaydarov

**Network engineer building AI-for-NetOps** · 20+ years multivendor · senior leader

The working name for the stack is **GESH**.

**Doctrine:** fail closed · sanitize first · evidence leaves, packets don't · honest coverage.

---

## Featured

**[netlog-ai](https://github.com/gesh75/netlog-ai) v3.0.0** · [PyPI](https://pypi.org/project/netlog-ai/) · [docs](https://gesh75.github.io/netlog-ai/) · [live demo on Hugging Face](https://huggingface.co/spaces/gesh75/netlog-ai)

Sanitize-first network observability, RCA & GitOps remediation for NetOps:

- 5-layer EVPN-VXLAN RCA, declarative YAML vendor KB packs, and change-to-incident correlation (NetBox, ServiceNow, Git)
- Log-storm compression, OTLP/Cloud/SASE & gNMI/Flow ingestion, optional DuckDB/Parquet archive, and a reversible sanitization vault before any LLM call
- Bidirectional Slack/Teams ChatOps, read-only live diagnostic probing (MCP), and GitOps remediation (Ansible/Nornir/Terraform) gated by pre-change validation
- 2,476 tests · 15 golden eval scenarios

`pip install netlog-ai`

---

## Now

Shipping **netlog-ai v3.0.0**. Next: keep the public About/docs aligned with each release, and grow the GESH Lab docs hub.

---

## Projects

Docs hub → [gesh75.github.io](https://gesh75.github.io/) · Hugging Face → [NetOps tools collection](https://huggingface.co/collections/gesh75/netops-tools-6aef9999054238474f968bcd)

### Core GESH Stack

| Project | One-liner | Status |
|---|---|---|
| **[netlog-ai](https://github.com/gesh75/netlog-ai)** | AI network observability: EVPN-VXLAN RCA, YAML KB, ChatOps, OTLP/gNMI, GitOps pre-change remediation. | **v3.0.0** · [PyPI](https://pypi.org/project/netlog-ai/) · [docs](https://gesh75.github.io/netlog-ai/) · [HF demo](https://huggingface.co/spaces/gesh75/netlog-ai) |
| **[argus](https://github.com/gesh75/argus)** | Supervised, fail-closed defensive assessment — 7-layer guardrail, HMAC audit, 315 tests. | supervised RC · [docs](https://gesh75.github.io/argus/) |
| **[aegis](https://github.com/gesh75/aegis)** | Air-gapped change validation on a containerlab twin; sealed compliance evidence; zero egress. | **v0.2.0** · [docs](https://gesh75.github.io/aegis/) |
| **[multivendor-cli-configurator](https://github.com/gesh75/multivendor-cli-configurator)** | 70,000+ CLI commands across 17 vendors — cheatsheet, N-vendor compare, CLI Studio. | **v2.0** · [docs](https://gesh75.github.io/multivendor-cli-configurator/) · [HF Space](https://huggingface.co/spaces/gesh75/multivendor-cli-configurator) · [Intent finder](https://gesh75-multivendor-cli-configurator.static.hf.space/intent-finder.html) |
| **[netbox-mcp-server](https://github.com/gesh75/netbox-mcp-server)** | Read-only MCP server for NetBox data in LLMs. | public · no release tag |

### Labs & Architecture

| Project | One-liner | Status |
|---|---|---|
| **[multivendor-ai-network-lab](https://github.com/gesh75/multivendor-ai-network-lab)** | 26-device lab with risk-gated auto-remediation and RFC 6241 confirmed-commit rollback. | **v0.6.0** · [portal](https://gesh75.github.io/multivendor-ai-network-lab/portal.html) |
| **[napalm-live-lab](https://github.com/gesh75/napalm-live-lab)** | Honest live NAPALM coverage matrix + safe command console (cEOS / SR Linux / FRR). | shipped lab · [docs](https://gesh75.github.io/napalm-live-lab/) |
| **[network-observability-architecture](https://github.com/gesh75/network-observability-architecture)** | Vendor-neutral observability + SoT console (OTLP, NetBox, dual-signal, human-gated AI). | **v2.0** · [docs](https://gesh75.github.io/network-observability-architecture/) |
| **[gesh75.github.io](https://github.com/gesh75/gesh75.github.io)** | Documentation hub for the public network & AI-for-NetOps labs. | live · [hub](https://gesh75.github.io/) |

### Claude Tooling, Datasets & Models

| Project | One-liner | Status |
|---|---|---|
| **[claude-skill-lint](https://github.com/gesh75/claude-skill-lint)** | Zero-dependency linter for Claude Code Agent Skills — 90+ checks, NetOps pack. | **v0.5.0** · [docs](https://gesh75.github.io/claude-skill-lint/) |
| **[claude-mastery-hub](https://github.com/gesh75/claude-mastery-hub)** | Interactive single-page guide to Claude — app, Claude Code, API, MCP, skills, hooks. | **v1.0.0** · [docs](https://gesh75.github.io/claude-mastery-hub/) |
| **[claude-skills](https://github.com/gesh75/claude-skills)** | Personal Claude Code skills library — 134 skills, progressive disclosure, skill-stocktake. | library · rolling library |
| **[netops-intent2cli](https://huggingface.co/datasets/gesh75/netops-intent2cli)** | Synthetic operator intents paired with verbatim commands from the 70,006-command corpus. | dataset · [Hugging Face](https://huggingface.co/datasets/gesh75/netops-intent2cli) |
| **[netops-intent2cli-qwen0.5b-lora](https://huggingface.co/gesh75/netops-intent2cli-qwen0.5b-lora)** | Experimental LoRA adapter: English intent → vendor CLI. Review every command before use. | model · [Hugging Face](https://huggingface.co/gesh75/netops-intent2cli-qwen0.5b-lora) |

---

## Tech

- **Vendors & routing:** Juniper · Arista · Cisco · Palo Alto · Fortinet · FRR · VyOS · BGP/MPLS · EVPN-VXLAN · SD-WAN · SASE · Zero Trust
- **Automation & platforms:** Python · FastAPI · Ansible · Nornir · Terraform · Containerlab · Docker · NetBox · ServiceNow · AWS / Azure · Zscaler
- **Observability:** OTLP · gNMI · Grafana / Loki / Prometheus · DuckDB
- **AI & protocols:** Anthropic Claude · Grok · Pydantic-AI · on-prem LLMs · MCP / FastMCP

## Connect

[LinkedIn](https://www.linkedin.com/in/georgi-gaydarov/) · [X @gesh755](https://x.com/gesh755) · [Hugging Face](https://huggingface.co/gesh75) · [Docs hub](https://gesh75.github.io/)

**Finance & Markets:** [X @GESHFinancial](https://x.com/GESHFinancial) · [GESH Finance](https://geshfinance.com) · [Learn](https://learn.geshfinance.com)
