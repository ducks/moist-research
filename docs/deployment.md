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
