#!/usr/bin/env bash
# Scan the project with a temporary SonarQube server on localhost:9000.
# Needs curl, docker, jq and openssl. Fails on any open issue or security hotspot.
set -euo pipefail

SERVER="http://localhost:9000"
SCANNER="sonarsource/sonar-scanner-cli@sha256:8bb84373f00346f9a579adb7ccb2999f8cd050ab7167fa9ae08a16069de03c84"
PROJECT="lcars-federation-home-assistant-theme"

echo "Waiting for SonarQube"
for attempt in $(seq 90); do
  if curl -s "$SERVER/api/system/status" | grep -q '"status":"UP"'; then
    break
  fi
  if [[ "$attempt" -eq 90 ]]; then
    echo "SonarQube did not start" >&2
    exit 1
  fi
  sleep 4
done

# The server only exists during this run. It still gets a random password.
password="Aa1!$(openssl rand -hex 16)"
curl -sSf -u admin:admin --data-urlencode "login=admin" \
  --data-urlencode "previousPassword=admin" --data-urlencode "password=$password" \
  "$SERVER/api/users/change_password"
api() {
  curl -sSf -u "admin:$password" "$@"
}
SONAR_TOKEN="$(api --data "name=scan" "$SERVER/api/user_tokens/generate" | jq -er .token)"
export SONAR_TOKEN

docker run --rm --network host --user "$(id -u):$(id -g)" \
  --env SONAR_HOST_URL="$SERVER" --env SONAR_TOKEN --env SONAR_USER_HOME=/tmp/sonar \
  --volume "$PWD:/usr/src" "$SCANNER" -Dsonar.working.directory=.sonar

# The standard quality gate only looks at new code, so check all results here
issues="$(api "$SERVER/api/issues/search?components=$PROJECT&resolved=false&ps=100")"
hotspots="$(api "$SERVER/api/hotspots/search?project=$PROJECT&status=TO_REVIEW&ps=100")"
jq -r '.issues[] | "::error file=\(.component | sub("^[^:]*:"; "")),line=\(.line // 1)::\(.rule) \(.message)"' <<< "$issues"
jq -r '.hotspots[] | "::error file=\(.component | sub("^[^:]*:"; "")),line=\(.line // 1)::\(.ruleKey) \(.message)"' <<< "$hotspots"
total="$(jq -er .total <<< "$issues")"
to_review="$(jq -er .paging.total <<< "$hotspots")"
echo "::notice title=SonarQube::$total open issues, $to_review security hotspots"
if [[ "$total" -ne 0 || "$to_review" -ne 0 ]]; then
  exit 1
fi
