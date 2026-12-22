# Put the NoSwim source on GitHub

Start with a private repository. Keep the extracted game data, compiled mod, saves and ZIPs outside Git. Use the source folder containing `README.md`, `sourcekit.py`, `.gitignore`, `SandyFix` and the other source directories.

## GitHub Desktop

1. Extract the source ZIP to a clean folder. Keep a separate copy of the playable mod.
2. On GitHub, choose **New repository**. Name it `mh3u-mhgu-port`, select **Private** and leave the README, license and .gitignore options unchecked. Choose **Create repository**.
3. In GitHub Desktop, choose **File → Clone repository**, select the empty repository and clone it into a new folder.
4. Copy the **contents** of the extracted source folder into the clone, including `.gitignore`. On macOS, Command + Shift + period toggles hidden files in Finder. Check that the README sits at the top of the clone.
5. In **Changes**, review the files. If game archives, `romfs`, `exefs`, saves, credentials or download links appear, stop and remove them from the selection. Keep the original license and attribution files.
6. Set the summary to **Import NoSwim source through Sandy Hunts V2**, choose **Commit to main**, then **Publish branch** or **Push origin**, whichever Desktop offers.
7. Choose **Repository → View on GitHub**. Check the private badge, README, `SandyFix` and `Subspecies`.

## Command line alternative

Create an empty private repository as in step 2. Open a terminal in the extracted source folder. Replace YOUR-USERNAME with your GitHub account name. Run one line at a time.

```sh
git init -b main
git add .
git status --short
git diff --cached --stat
```

Review the staged files before continuing. To unstage a directory and leave it on disk, use `git rm -r --cached -- DIRECTORY`. Add an ignore rule before staging again. Once the selection is correct, run the following.

```sh
git commit -m "Import NoSwim source through Sandy Hunts V2"
git remote add origin https://github.com/YOUR-USERNAME/mh3u-mhgu-port.git
git push -u origin main
```

Use Git's normal browser sign-in when prompted. Never put a token in the repository URL or in a source file. If you already have a repository with commits, clone it first and copy the project into a new branch. Avoid force pushing.

## Future changes

Create a branch for each change, test it locally and review the diff before committing. `SHA256SUMS` records the handoff snapshot, so its check will report files you edit. The release comparison and rebuild tests have separate commands in the README. If you later make the repository public, review the included third-party terms, game-derived metadata and distribution permissions first.
