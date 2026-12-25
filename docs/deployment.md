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
