# alfred-linear-search

An [Alfred](https://www.alfredapp.com/) workflow to search [Linear](https://linear.app/) issues directly from your launcher. Search by title or description across all teams, or scope your search to a specific team.

## What it does

- `lin deploy` — search all issues containing "deploy" in the title or description
- `lin PLAT deploy` — search issues in the PLAT team containing "deploy"
- `lin PLAT` — show recent issues in the PLAT team
- Press **Enter** on any result to open the issue in your browser

Results show the issue identifier and title, with the current state (e.g. In Progress, Todo, Done) as the subtitle.

## Quick Install

1. Download `linear-search.alfredworkflow` from this repo
2. Double-click it to install into Alfred
3. Add your Linear API key in the workflow's Environment Variables (see [Setup](#setup) below)

## How it works

The workflow is a Python 3 Script Filter that calls Linear's GraphQL API using your personal API key. No OAuth, no redirect URIs — just a key stored in Alfred's workflow environment variables. The script uses only Python's standard library, so there's nothing to install.

Team detection works by checking if the first word of your query is all uppercase letters (e.g. `PLAT`, `ENG`, `OPS`). If it matches, it's used as a team key filter. Everything after it is treated as a text search.

## Requirements

- [Alfred](https://www.alfredapp.com/) with a [Powerpack](https://www.alfredapp.com/powerpack/) license
- Python 3 (ships with macOS)
- A Linear account with API access

## Setup

### 1. Get a Linear API key

In Linear, go to **Settings → API → Personal API keys** and create a new key. Copy it — you won't see it again.

### 2. Create a blank Alfred workflow

1. Open Alfred Preferences → **Workflows**
2. Click **+** at the bottom left → **Blank Workflow**
3. Give it a name like "Linear Search"

### 3. Add a Script Filter

Right-click the canvas → **Inputs → Script Filter** and configure it:

| Field             | Value                                    |
| ----------------- | ---------------------------------------- |
| Keyword           | `lin`                                    |
| Argument          | Required                                 |
| Language          | `/usr/bin/python3`                       |
| Script            | Paste the contents of `linear_search.py` |
| Placeholder Title | `Search Linear Issues`                   |

Uncheck **Alfred filters results**.

### 4. Add your API key

Click the **[x]** environment variables icon (top right of the workflow canvas) and add:

| Variable         | Value                      | Export         |
| ---------------- | -------------------------- | -------------- |
| `LINEAR_API_KEY` | `lin_api_xxxxxxxxxxxxxxxx` | Don't Export ✓ |

Make sure to check **Don't Export** so the key is never included if you share the workflow file.

### 5. Add an Open URL action

Right-click the canvas → **Actions → Open URL**

Set the URL field to `{query}` and uncheck both encoding options (the URL comes pre-formed from the script).

### 6. Connect the nodes

Draw a connection from the Script Filter output to the Open URL action.

## Usage examples

```
lin auth bug           search all teams for "auth bug"
lin ENG timeout        search ENG team for "timeout"
lin PLAT               show recent PLAT issues
lin k8s memory leak    search for "k8s memory leak" across all teams
```

## Security

Your API key is stored in Alfred's workflow environment variables, which live in `info.plist` inside the workflow folder. This file is local to your machine. The **Don't Export** flag ensures it's stripped if you ever export the `.alfredworkflow` file.

If you manage your dotfiles with chezmoi and want to back up the workflow, consider encrypting `info.plist` with [git-crypt](https://github.com/AGWA/git-crypt) before committing it.

## License

MIT
