# ai-R — Red-Team / Bug Bounty & CVE Intelligence Kit

Autonomous red-team / bug-bounty agent workflow (`REDTEAM.txt`), stack playbooks (`playbooks/local.md`), engagement templates (`templates/engagement/`), and a lightweight **CVE Intelligence MCP server** (`CVE MCP/CVE MCP/cve_mcp_server.py`) designed for **Kali Linux** and GitHub-hosted portability.

## Quick Setup on Kali Linux

```bash
git clone https://github.com/kawpunt/ai-R.git
cd ai-R
```

### Run the CVE Intelligence MCP Server
No 9 GB git mirrors required. On first run, `cve_mcp_server.py` automatically seeds `data/cve_intelligence.sqlite3` from the compressed high-signal seed in `CVE MCP/CVE MCP/seed/` (or fetches it from GitHub if missing):

```bash
python3 "CVE MCP/CVE MCP/cve_mcp_server.py"
```

Configure your MCP client with:
- **Command**: `python3`
- **Args**: `["/path/to/ai-R/CVE MCP/CVE MCP/cve_mcp_server.py"]`

### Start an Engagement
```bash
cp -r templates/engagement ~/Desktop/target-name
cd ~/Desktop/target-name
# Fill scope.txt, then run:
./recon.sh example.com
```

## Structure
- `REDTEAM.txt`: Aegis (`[R]`) workflow — surface discovery, app/API mapping, CVE variant analysis, targeted fuzzing, primitive chaining, and verification.
- `playbooks/local.md`: Stack-to-action router, CVE root-cause variant checklist, chaining matrix, and fuzzing triage rules.
- `templates/engagement/`: Ready-to-copy engagement folder (`scope.txt`, `_state.md`, `surface.md`, `fuzz_and_chain_plan.md`, `recon.sh`, `findings/_TEMPLATE/`).
- `CVE MCP/CVE MCP/`: Dependency-free Python stdio MCP server (`cve_search`, `cve_get`, `cve_sync`, `cve_stats`) + compressed high-signal seed.
