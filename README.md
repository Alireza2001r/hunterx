# HunterX

\<p align="center">
&#x20; \<img src="assets/images/banner.png" alt="HunterX Banner" width="100%">
\</p>

\<h1 align="center">HunterX\</h1>

\<p align="center">   \<strong>Modern Workspace-Aware Reconnaissance Framework\</strong> \</p>

\<p align="center">   A modular reconnaissance framework built for Bug Bounty Hunters, Penetration Testers, and Security Researchers. \</p>

\<p align="center">   \<strong>Discover once. Store everything. Reuse everywhere.\</strong> \</p>

\<p align="center">   Fast · Modular · Intelligent · Extensible \</p>

\<p align="center">   \<a href="[https://pypi.org/project/hunterx-reconhive/](https://pypi.org/project/hunterx-reconhive/)">     \<img src="[https://img.shields.io/pypi/v/hunterx-reconhive?style=for-the-badge&logo=pypi](https://img.shields.io/pypi/v/hunterx-reconhive?style=for-the-badge\&logo=pypi)" alt="PyPI Version">   \</a>   \<a href="[https://github.com/ReconHive/HunterX/blob/main/LICENSE](https://github.com/ReconHive/HunterX/blob/main/LICENSE)">     \<img src="[https://img.shields.io/github/license/ReconHive/HunterX?style=for-the-badge](https://img.shields.io/github/license/ReconHive/HunterX?style=for-the-badge)" alt="License">   \</a>   \<a href="[https://www.python.org/](https://www.python.org/)">     \<img src="[https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python">   \</a>   \<a href="[https://github.com/ReconHive/HunterX/stargazers](https://github.com/ReconHive/HunterX/stargazers)">     \<img src="[https://img.shields.io/github/stars/ReconHive/HunterX?style=for-the-badge&logo=github](https://img.shields.io/github/stars/ReconHive/HunterX?style=for-the-badge\&logo=github)" alt="GitHub Stars">   \</a>   \<a href="[https://github.com/ReconHive/HunterX/issues](https://github.com/ReconHive/HunterX/issues)">     \<img src="[https://img.shields.io/github/issues/ReconHive/HunterX?style=for-the-badge&logo=github](https://img.shields.io/github/issues/ReconHive/HunterX?style=for-the-badge\&logo=github)" alt="GitHub Issues">   \</a> \</p>

\<p align="center">   🇺🇸 English · 🇮🇷 \<a href="README_FA.md">فارسی\</a> \</p>

---

## Overview

HunterX is a modern, modular reconnaissance framework written entirely in Python, designed to streamline the information-gathering phase of security assessments.

Traditional reconnaissance workflows often involve running multiple independent tools, manually transferring their outputs, repeating previously completed operations, and managing scattered results.

HunterX takes a different approach.

It introduces a **shared, workspace-aware execution environment** where plugins can discover, store, retrieve, and reuse reconnaissance artifacts. Instead of treating every plugin as an isolated tool, HunterX coordinates them through a common workspace and an automatic dependency resolution system.

This allows reconnaissance tasks to build upon previously collected information, reduce redundant operations, and create more consistent assessment workflows.

Whether you are performing initial domain reconnaissance, analyzing web technologies, discovering endpoints, or examining exposed infrastructure, HunterX provides a unified environment for your workflow.

## Why HunterX?

Most reconnaissance tools focus on performing individual tasks.

HunterX focuses on connecting those tasks.

Consider a typical workflow:

1. Discover subdomains.
2. Resolve their DNS records.
3. Identify reachable HTTP services.
4. Crawl discovered websites.
5. Extract JavaScript files and parameters.
6. Continue analysis using previously collected results.

With independent tools, each step usually requires manual input and output management.

With HunterX, plugins communicate through a shared workspace. The framework can resolve required dependencies and make previously collected artifacts available to subsequent plugins.

**The result:** less repetitive work, more organized reconnaissance, and a workflow that can be extended as new capabilities are introduced.

## Core Features

