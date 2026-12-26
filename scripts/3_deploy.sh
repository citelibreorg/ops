#!/bin/bash
cd "$(dirname "$0")/.." || exit 1

# On the migration-v8 branch the CiteLibre images are not published on Docker Hub yet: they
# are built locally in the packaging repository, then loaded into minikube before deploying.
# - packaging, branch migration-v8 (Lutece 8):
#     mvn clean package -Passembly,rendezvous,docker  -> citelibre/packaging-rendezvous:3.0.0-beta-01-SNAPSHOT
#     mvn clean package -Passembly,serviceez,docker   -> citelibre/packaging-serviceez:2.0.0-beta-01-SNAPSHOT
#     mvn clean package -Passembly,participez,docker  -> citelibre/packaging-participez:2.0.0-beta-01-SNAPSHOT
# Override the list with CITELIBRE_IMAGES (space separated), or set it empty to load nothing
# (images already in minikube, or pulled from a registry).
DEFAULT_IMAGES="citelibre/packaging-rendezvous:3.0.0-beta-01-SNAPSHOT citelibre/packaging-serviceez:2.0.0-beta-01-SNAPSHOT citelibre/packaging-participez:2.0.0-beta-01-SNAPSHOT"
for image in ${CITELIBRE_IMAGES-$DEFAULT_IMAGES}; do
  if ! docker image inspect "$image" > /dev/null 2>&1; then
    echo "Image $image not found locally: build it in the packaging repository (see the top of $0)"
    exit 1
  fi
  echo "Loading $image into minikube"
  minikube image load "$image" || exit 1
done

mvn -e bundlebee:apply@k8s || exit 1

echo
echo "Deployed. Run ./scripts/4_expose.sh then open http://localhost:8088/"
echo "The passwords were generated at the first deployment. To read them:"
echo "- back office (admin@citelibre.org, to change at the first sign-in):"
echo "    kubectl -n citelibre get secret citelibre-keycloak-credentials -o jsonpath='{.data.backoffice-admin-password}' | base64 -d"
echo "- Keycloak administration (admin):"
echo "    kubectl -n citelibre get secret citelibre-keycloak-credentials -o jsonpath='{.data.admin-password}' | base64 -d"
