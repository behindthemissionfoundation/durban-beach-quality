# Old results only your computer can download

The Internet Archive (web.archive.org) refuses connections from our cloud machine, but not from a home computer.
`urls.txt` lists 59 archived copies of the city's results that we have not got yet. The biggest prize is 32 copies of
the city's weekly results sheet from April 2023 to August 2025, a period we otherwise have almost nothing for.

What to do (about 5 minutes of your time, the download takes about 10):

1. Download this folder (`tools/wayback`) from GitHub onto your computer.
2. Mac or Linux: open Terminal in the folder and run `sh fetch.sh`.
   Windows: open PowerShell in the folder and run `powershell -ExecutionPolicy Bypass -File fetch.ps1`.
3. Upload the `wayback_downloads.zip` it makes into the Claude chat.

The scripts only read public archive pages, one at a time with a pause between them. Running them twice is safe:
files already downloaded are skipped. Claude checks every file before it goes into the project.

## If the zip is too big to upload (limit 30 MB)

Put `split.sh` (Mac/Linux) or `split.ps1` (Windows) in the same folder as `wayback_downloads`, then run
`sh split.sh` or `powershell -ExecutionPolicy Bypass -File split.ps1`. It makes `wayback_part1.zip`,
`wayback_part2.zip` and so on, each under 25 MB. Upload all of them. Nothing is downloaded again.