| Feature                   | Description                                                                     |
| ------------------------- | ------------------------------------------------------------------------------- |
| Workspace-Aware Execution | Shared storage for reconnaissance artifacts across plugins.                     |
| Modular Architecture      | Independent plugins with clearly defined responsibilities.                      |
| Dependency Resolution     | Automatically identifies and executes required plugin dependencies.             |
| DNS Reconnaissance        | Collects DNS records and analyzes domain infrastructure.                        |
| Subdomain Enumeration     | Discovers subdomains through supported discovery sources.                       |
| HTTP Fingerprinting       | Probes web services and identifies relevant HTTP information.                   |
| Web Crawling              | Discovers pages, links, and additional website resources.                       |
| JavaScript Analysis       | Collects and analyzes JavaScript resources.                                     |
| Parameter Extraction      | Identifies parameters discovered during reconnaissance.                         |
| Directory Enumeration     | Discovers accessible paths and directories.                                     |
| Port Scanning             | Performs network service discovery.                                             |
| TLS Inspection            | Collects and analyzes TLS certificate information.                              |
| Takeover Detection        | Checks for potential subdomain takeover conditions.                             |
| GitHub Integration        | Connects reconnaissance workflows with GitHub-related resources.                |
| Plugin Extensibility      | Supports adding new reconnaissance capabilities through plugins.                |
| Rich CLI                  | Provides structured terminal output and an interactive command-line experience. |

## Architecture

HunterX is built around a central execution engine, a shared workspace, and a modular plugin system.

```text
                     User
                      |
                      v
                     CLI
                      |
                      v
               HunterX Core
                      |
                      v
            Dependency Resolution
                      |
                      v
                Plugin Engine
                      |
           +----------+----------+
           |          |          |
           v          v          v
          DNS        HTTP     Subdomains
           |          |          |
           +----------+----------+
                      |
                      v
               Shared Workspace
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
        Crawler   JavaScript   Parameters
          |           |           |
          +-----------+-----------+
                      |
                      v
              Additional Plugins
                      |
                      v
               Persistent Data
```

### 1. Core Engine

The core engine coordinates reconnaissance execution, plugin orchestration, and communication between framework components.

It provides the foundation for executing plugins through a consistent interface.

### 2. Plugin System

Each reconnaissance capability is implemented as a dedicated module or plugin.

This separation makes HunterX easier to maintain and extend without tightly coupling individual reconnaissance operations.

### 3. Dependency Resolution

Some plugins require information that is normally collected by other plugins.

For example, an HTTP probing workflow may benefit from previously discovered subdomains.

HunterX uses dependency resolution to identify the required operations and execute them in the appropriate order.

This reduces the need to manually coordinate every stage of reconnaissance.

### 4. Shared Workspace

The workspace is one of the central concepts behind HunterX.

Instead of passing files and command-line output between independent tools, plugins can work with artifacts stored in a shared environment.

For example:

```text
Target: example.com

Subdomain Plugin
       |
       v
Discovered Subdomains
       |
       v
Workspace Storage
       |
       +------> DNS Plugin
       |
       +------> HTTP Plugin
       |
       +------> Port Plugin
       |
       +------> Crawler Plugin
```

Previously collected information can be reused by other plugins without unnecessarily repeating the same discovery operations.

## Available Modules

HunterX currently includes the following reconnaissance capabilities:

| Module       | Purpose                                   |
| ------------ | ----------------------------------------- |
| `dns`        | DNS record discovery and analysis         |
| `subdomain`  | Subdomain enumeration                     |
| `http`       | HTTP service discovery and fingerprinting |
| `crawler`    | Website crawling and resource discovery   |
| `javascript` | JavaScript resource analysis              |
| `params`     | Parameter discovery and extraction        |
| `directory`  | Directory and path enumeration            |
| `ports`      | Port and service discovery                |
| `tls`        | TLS certificate inspection                |
| `takeover`   | Potential subdomain takeover detection    |
| `patchdiff`  | Patch and code-difference analysis        |
| `github`     | GitHub integration                        |

