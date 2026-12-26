#!/bin/sh
# Copies the client secrets of the Kubernetes Secret into the Keycloak database, before Keycloak starts. The realm
# files are only read when the realms are created: without this, a new Secret (deleted, or changed by hand) would no
# longer match an existing database. Does nothing at the first start, when Keycloak has not created its tables yet.
# Expects MYSQL_PWD, DATABASE_HOST, DATABASE_NAME, DATABASE_USER and the two client secrets.
set -eu

sql() {
  mariadb --user="$DATABASE_USER" -h "$DATABASE_HOST" -D "$DATABASE_NAME" -N -B
}

tables=$(echo "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name IN ('CLIENT', 'REALM');" | sql)
if [ "$tables" != 2 ]; then
  echo "[CLIENT SECRETS] New database, the realm files set them"
  exit 0
fi

update() {
  echo "UPDATE CLIENT c JOIN REALM r ON r.ID = c.REALM_ID SET c.SECRET = '$3' WHERE r.NAME = '$1' AND c.CLIENT_ID = '$2';" | sql
  echo "[CLIENT SECRETS] $2 ($1) up to date"
}
update citelibre_backoffice monadmin "$CITELIBRE_BACKOFFICE_CLIENT_SECRET"
update citelibre_frontoffice moncompte "$CITELIBRE_FRONTOFFICE_CLIENT_SECRET"
