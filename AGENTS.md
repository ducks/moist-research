# Working on Moist Research

Keep this a research archive for real experiments under a fictional institutional identity. Adopt the tone of a technician recording a short observation. Leave the joke in the question or finding. Verify claims against the project documentation. Label intentions and uncertainty explicitly. Never invent a result, author, credential or release.

- Read README.md and docs/content.md. Use make experiment or make publication with NAME. Keep permanent IDs intact. Review the department, dates, availability and related records. Keep drafts private.
- config.toml controls site settings. Central definitions live in data/. Records live under content/. Tera components are under templates/. Use semantic links and preserve the no-script reading experience.
- Keep the dark default and warm paper option, heavy type, square edges, cobalt plates and restrained yellow. Preserve two deliberate headline lines, the blue question mark and aligned editorial rows. Follow docs/design.md.
- Save master drawings in assets/source/. Follow docs/illustrations.md and run make optimize. Inspect captions, alternate text and preview behavior. Keep remote assets out of production pages.
- Use nix develop, make setup and make dev. Run make check for every content or code change. For interface changes also run make lint, make test-browser, BROWSER=firefox make test-browser and make screenshots after npm ci. Inspect desktop and mobile captures alongside docs/homepage.png. Check keyboard focus, article measure, the hero, and the no-script archive before refreshing that reference.
- Do not edit public/, result/ or derived indexes. Stage new sources for Nix evaluation. Keep deployments, remote pushes and DNS changes separate from local development. Use git merge --no-ff for merges.