The framework is designed to support additional modules as its plugin ecosystem evolves.

## Installation

### Requirements

- Python 3.11 or newer
- pip or uv
- Internet connectivity for operations that require external services

### Install with pip

```bash
pip install hunterx-reconhive
```

### Install with uv

```bash
uv tool install hunterx-reconhive
```

### Verify Installation

```bash
hunterx --version
```

Display available commands:

```bash
hunterx --help
```

## Quick Start

### Run a Complete Reconnaissance Scan

Start with a target domain:

```bash
hunterx scan example.com
```

HunterX executes the configured reconnaissance workflow and coordinates the required plugins.

### Select Specific Plugins

You can limit execution to selected plugins:

```bash
hunterx scan example.com -p dns,http,crawler
```

For example, to focus on DNS and web infrastructure:

```bash
hunterx scan example.com -p dns,subdomain,http
```

### Run a Focused Web Reconnaissance Workflow

```bash
hunterx scan example.com -p http,crawler,javascript,params
```

This workflow focuses on discovering web services, crawling accessible resources, and collecting JavaScript and parameter-related information.

### Generate an Output File

```bash
hunterx scan example.com -o report.json
```

The output option allows you to specify a destination for scan results.

## CLI Reference

HunterX provides a command-line interface designed to make reconnaissance workflows easy to execute and manage.

### Global Help

```bash
hunterx --help
```

Displays the available commands and global options.

### Version

```bash
hunterx --version
```

Displays the installed HunterX version.

### Scan Help

```bash
hunterx scan --help
```

Displays scan-specific options and usage information.

### Scan Options

| Option | Description                            |
| ------ | -------------------------------------- |
| `-p`   | Select specific plugins for execution. |
| `-o`   | Specify an output destination.         |

For the complete and up-to-date list of supported options, run:

```bash
hunterx scan --help
```

## Example Workflows

The following examples demonstrate how HunterX can be used in different reconnaissance scenarios.

### Workflow 1: Initial Domain Reconnaissance

```bash
hunterx scan example.com -p subdomain,dns,http
```

Focus:

- Discover subdomains.
- Collect DNS information.
- Identify reachable web services.

### Workflow 2: Web Application Reconnaissance

```bash
hunterx scan example.com -p http,crawler,javascript,params
```

Focus:

- Identify HTTP services.
- Discover website resources.
- Collect JavaScript files.
- Extract discovered parameters.

### Workflow 3: Infrastructure Reconnaissance

```bash
hunterx scan example.com -p dns,subdomain,ports,tls
```

Focus:

- Discover domain infrastructure.
- Identify network services.
- Inspect TLS certificates.

### Workflow 4: Broader Reconnaissance

```bash
hunterx scan example.com
```

Run the framework's complete configured workflow, allowing its orchestration and dependency resolution mechanisms to coordinate the available plugins.

> Note: Actual execution behavior depends on the installed version, plugin configuration, and available dependencies.

## Workspace Management

HunterX maintains workspace data separately for individual targets.

A typical workspace layout may look like this:

```text
.hunterx/
├── example.com/
├── github.com/
├── google.com/
└── target.com/
```

This organization helps keep reconnaissance data associated with its corresponding target.

The workspace concept enables:

- Persistent storage of collected artifacts.
- Reuse of previously discovered information.
- Reduced redundant reconnaissance operations.
- Better separation between targets.
- Improved coordination between plugins.

Instead of rebuilding the entire reconnaissance context every time, HunterX can use information already available in the target's workspace.

## GitHub Integration

HunterX also includes GitHub integration as part of its extensible reconnaissance ecosystem.

This capability connects the framework with GitHub-related resources and extends its reconnaissance workflow beyond traditional DNS and web discovery.

GitHub integration is designed to complement the framework's existing workspace-oriented architecture.

For supported usage and available options, consult the relevant CLI help and documentation.

## PatchDiff

PatchDiff is a dedicated module for analyzing code changes and patches.

Patch analysis can be useful during security research because code changes sometimes reveal important implementation details, security checks, and potential regression areas.

