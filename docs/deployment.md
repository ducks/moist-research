# Static distribution

## Build

Run make check and make release. The archive artifacts/moist-research.tar.gz contains the contents of public/ at its root. Alternatively run nix build on x86_64-linux and reference the resulting store directory. Both paths produce static documents. The base URL for canonical links is https://research.getmoist.dev.

Publish from main by manually running the Publish GitHub Pages workflow. It builds the verified Nix output and uploads only the static files. Pushes do not deploy. GitHub Actions runs checks on pushes and pull requests. In a manual workflow run, select browser checks or the downloadable release archive as needed.

## Caddy

The included Caddyfile assumes a readable site tree at /srv/moist-research and a standalone instance. SITE_ADDRESS and SITE_ROOT override those defaults. It disables the admin API, serves compressed files, caches assets for one day and sends missing routes through /404.html with status 404. Integrate the site block alone if another service manages global options. Leave ANALYTICS_ORIGIN empty unless the optional self-hosted counter is configured.

For a local test from the repository root in a POSIX shell:

```sh
make build
SITE_ROOT="$PWD/public" SITE_ADDRESS=http://127.0.0.1:8080 caddy run --config Caddyfile
```

For a container preview run make build followed by docker compose up --build. The image copies the prepared site into Caddy and binds to loopback on port 8080 through Compose. Stop with docker compose down. The container uses HTTP behind a TLS terminator.

## NixOS integration example

Add the project as a pinned flake input named moist-research in the infrastructure repository. Supply inputs through specialArgs and adapt the following module to the existing host.

```nix
{ inputs, pkgs, ... }:
let
  site = inputs.moist-research.packages.${pkgs.stdenv.hostPlatform.system}.default;
in {
  services.caddy.enable = true;
  services.caddy.virtualHosts."research.getmoist.dev".extraConfig = ''
    root * ${site}
    encode zstd gzip
    header {
      X-Content-Type-Options nosniff
      Referrer-Policy strict-origin-when-cross-origin
      X-Frame-Options DENY
      Content-Security-Policy "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    }
    @assets path /fonts/* /icons/* /illustrations/* /js/* /main.css /social.png
    header @assets Cache-Control "public, max-age=86400"
    file_server
    handle_errors 404 {
      rewrite * /404.html
      file_server
    }
  '';
}
```

Review the generated configuration and stage it locally. Before a separately authorized release, confirm the host already receives traffic for the domain and that the existing TLS and firewall policies apply. Verify /, /research/, /research.json, /atom.xml, a plate and a nonexistent URL. Retain the previous immutable output or NixOS generation for rollback.

## Standalone project sites

data/projects.toml maps top-level paths to independently published static
sites. For example, the bloodwork table reserves /bloodwork/ when enabled.
The manual Pages job imports these sites after the offline Nix build. The
root site, CNAME, archive records and DNS stay under Moist Research control.
Ordinary checks use fixtures and never contact project origins.

Only include projects trusted to serve HTML and scripts on this origin.
Use a public HTTPS directory URL ending in / with no redirects. Each site
must use relative asset links and serve project.json containing version 1
and a files object. Keys are relative paths including index.html. Values
are lowercase SHA-256 hex digests of the files. The manifest excludes
itself. The importer accepts up to 1000 files and 64 MiB per site.

1. Build and review the project independently. Record the SHA-256 of its
   project.json directly from the reviewed build.
2. Publish the project at its own URL. Check the hosted manifest matches.
   For Bloodwork the expected source is https://ducks.github.io/bloodwork/.
3. In data/projects.toml set the project source, sha256 and enabled = true.
   Update the digest whenever the project changes. If an enabled source
   disappears, changes unexpectedly or collides with a root directory,
   assembly fails before upload. The previous live deployment stays intact.
4. Review the configuration change on main and manually run Publish GitHub
   Pages. A project push alone never changes the research site.

For an offline combined preview, build Bloodwork with make pages, then
run the following in the archive checkout. The local option is explicit,
bypasses the enable flag for that project and still checks the pin. Use a
fresh output directory each time. Other imports stay offline.

```sh
make check
preview=$(mktemp -d)
cp -R public "$preview/site"
python3 scripts/projects.py "$preview/site" --local bloodwork ../bloodwork/dist/pages/bloodwork
python3 -m http.server 1111 --bind 127.0.0.1 --directory "$preview/site"
```

Open http://127.0.0.1:1111/bloodwork/. To exercise all enabled HTTPS
imports use the same staging command without the --local arguments.

An enabled mount automatically supplies the Project website link on the
research record with the matching slug. A disabled mount leaves the
record accessible and uses its explicit project_url if present.

## EXP–001 · Enlightenment

Zola builds the playable browser edition at /enlightenment/ alongside
the research record at /research/enlightenment/. Preview with make serve.
The manual Pages workflow publishes both routes in the same build.

This edition uses local rules, simulated observations and per-tab session
storage where available. Reloading resumes the timer. Closing the tab can
discard the record. The lamp drawing and pose values come from the
Enlightenment project (adb0a15). Keep templates/components/lamp.html and
static/enlightenment.css together when updating the artwork.

### Optional full application

For model inference, persistent archives and event streaming, self-host
the Rust application and enable the Caddy override for /enlightenment/.
To preview both locally, use two terminals with the corresponding
development shells. In the Enlightenment checkout, run

```sh
make build
PROFILE_MODE=public BASE_PATH=/enlightenment EMBODIMENT=browser \
  MIRROR=no PRESENTATION_MIRROR=none MIND_URL= DATABASE=:memory: \
  BIND=127.0.0.1:3211 target/debug/enlightenment
```

In the Moist Research checkout, run

```sh
make build
SITE_ROOT="$PWD/public" SITE_ADDRESS=http://127.0.0.1:8080 \
  ENLIGHTENMENT_PORT=3211 caddy run --config Caddyfile
```

Open http://127.0.0.1:8080/enlightenment/ directly. The port setting
enables the proxy only for the game prefix and preserves that prefix
upstream. Leaving it unset keeps the static-only behavior. The game has a
separate content security policy. Check the pinned theme bootstrap script
hash when updating its HTML. The archive policy stays independent.

For production use HTTPS, a dedicated database and the public profile.
Never point this route at a local research instance. Review the game's
docs/deployment.md before rollout.

### Article imports

Set `mode = "article"` in data/projects.toml when the archive already owns
the route. For example, [noware] keeps EXP–012 at /noware/. The reviewed
project must include article.html and an evidence/ directory in project.json.
Only the fragment and evidence enter the archive. The standalone index and
stylesheet remain at the project origin.

Place a single `<div id="project-noware">` in the article with fallback
content and a closing div. Substitute the registry key for noware and keep
the fallback free of nested divs. The importer preserves the anchor and
replaces the contents after verifying the pinned release. Use relative
evidence/ links. Local Zola builds show the fallback until assembly.

## Moved projects

Bloodsport lives at https://bloodsport.getmoist.dev/ . Keep the editorial record at /research/bloodsport/. The redirect mode uses data/bloodsport-legacy.json, the final manifest from the old archive mount. Its digest stays pinned to the original release. Each old HTML page gets a canonical link and immediate HTML refresh to the same relative path at the project origin. Evidence downloads and LICENSE.txt remain available at the old paths with their original checksums. Future project pages have no archive copy.

To test before deployment, run make check, copy public into a temporary directory and stage the local project there with python3 scripts/projects.py "$preview/site" --local bloodsport ../bloodsport/dist/pages.
