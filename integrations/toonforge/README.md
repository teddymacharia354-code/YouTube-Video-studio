# ToonForge renderer compatibility

Visual Studio uses the existing ToonForge checkout described in [Directed production](../../docs/unified/performance.md). The separate ToonForge repository is not vendored here.

The accompanying patch carries the renderer fix from this production. It passes the export width and height to the optional two-pass frame reader so that its memory checks have the correct dimensions. The regular streaming path is unchanged.

From the ToonForge root, check whether the fix is present.

```bash
fix=../YouTube-Video-studio/integrations/toonforge/spool-dimensions.patch
git apply --reverse --check "$fix"
```

If the reverse check succeeds, the fix is already present. For an older matching checkout that still calls the two-argument reader, use `git apply --check "$fix" && git apply "$fix"`. If neither check succeeds, inspect the local version before adapting it.
