# Torres App 2.0

Play chess against Torres, watch two engines compete, or continue a game from a position you choose. The board and live move tree are still in the same place.

[Download for Windows](https://github.com/onufry444/torres-app/releases/download/v2.0.0/Torres-App-2.0-Windows.zip) · [Download the offline HTML](https://github.com/onufry444/torres-app/releases/download/v2.0.0/torres-app.html)

![Torres considers its next move against Stockfish. The white path shows its preferred line.](screenshots/tree.png)

## What changed?

- **Bring your own opponent.** Add a chess engine from your PC and change its settings for either player.
- **Start from a position you care about.** Pick one of 12 openings, paste a position (FEN), or load a game (PGN). Pause, undo a move, or play on from an earlier turn.
- **Follow both players.** See their latest plans side by side and draw up to three predicted moves on the board. The heatmap shows which squares each side attacks or defends.
- **Run a match.** Play up to 1,000 games with colors swapped after each game. Check wins, draws and losses, then download one game or the whole series. The Elo difference is only an estimate.
- **Make the board yours.** Change the colors, pieces, sounds and animation speed in **Tools**. Use **Focus** to hide the extra panels. Press Escape to return.

## Start playing

**Browser only** — Download and open `torres-app.html`. Torres and Stockfish are built in. You can play offline without installing Python. This version runs Torres on one thread.

**Windows with more engines** — Download and extract the Windows ZIP above. It includes Torres v3 New Tech for compatible x64 processors with AVX2. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) with Tk and the Python launcher. Open PowerShell in the extracted folder and run these two commands once.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Double-click **Play Torres 2.bat**. Keep the console open while playing. The browser cannot start a Windows program directly, so the launcher connects the board to engines running on your PC. For Torres v3 New Tech, select **Windows · UCI** and try two threads first. More threads can repeat work and do not always improve play.

## Add an engine

Close the local server with Ctrl+C. Run **Add engines.bat**, enter the numbers you want, then start **Play Torres 2.bat** again. The optional installer downloads programs from their official GitHub releases, checks each file against a saved SHA-256 hash and runs it to read its settings. Only choose programs you trust.

The eight choices are Stockfish 19 Native, Leela Chess Zero, Berserk, Caissa, Obsidian, PlentyChess, Reckless and RubiChess. Leela uses DirectML and needs a compatible Windows graphics setup. The other downloads include builds for modern x64 CPUs.

Already have an engine? Open **New game → Local engines → Add trusted .exe** and select it in its original folder. Select the engine under a player, then expand **UCI options**. UCI is how the app talks to a chess engine.

![New game with the optional engines installed and Torres matched against Leela](screenshots/engines.png)

## Explore a game

| Heatmap | 3D ring |
| --- | --- |
| ![Teal and orange squares show which side has more attacks.](screenshots/heatmap.png) | ![The ring shows activity in the Torres network.](screenshots/ring.png) |

The heatmap counts attacks and defences without checking for pins. The browser tree shows a sample of positions Torres searched. For Windows engines, the tree follows the lines the engine reports.

![Game tools with board settings and predicted moves](screenshots/tools.png)

## Your files

Settings and match history stay in the current browser and local address. Save important games as PGN before clearing browser data. The local engine list lives in `library.json`. Compatible Torres HTML builds placed in `versions/` are detected when you open **New game**.

## Source and credits

The HTML contains the browser interface. For a source checkout, put [the native Torres executable](https://github.com/onufry444/torres-engine/releases/download/v3-new-tech/Torres-4.2-AVX2.exe) next to `torres_gui.py`. Its internal build number is 4.2. [Torres v3 New Tech source](https://github.com/onufry444/torres-engine/tree/v3-new-tech).

Includes [Stockfish.js 19 lite single-thread](https://github.com/nmrugg/stockfish.js) by Chess.com and the Stockfish developers, chess.js 0.10.3, Cburnett pieces via python-chess and IBM Plex fonts. See [GNU GPL v3](COPYING) and the credits under **New game**. Optional engines are downloaded separately from their respective projects.
