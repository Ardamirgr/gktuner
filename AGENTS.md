# Release history

- Use a new version number for subsequent releases; do not keep publishing new changes as 0.20.0. Reuse a version only if the user explicitly requests it for that release.
- Update `CHANGELOG.md` whenever the application version changes. Add a substantive entry for that exact version before building a release, newest first.
- Record pending work under Unreleased. Move completed changes into the new version entry when releasing; do not describe unfinished work as fixed.
- Preserve historical entries and distinguish confirmed changes from reconstructed early history. Do not invent release dates or unsupported feature claims.
- Match the existing changelog's concise Added/Changed/Fixed sections and user-facing bullet style. Keep practical limitations; avoid build narration, repeated feature summaries and detailed test transcripts.
- Release builds validate the current version entry and include the changelog in the installed app, portable package, release folder, and source archive.
