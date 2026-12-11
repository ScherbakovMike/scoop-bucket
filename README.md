# Scoop bucket for clai-reopen

[clai-reopen](https://github.com/ScherbakovMike/clai-reopen) reopens the Claude Code, Codex and
Antigravity CLI sessions that were open before a restart.

```powershell
scoop bucket add clai-reopen https://github.com/ScherbakovMike/scoop-bucket
scoop install clai-reopen/clai-reopen
```

Update with `scoop update clai-reopen`. Quit clai-reopen from its tray icon first if Scoop says it is
still running. `scoop uninstall clai-reopen` also turns off its startup at sign-in.

The manifest follows the project's releases by itself: a workflow checks every six hours and takes
the new version's checksums from the release.
