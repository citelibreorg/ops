#!/bin/sh
# Creates the Secret that holds the Keycloak client secrets and the passwords of the two administrators, with
# random values. A key that already exists is never changed: redeploying is safe, and the Secret can be created
# beforehand with chosen values (letters and digits only).
# Expects SECRET_NAME and SECRET_KEYS (space separated). Calls the Kubernetes API with the service account of the pod.
set -eu

ACCOUNT=/var/run/secrets/kubernetes.io/serviceaccount
# one dot only: with the ndots of the pods, kubernetes.default.svc is not completed with the domain of the cluster
SECRETS_URL="https://kubernetes.default/api/v1/namespaces/$(cat $ACCOUNT/namespace)/secrets"

# the token and the values go through files (in memory, removed with the pod), not through the command line
umask 077
printf 'Authorization: Bearer %s\n' "$(cat $ACCOUNT/token)" > /tmp/headers

api() {
  curl -sS --retry 5 --retry-connrefused --cacert $ACCOUNT/ca.crt -H @/tmp/headers -w '%{http_code}' "$@"
}

random() {
  tr -dc 'A-Za-z0-9' < /dev/urandom | head -c 32
}

status=$(api -o /tmp/current.json "$SECRETS_URL/$SECRET_NAME")
case "$status" in
  200|404) ;;
  *) echo "[CREDENTIALS] Reading the Secret $SECRET_NAME failed: HTTP $status"; exit 1 ;;
esac

values=""
for key in $SECRET_KEYS; do
  if [ "$status" = 200 ] && grep -q "\"$key\":" /tmp/current.json; then
    echo "[CREDENTIALS] $key already exists, kept"
  else
    echo "[CREDENTIALS] $key generated"
    values="$values${values:+,}\"$key\":\"$(random)\""
  fi
done

if [ -z "$values" ]; then
  exit 0
fi

if [ "$status" = 404 ]; then
  labels="\"app.kubernetes.io/name\":\"$SECRET_NAME\",\"app.kubernetes.io/part-of\":\"citelibre\""
  echo "{\"apiVersion\":\"v1\",\"kind\":\"Secret\",\"metadata\":{\"name\":\"$SECRET_NAME\",\"labels\":{$labels}},\"stringData\":{$values}}" > /tmp/body.json
  status=$(api -o /tmp/answer.json -X POST -H 'Content-Type: application/json' --data-binary @/tmp/body.json "$SECRETS_URL")
else
  echo "{\"stringData\":{$values}}" > /tmp/body.json
  status=$(api -o /tmp/answer.json -X PATCH -H 'Content-Type: application/merge-patch+json' --data-binary @/tmp/body.json "$SECRETS_URL/$SECRET_NAME")
fi
case "$status" in
  200|201) echo "[CREDENTIALS] Secret $SECRET_NAME up to date" ;;
  *) echo "[CREDENTIALS] Writing the Secret $SECRET_NAME failed: HTTP $status"; exit 1 ;;
esac
