SPARMVET-VIZ runs on your own computer. Nothing is installed and you need no administrator rights. The app is reached in your web browser, at an address that only your computer can open (`http://127.0.0.1:8000`). Your data never leaves your computer.

You can start it in two ways. Use way A unless you have a reason not to.

## Way A: the zip with everything in it (no internet needed)

1. **Download** the zip for your system (`sparmvet-demo-...-windows.zip` or `...-linux.zip`) from the link you were given. It is a large file (about 350 MB).
2. **Unzip it into a short folder**, for example `C:\sparmvet`. On Windows, right-click the zip and choose **Extract All**, and give a short folder: a very long folder name makes Windows refuse some files. Do not start the app from inside the zip. On Linux: `unzip sparmvet-demo-*-linux.zip`.
3. **Start it**: double-click `start.bat` (Windows), or run `./start.sh` in a terminal (Linux). A black window opens and, after up to a minute, your browser opens on the app. If the browser does not open, type `http://127.0.0.1:8000` into it. The address is also written in the black window; if port 8000 is busy, the app takes the next free one and says so.

**Windows may warn you** ("Windows protected your PC", from SmartScreen) because the program is not signed. Click **More info**, then **Run anyway**. To avoid the warning, right-click the zip before unzipping, choose **Properties**, tick **Unblock**, and press OK. If your company blocks programs that are not signed, the app cannot start on that computer: ask your IT department, or use a computer where you may run your own programs.

## Way B: with uv (a small download; internet needed the first time)

[uv](https://docs.astral.sh/uv/) is a tool that fetches the right Python and the libraries by itself. It installs in your own user folder and needs no administrator rights.

1. **Install uv** (once). Windows: open PowerShell and run `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`. Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`. Close the window afterwards.
2. **Download and unzip** the small zip `sparmvet-demo-...-source.zip` (about 7 MB) into a short folder, as in way A.
3. **Start it**: double-click `start-uv.bat` (Windows) or run `./start-uv.sh` (Linux). The first start downloads Python and the libraries (a few hundred MB) and takes a few minutes; the next starts do not need the internet. Behind a company proxy the download can fail: set the `HTTPS_PROXY` variable as your IT department says, or use way A.

## Where your files are

Everything the app keeps is inside the folder you unzipped, so you can see it and back it up:

- `my_data` holds your sessions, the data you upload, the audit logs and the exports you made.
- `recipes` holds the data analysis recipes the app offers. The black window shows both full paths when the app starts.
- Exports you download with the browser go where your browser puts downloads.

**To keep the files somewhere else**, open `sparmvet_settings.yaml` (in the same folder) with a text editor such as Notepad, change the line `user_data:` to the full path of the folder you want (write the path with forward slashes and in quotes, for example `"D:/my SPARMVET files/"`; a space in the name is fine; `"~/sparmvet_files/"` means a folder in your home folder), save, and start the app again. The app creates that folder if it is not there yet, and says in the black window if it cannot write in it. Move the old `my_data` folder into the new place first if you want to keep your earlier work.

The recipes need one more step, and only if you want them elsewhere: create the new recipes folder yourself, **copy everything that is in the old `recipes` folder into it** (the app refuses to start with an empty recipes folder), then change the line `data_analysis_recipes:` to its path. The file has examples.

## Stopping and starting again

Close the black window (or press Ctrl+C in it). The app stops. Start it again the same way; your sessions are still there.

## Updating without losing your files

1. Unzip the new version into a **new** folder (not over the old one).
2. Copy the folder `my_data` from the old folder into the new one. If you added recipes of your own, copy them from the old `recipes` folder too, and copy `sparmvet_settings.yaml` if you changed it.
3. Start the new version. A session made with another version of the app, of Python libraries or of the plotting library can be refused with a plain message that says why; the sessions made with the same version open as before.

## If it does not start

- The black window shows the reason in plain words; read its last lines.
- "Cannot write in ...": the folder is protected; choose another folder in `sparmvet_settings.yaml`.
- A very slow first start is normal (up to a minute): the app builds everything it needs.
- The documentation is part of the app: use the "Full Documentation" link in the app, or open `docs/_site/index.html` in your browser.
