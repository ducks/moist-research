FROM caddy:2-alpine
ENV SITE_ADDRESS=:8080
COPY Caddyfile /etc/caddy/Caddyfile
COPY public/ /srv/moist-research/
EXPOSE 8080
