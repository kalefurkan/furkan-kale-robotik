#!/usr/bin/env bash
# furkankale.com'u Cloudflare Workers statik varlık olarak yayınlar.
# Kullanım: bash deploy/publish.sh   (repo kökünden)
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist && mkdir dist
cp -R index.html favicon.ico _redirects robots.txt sitemap.xml 404.html gizlilik kullanim assets tilely sandly roboblok servolab pinharita egitsel-oyunlar dist/
cd deploy && npx --yes wrangler@latest deploy
