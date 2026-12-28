#!/usr/bin/env bash
# Deploy/update the Unmapped API + admin on the shared SnipStream VPS.
# Run from your PC (Git Bash), anywhere inside the repo:
#   bash "Code Base/infra/scripts/deploy_shared_vps.sh"
#
# Ships the current working tree of "Code Base" (tracked + untracked, minus
# .gitignore'd files and the mobile app) over SSH, then rebuilds on the server.
# Server layout:
#   ~/unmapped/.env        secrets (never shipped, never overwritten)
#   ~/unmapped/app/        code (replaced on each deploy; app/.env -> ../.env)
# Override target with VPS=user@host, SSH_KEY=path and SSH_PORT (default 22).
# The GitHub Actions workflow .github/workflows/deploy-vps.yml runs this too.
set -euo pipefail

VPS="${VPS:-ubuntu@92.5.11.155}"
SSH_KEY="${SSH_KEY:-$HOME/.ssh/snipstream_server}"
SSH=(ssh -i "$SSH_KEY" -p "${SSH_PORT:-22}" -o BatchMode=yes "$VPS")

cd "$(git rev-parse --show-toplevel)/Code Base"

echo "==> Packing Code Base"
git ls-files -co --exclude-standard . | grep -v -E '^apps/mobile/' \
  | tar -czf - -T - | "${SSH[@]}" '
    set -e
    mkdir -p ~/unmapped
    rm -rf ~/unmapped/app.new && mkdir ~/unmapped/app.new
    tar -xzf - -C ~/unmapped/app.new
    ln -s ../.env ~/unmapped/app.new/.env
    rm -rf ~/unmapped/app.old
    [ -d ~/unmapped/app ] && mv ~/unmapped/app ~/unmapped/app.old
    mv ~/unmapped/app.new ~/unmapped/app
  '

echo "==> Building and starting on $VPS"
"${SSH[@]}" '
  set -e
  cd ~/unmapped/app
  [ -f ../.env ] || { echo "ERROR: ~/unmapped/.env missing on server" >&2; exit 1; }
  docker compose -f docker-compose.shared-vps.yml up -d --build --remove-orphans
  echo "Waiting for API health..."
  for i in $(seq 1 40); do
    if docker compose -f docker-compose.shared-vps.yml exec -T unmapped-api \
        python -c "import urllib.request; urllib.request.urlopen(\"http://127.0.0.1:8000/health\", timeout=3)" 2>/dev/null; then
      echo "API healthy"; docker image prune -f >/dev/null; docker compose -f docker-compose.shared-vps.yml ps
      docker compose -f docker-compose.shared-vps.yml logs unmapped-api 2>/dev/null | grep "ADMIN_PASSWORD is missing" | tail -1 || true
      echo "Models served:"
      docker compose -f docker-compose.shared-vps.yml exec -T unmapped-api \
        python -c "from app.ml.adapters import model_status; print(model_status()[\"serving\"])" | tail -1
      docker compose -f docker-compose.shared-vps.yml exec -T unmapped-admin \
        node -e "const go=n=>fetch(\"http://127.0.0.1:3000/dashboard\").then(r=>{console.log(\"Admin panel in container: HTTP\",r.status);process.exit(r.ok?0:1)}).catch(e=>n?setTimeout(()=>go(n-1),2000):(console.error(e.message),process.exit(1)));go(15)"
      exit 0
    fi
    sleep 3
  done
  docker compose -f docker-compose.shared-vps.yml logs --tail=80 unmapped-api
  exit 1
'

echo "==> Checking the public addresses"
for url in "${API_URL:-https://unmapped-api.92-5-11-155.sslip.io}/health" "${ADMIN_URL:-https://unmapped-admin.92-5-11-155.sslip.io}/dashboard"; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --retry 5 --retry-delay 3 --retry-all-errors --max-time 20 "$url" || true)
  echo "$url -> HTTP $code"
  [ "$code" = 200 ] || failed=1
done
[ -z "${failed:-}" ] || { echo "ERROR: a public address does not answer; check SnipStream's Caddy" >&2; exit 1; }
