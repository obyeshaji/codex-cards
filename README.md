<p align="center">
  <img src="assets/banner.gif" width="100%" alt="Codex Cards: animated Discord art for Codex">
</p>

<p align="center">
  <b>A little cloud that acts out what Codex is doing, live on your Discord profile.</b>
</p>

<p align="center">
  <a href="https://github.com/obyeshaji/codex-cards/actions/workflows/test.yml"><img src="https://github.com/obyeshaji/codex-cards/actions/workflows/test.yml/badge.svg?branch=main" alt="Test status"></a>
  <a href="#gallery"><img src="https://img.shields.io/badge/animations-24-5c84fa?style=flat-square" alt="24 animations"></a>
  <a href="#install"><img src="https://img.shields.io/badge/runs%20on-macOS%20%7C%20Windows%20%7C%20Linux-4cb8b0?style=flat-square" alt="Runs on macOS, Windows and Linux"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-68c46c?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <img src="assets/card.gif" width="720" alt="The Discord card changing scene as Codex switches between tasks">
</p>

Codex edits a file and the cloud starts building. Codex searches the web and it sets sail. The text and the animation always change together.

## Gallery

### Editing code

<table>
  <tr>
    <td align="center"><img src="gifs/typing.gif" width="112" alt="Codex: Typing away"><br><sub><b>Typing away</b></sub></td>
    <td align="center"><img src="gifs/building.gif" width="112" alt="Codex: Building"><br><sub><b>Building</b></sub></td>
    <td align="center"><img src="gifs/welding.gif" width="112" alt="Codex: Welding code"><br><sub><b>Welding code</b></sub></td>
    <td align="center"><img src="gifs/gardening.gif" width="112" alt="Codex: Growing code"><br><sub><b>Growing code</b></sub></td>
  </tr>
</table>

### Running commands

<table>
  <tr>
    <td align="center"><img src="gifs/treadmill.gif" width="112" alt="Codex: Running commands"><br><sub><b>Running commands</b></sub></td>
    <td align="center"><img src="gifs/controls.gif" width="112" alt="Codex: At the controls"><br><sub><b>At the controls</b></sub></td>
    <td align="center"><img src="gifs/spinning.gif" width="112" alt="Codex: Spinning things up"><br><sub><b>Spinning things up</b></sub></td>
    <td align="center"><img src="gifs/testing.gif" width="112" alt="Codex: Checking the list"><br><sub><b>Checking the list</b></sub></td>
  </tr>
</table>

### Reading, searching and browsing

<table>
  <tr>
    <td align="center"><img src="gifs/reading.gif" width="112" alt="Codex: Reading up"><br><sub><b>Reading up</b></sub></td>
    <td align="center"><img src="gifs/exploring.gif" width="112" alt="Codex: Exploring"><br><sub><b>Exploring</b></sub></td>
    <td align="center"><img src="gifs/sleuthing.gif" width="112" alt="Codex: On the case"><br><sub><b>On the case</b></sub></td>
  </tr>
</table>

### On the web and with help

<table>
  <tr>
    <td align="center"><img src="gifs/surfing.gif" width="112" alt="Codex: Surfing the web"><br><sub><b>Surfing the web</b></sub></td>
    <td align="center"><img src="gifs/sailing.gif" width="112" alt="Codex: Sailing the web"><br><sub><b>Sailing the web</b></sub></td>
    <td align="center"><img src="gifs/conducting.gif" width="112" alt="Codex: Leading the team"><br><sub><b>Leading the team</b></sub></td>
    <td align="center"><img src="gifs/painting.gif" width="112" alt="Codex: Painting"><br><sub><b>Painting</b></sub></td>
  </tr>
</table>

### Thinking

<table>
  <tr>
    <td align="center"><img src="gifs/pondering.gif" width="112" alt="Codex: Pondering"><br><sub><b>Pondering</b></sub></td>
    <td align="center"><img src="gifs/brainstorming.gif" width="112" alt="Codex: Brainstorming"><br><sub><b>Brainstorming</b></sub></td>
    <td align="center"><img src="gifs/stargazing.gif" width="112" alt="Codex: Stargazing"><br><sub><b>Stargazing</b></sub></td>
  </tr>
</table>

### Everything in between

<table>
  <tr>
    <td align="center"><img src="gifs/tinkering.gif" width="112" alt="Codex: Tinkering"><br><sub><b>Tinkering</b></sub></td>
    <td align="center"><img src="gifs/juggling.gif" width="112" alt="Codex: Juggling tools"><br><sub><b>Juggling tools</b></sub></td>
    <td align="center"><img src="gifs/packing.gif" width="112" alt="Codex: Packing it down"><br><sub><b>Packing it down</b></sub></td>
  </tr>
</table>

### Milestones and breaks

<table>
  <tr>
    <td align="center"><img src="gifs/waiting.gif" width="112" alt="Codex: Has a question"><br><sub><b>Has a question</b></sub></td>
    <td align="center"><img src="gifs/shipping.gif" width="112" alt="Codex: Special delivery"><br><sub><b>Special delivery</b></sub></td>
    <td align="center"><img src="gifs/napping.gif" width="112" alt="Codex: Napping"><br><sub><b>Napping</b></sub></td>
  </tr>
