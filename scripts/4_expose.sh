#!/bin/bash
# Exposes the minikube ingress on http://localhost:8088 (the public address by default).
# Keep it running while using the applications.
# The port must match the `citelibre.public.url` placeholder.
PORT=${CITELIBRE_PORT:-8088}
echo "CiteLibre available on http://localhost:$PORT (Ctrl+C to stop)"
echo "- Home page:              http://localhost:$PORT/"
echo "- RendezVous back office: http://localhost:$PORT/citelibre-rendezvous/jsp/admin/AdminMenu.jsp"
echo "- ParticipEZ back office: http://localhost:$PORT/citelibre-participez/jsp/admin/AdminMenu.jsp"
echo "- ServiceEZ back office:  http://localhost:$PORT/citelibre-serviceez/jsp/admin/AdminMenu.jsp"
echo "- Keycloak:               http://localhost:$PORT/keycloak/admin/"
# kubectl port-forward regularly drops ("lost connection to pod"): restart it
trap 'exit 0' INT TERM
while true; do
  kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller "$PORT":80
  echo "port-forward stopped, restarting in 2s..."
  sleep 2
done