By examining differences between code versions, security researchers can investigate how vulnerabilities are addressed and identify related areas that may require further review.

PatchDiff extends HunterX beyond conventional asset discovery and provides a foundation for more code-oriented security analysis.

## Extending HunterX

HunterX is designed with extensibility in mind.

Its modular architecture allows new reconnaissance capabilities to be introduced without redesigning the entire framework.

A new plugin can be developed around a specific task and integrated into the framework's execution model.

Potential extensions include:

- Additional passive subdomain discovery sources.
- New DNS analysis capabilities.
- More web fingerprinting techniques.
- Additional crawling engines.
- New JavaScript analysis methods.
- Expanded infrastructure discovery.
- Integrations with external security services.

The goal is to provide a framework that can evolve alongside modern reconnaissance techniques and security research requirements.

## Project Structure

A simplified overview of the current project structure:

```text
HunterX/
│
├── assets/
│   └── images/
│
├── hunterx/
│   │
│   ├── cli/
│   │
│   ├── core/
│   │   ├── cache/
│   │   ├── events/
│   │   ├── hooks/
│   │   ├── metrics/
│   │   ├── output/
│   │   ├── progress/
│   │   └── workspace/
│   │
│   ├── modules/
│   │   ├── crawler/
│   │   ├── directory/
│   │   ├── dns/
│   │   ├── http/
│   │   ├── javascript/
│   │   ├── params/
│   │   ├── patchdiff/
│   │   ├── ports/
│   │   ├── subdomain/
│   │   ├── takeover/
│   │   └── tls/
│   │
│   ├── plugins/
│   │   ├── crawler/
│   │   ├── directory/
│   │   ├── dns/
│   │   ├── http/
│   │   ├── javascript/
│   │   ├── params/
│   │   ├── patchdiff/
│   │   ├── ports/
│   │   ├── subdomain/
│   │   ├── takeover/
│   │   └── tls/
│   │
│   └── utils/
│
├── tests/
├── wordlists/
├── pyproject.toml
└── README.md
```

## Documentation

For additional information, examples, and usage guidance, visit the project Wiki.

Documentation topics include:

- Installation and setup
- Getting started
- CLI reference
- Plugin architecture
- Workspace management
- Dependency resolution
- Reconnaissance workflows
- Architecture and development
- Troubleshooting and FAQ

**Documentation:** [HunterX Wiki](https://github.com/ReconHive/HunterX/wiki)

## Contributing

Contributions, suggestions, and improvements are welcome.

You can contribute by:

- Reporting bugs.
- Suggesting new features.
- Improving existing plugins.
- Developing new reconnaissance modules.
- Improving documentation.
- Submitting pull requests.

Before submitting a contribution, please review the existing project structure and follow the established development conventions.

**Issues:** [GitHub Issues](https://github.com/ReconHive/HunterX/issues)

**Repository:** [ReconHive/HunterX](https://github.com/ReconHive/HunterX)

## Roadmap

HunterX is an evolving project.

Future development may focus on:

- Expanding the plugin ecosystem.
- Improving workspace intelligence.
- Enhancing dependency resolution.
- Adding more reconnaissance sources.
- Improving execution performance.
- Extending integrations with external security platforms.
- Improving the developer experience.

The long-term goal is to build a unified reconnaissance environment where independent security capabilities work together through a shared execution and data model.

## License

HunterX is released under the **MIT License**.

See the [LICENSE](LICENSE) file for details.

## Disclaimer

HunterX is intended for authorized security assessments, penetration testing, bug bounty programs, and educational security research.

Users are responsible for ensuring that their activities comply with applicable laws, regulations, and the authorization requirements of the systems they assess.

The developers and contributors assume no responsibility for unauthorized use, misuse, or damage caused by this software.

---

\<p align="center">
&#x20; \<strong>HunterX\</strong>
\</p>

\<p align="center">
&#x20; Discover once. Store everything. Reuse everywhere.
\</p>

\<p align="center">
&#x20; Built for the security research community.
\</p>