</table>

## Install

You need Node 18 or newer, Git, Codex, and the Discord desktop app.

**1. Make a free Discord application.** This is what gives the card its name.

Open the [Discord developer page](https://discord.com/developers/applications), choose **New Application**, name it `Codex`, and copy its **Application ID**. You don't need a bot or a token.

**2. Install.** Put your ID in place of the example.

```bash
git clone https://github.com/obyeshaji/codex-cards.git
node codex-cards install --app-id 123456789012345678
```

That's it. Use Codex with Discord open, and the card shows up. It starts again by itself every time you log in.

| Command | What it does |
|---|---|
| `node codex-cards status` | Checks every part and tells you how to fix what's broken |
| `node codex-cards uninstall` | Removes it completely |

Run these from the folder you cloned into. Add `--no-autostart` to `install` if you don't want a login item. To update, run `git -C codex-cards pull` and then `node codex-cards install` again. It remembers your ID.

### What it works with

| | Supported |
|---|---|
| Systems | macOS, Windows and Linux. Every change is installed and tested on all three. |
| Codex | Anything that saves sessions on your computer in `~/.codex`, such as the desktop app and the CLI. Cloud tasks don't. |
| Discord | The desktop app. Discord in a browser can't receive the card. |

WSL and Discord installed through Flatpak or Snap haven't been tested. If you try one, please open an issue and say how it went.

### Just want the GIFs?

**[Download all 24 as a ZIP](https://github.com/obyeshaji/codex-cards/releases/download/v1.0.0/codex-gifs.zip)**, or click any animation in the [gallery](#gallery) to open it. Each one is 480 x 480 with a transparent background.

To use one by link, right-click its name and copy the address:

[brainstorming](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/brainstorming.gif) · [building](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/building.gif) · [conducting](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/conducting.gif) · [controls](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/controls.gif) · [exploring](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/exploring.gif) · [gardening](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/gardening.gif) · [juggling](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/juggling.gif) · [napping](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/napping.gif) · [packing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/packing.gif) · [painting](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/painting.gif) · [pondering](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/pondering.gif) · [reading](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/reading.gif) · [sailing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/sailing.gif) · [shipping](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/shipping.gif) · [sleuthing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/sleuthing.gif) · [spinning](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/spinning.gif) · [stargazing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/stargazing.gif) · [surfing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/surfing.gif) · [testing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/testing.gif) · [tinkering](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/tinkering.gif) · [treadmill](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/treadmill.gif) · [typing](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/typing.gif) · [waiting](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/waiting.gif) · [welding](https://cdn.jsdelivr.net/gh/obyeshaji/codex-cards@v1.0.0/gifs/welding.gif)

## How it works

```mermaid
flowchart LR
    A[Codex] -->|session logs| B[codex-cards]
    B -->|matching text and GIF| C[Discord card]
```

Codex already keeps a log of each session on your computer. codex-cards checks it every two seconds, works out the kind of activity, and sends Discord a matching scene. It doesn't change any Codex settings, and it has no dependencies.

Each scene stays up for at least 12 seconds. The card naps when Codex is idle and goes away after 30 minutes.

## Privacy

Discord gets the scene, the model name, how long the session has run, and how many tokens and tool calls you've used today. That's all. Messages, commands, file names and project names never leave your computer.

To tell what a command was for, codex-cards checks its text on your computer and then throws it away. Discord loads the images from jsDelivr.

## Troubleshooting

Start with `node codex-cards status`.

- **Nothing shows on Discord.** Open the desktop app and turn on activity sharing under Activity Privacy in Discord's settings.
- **Two cards show, or a plain one with a question mark.** Discord is detecting the app by itself. Turn off detection for it under Registered Games in Discord's settings.
- **The card has the wrong name.** Rename your application on the Discord developer page.
- **It stopped after a Node update.** Run the install command again.

## Make your own

Every scene is a short Python function that draws on a 48 x 48 grid.

```bash
pip install pillow
python3 src/draw.py            # draw every scene
python3 src/draw.py building   # draw one
npm test                       # check the card and every image
```

To add one, write a function in [`src/draw.py`](src/draw.py), add it to `SCENES`, then pair it with some text in [`src/card.mjs`](src/card.mjs).

| Path | What it is |
|---|---|
| [`gifs/`](gifs) | The 24 animations |
| [`src/draw.py`](src/draw.py) | Draws the animations |
| [`src/codex.mjs`](src/codex.mjs) | Works out what Codex is doing |
| [`src/card.mjs`](src/card.mjs) | Picks the scene and keeps the card up to date |
| [`src/discord.mjs`](src/discord.mjs) | Talks to Discord |
| [`src/cli.mjs`](src/cli.mjs) | The install, status and uninstall commands |

Using Claude Code instead? See [Clawd Cards](https://github.com/obyeshaji/clawd-cards).

## Credits and license

The code and drawings are under the [MIT license](LICENSE).

This is unofficial fan art, drawn from scratch and inspired by the Codex companion in OpenAI's app. Codex belongs to OpenAI, and this project is not affiliated with or endorsed by OpenAI or Discord. The MIT license does not cover their names, characters or trademarks.
