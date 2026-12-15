# Torres v3 New Tech

New Tech keeps the original v3 neural weights and adds parallel search, AVX2 evaluation, pawn correction history, ProbCut and adaptive time management. The tested engine reports its internal build number **4.2** over UCI. In the app, select **Torres v3 New Tech**. The original **Torres v3** remains available separately.

## Play on Windows

1. Download and extract [Torres-v3-New-Tech-Windows.zip](https://github.com/onufry444/torres-app/releases/download/v3-new-tech/Torres-v3-New-Tech-Windows.zip). The included x64 engine was compiled for the test CPU with AVX2. If your CPU is incompatible, build the [native engine](https://github.com/onufry444/torres-engine/tree/v3-new-tech) locally.
2. Install Python 3.11 or newer with the Windows Python launcher. Open PowerShell in the extracted folder and run the following commands once.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Double-click **Play Torres.bat**. Choose **New game → Torres v3 New Tech → Windows · UCI** and set **Threads** from 1 to 8. You can also set maximum depth and choose hybrid or classic evaluation. The native visualization shows the best lines reported at each depth.

For offline single-thread play, open **torres-app.html** directly. No Python installation is needed for this mode.

## Why the Windows helper is needed

Opening `torres-app.html` runs the embedded single-threaded WebAssembly engine. The browser sandbox prevents a local HTML page from starting a Windows executable directly. This particular WebAssembly build has no shared-memory worker pool. Browsers can support parallel WebAssembly with a different build and server configuration.

`Play Torres.bat` starts a small Python server on the loopback interface (127.0.0.1). The browser sends positions and settings to that server. It launches the native Torres executable and passes the thread count through UCI. The engine does the search on your CPU. Keep the console open while playing. A desktop UCI chess GUI can launch the executable directly without the helper.

## Choosing a thread count

Start with **2 threads**. Try 4 or 8 if you have spare CPU cores. The setting applies to each player separately. Lazy SMP workers search variations in parallel and share a transposition table. They can repeat work, compete for memory bandwidth and spend time coordinating access to the table. Extra threads can also reduce CPU boost speed. More threads do not guarantee stronger play.

Over 240 ultra-fast games against Stockfish 19, 8 threads scored best overall (73.3%), just ahead of 4 (72.5%). Against the 2900 setting, 4 threads scored 57.5% and 8 scored 52.5%. That gap is one point in 20 games. The sample is too small to establish which configuration is stronger. Stockfish settings are not a measured Elo rating for Torres.

[Full results and method](https://github.com/onufry444/torres-engine/blob/v3-new-tech/benchmark/RESULTS.md) · [240 games in PGN](https://github.com/onufry444/torres-engine/blob/v3-new-tech/benchmark/games.pgn)

## Source and credits

The Windows package includes the engine executable next to the launcher. For a source checkout, put [Torres-4.2-AVX2.exe](https://github.com/onufry444/torres-engine/releases/download/v3-new-tech/Torres-4.2-AVX2.exe) in the same directory as `torres_gui.py`. The app source is embedded in the HTML.

The app includes [Stockfish.js 19 lite single-thread](https://github.com/nmrugg/stockfish.js) by Chess.com and the Stockfish developers, chess.js 0.10.3, chess pieces by Cburnett via python-chess and IBM Plex fonts. See [GNU GPL v3](COPYING) and the [Torres engine source](https://github.com/onufry444/torres-engine/tree/v3-new-tech).
