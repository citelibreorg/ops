# AGENTS.md

## What this repo is

CiteLibre ops: Kubernetes deployment of the CiteLibre services suite with Yupiik
Bundlebee, plus Minikube helper scripts. No application code: changes are Bundlebee
manifests, Kubernetes JSON descriptors, placeholders and scripts.

CiteLibre is split into three sibling repositories (usually cloned side by side):

- `packaging`: Maven assembly + Docker image build (Jib) of each service.
- `demo`: Docker Compose stack and e2e tests.
- `ops` (this one): Kubernetes deployment.

## Toolchain

- Maven ≥ 3.8 + Java ≥ 17 (enforcer; both required by Bundlebee 2.x). No `mvnw`
  wrapper, use `mvn`.
- Yupiik Bundlebee 2.0.0: `yupiik-bundlebee.version` in `pom.xml` and
  `minBundlebeeVersion` in `bundlebee/manifest.json` — bump both together. The 1.0.32 →
  2.0.0 switch changed nothing in the descriptors: `lint`, `list-alveoli` and `process`
  render the same resources (only timestamps differ). Bundlebee 2.x renamed the
  `kubeconfig` key to `bundlebee.kube.kubeconfig` (`-Dbundlebee.kube.kubeconfig=…` to
  target another kubeconfig than the current context).
- `pom.xml` only configures `bundlebee-maven-plugin` (no profile needed) and the
  license check (BSD 2-Clause header on `.properties/.xml/.yaml`, `validate` phase;
  `mvn license:format` fixes it).

## Deployment (Bundlebee)

- Descriptors: `bundlebee/` (`manifest.json` + `manifests/*.json`, alveolus
  `citelibre` = `namespace` + `citelibre-platform` + `citelibre-application`;
  Kubernetes descriptors in `bundlebee/kubernetes/`, injected files in
  `bundlebee/resources/`).
- Apply: `mvn -e bundlebee:apply@k8s`; delete: `mvn -e bundlebee:delete@k8s`;
  dry-run + verbose: `-Dbundlebee.debug=true`; other alveolus: `-Ddeployment.alveolus=…`.
  Descriptors with `await` wait up to `bundlebee.apply.descriptorAwaitTimeout`
  (5 min in `pom.xml`: Keycloak first start, SQL imports).
- Default placeholder values: `<properties>` of `pom.xml` (local dev
  values, incl. the database passwords). Override with `-D<placeholder>=…`.
  Do not import them from a file (`bundlebee-placeholder-import-*`): the plugin turns such a
  file into arguments that win over `-D`.
- `scripts/0_install.sh` … `8_delete.sh` wrap minikube around these commands
  (`3_deploy.sh` / `5_destroy.sh` cd to the repo root, they can be run from anywhere).
  `3_deploy.sh` first loads the locally built images into minikube (list at the top of
  the script, `CITELIBRE_IMAGES` overrides it, empty to load nothing);
  `4_expose.sh` port-forwards the ingress controller to `http://localhost:8088`.
- Images (`citelibre/packaging-<app>`) are built in the `packaging` repo and published
  on Docker Hub by its release workflow (no Lutece 8 release yet: local images, see below).

## Platform and applications

- Platform: MariaDB (single instance shared by every database), Elasticsearch, Solr,
  Keycloak (`KC_HTTP_RELATIVE_PATH=/keycloak`, theme from a ConfigMap). Applications:
  RendezVous, ParticipEZ and ServiceEZ (generic `application-template`, env in
  `kubernetes/applications/citelibre-<app>/configmap.json`). One nginx Ingress serves
  `/keycloak`, `/citelibre-<app>` and, on `/`, the home page (`citelibre-home`: static nginx, page
  and fonts of `bundlebee/resources/home/` in a ConfigMap). It is a copy of the `demo` home page
  without the demo accounts and the tools that are not exposed here: keep these out of it.
- On the `migration-v8` branch RendezVous (`3.0.0-beta-01-SNAPSHOT`), ServiceEZ and ParticipEZ
  (`2.0.0-beta-01-SNAPSHOT`) run Lutece 8 images (Open Liberty): datasource from
  `PORTAL_SERVERNAME` / `PORTAL_DBNAME` (no `PORTAL_URL`), MicroProfile health probes
  `/health/ready` and `/health/live` at the server root, OAuth2 data clients as
  `..._DATACLIENT_<NAME>_DATASERVERURI`. RendezVous: v8 dump only (no `02-auth-keycloak.sql`).
  ServiceEZ and ParticipEZ: empty database (Liquibase creates the schema; their `00-init.sql`
  is only a comment). ServiceEZ: back office OAuth2 server/client and Keycloak attributes set
  in its ConfigMap (the two others have them in their `packaging` override). None of these images is on Docker Hub yet:
  `3_deploy.sh` loads the locally built ones into minikube. MariaDB runs with
  `--explicit-defaults-for-timestamp=ON` (`database.args`, plugin-workflow v8 `lock_date`
  bug on MariaDB < 10.10). A workflow mail can miss the immediate wake-up of the
  `mailSender` daemon, whose interval is 24 h: the RendezVous dump sets 60 s. On an empty
  database the core SQL stores 86400 (a property or an environment variable does nothing):
  change it in the back office. Taking over a v7 database: `REPRISE-BASE-V7.md` in `packaging`.
- The Keycloak clients only allow `/*` as redirect URI: any address of the host Keycloak is
  served on (`KC_HOSTNAME`), so nothing to declare for a new address. No Keycloak dump
  here (it would publish keys, secrets and accounts): `resources/sql/keycloak/00-init.sql` only sets
  the collation (`utf8mb4_unicode_520_ci`, one for the database and its tables), and
  `start --import-realm` creates the realms of `resources/keycloak/realms/`, only when they do not
  exist. Keep these files minimal (what differs from the Keycloak defaults), with `${ENV}` for every
  secret. The import ignores `temporary` on a password: use `requiredActions`.
  `citelibre.public.url` (default `http://localhost:8088`)
  drives Lutece URLs and `KC_HOSTNAME`; server-to-server calls (token, userinfo) use
  `http://citelibre-keycloak:8080/keycloak`.
- Keycloak credentials: the `citelibre-keycloak-credentials` Job (`create_credentials.sh`, own
  ServiceAccount limited to this Secret) creates the Secret of the same name and never changes an
  existing key. The `sync-client-secrets` initContainer of Keycloak copies the client secrets into an
  existing database at each start. A new secret: add its key to `SECRET_KEYS` in `job.json`. Never put
  one in a ConfigMap, a placeholder or this repo.
- Databases are created by `database-init-template` (ConfigMap + Job), parameterized by
  `dbinit.name` (= folder `bundlebee/resources/sql/<dbinit.name>/`, files imported in
  alphabetical order) and `dbinit.database`. `resources/sql/init_db.sh` is idempotent
  (skips an existing database, drops it on a failed import). Job specs are immutable, so
  each deployment creates a new Job suffixed with `bundlebee.deploytime`, garbage
  collected after `dbinit.ttlSecondsAfterFinished`. Do not use the
  `io.yupiik.bundlebee/force` annotation on Jobs: it deletes then PUTs → 404.
- A ConfigMap read through `envFrom` must be created before its Deployment: put it in
  its own alveolus listed before the template, with `chainDependencies: true`
  (see `citelibre-rendezvous`).
- The RendezVous SQL files and the Keycloak theme are copies of the `demo` repo files: keep them in
  sync. The Keycloak realms are not a copy: report a change of the `demo` realms by hand.
  This repo targets production: never copy the `demo` data sets here (e.g.
  `03-demo-appointments.sql`), only what a fresh instance needs.
- A dump that is not valid UTF-8 (binary blobs) or too big for `data` goes gzipped in
  `resources/sql/<dbinit.name>/00-init.sql.gz`, injected as `binaryData` through the
  `dbinit.binaryData` placeholder (`bundlebee-base64-file`, no application uses it today, see
  the v7 ParticipEZ on `main`); `init_db.sh` gunzips it. The ConfigMap limit is 1 MiB. Every `resources/sql/<name>/` folder needs at least one `.sql` file: with
  none, the `*.sql` directory placeholder renders empty and leaves a dangling comma.
- Solr: the `citelibre` core is created at the first start (`solr-precreate`) from
  `bundlebee/resources/solr/citelibre/` (copy of the `demo` one, `citelibre-solr-core`
  ConfigMap, one `subPath` mount per file). It lives in the volume (`/var/solr`): a later
  change of its configuration is not applied: empty its folder on the host
  (`/data/solr-local`, deleting the PersistentVolume does not) and reindex. Particip'EZ
  needs it (map zones, assignment to a unit).
- Keycloak needs ≥ 2Gi (OOMKilled at 1Gi during its startup build).
- Every apply restarts the pods: the templates put `deploy.at` in the pod labels.
- `bundlebee:lint@k8s` must stay clean (only the "replicas >= 3" warnings and the
  two about the RoleBinding of the credentials Job are expected; `read-secret-from-env-var` is
  ignored in `manifest.json`, Keycloak and Lutece read these values from the environment): pods use the `citelibre` ServiceAccount (no token automount) and set
  `dnsConfig`; containers declare resources.

## Monitoring

- `citelibre-monitoring` (`manifests/monitoring.json`, `kubernetes/monitoring/`, `resources/monitoring/`) is a root
  alveolus of its own, never a dependency of `citelibre`: namespace `citelibre-monitoring.namespace`, deployed after
  `citelibre` (it puts a Role in its namespace).
- The applications push their metrics, logs and traces to Alloy (OTLP/HTTP, port 4318), Keycloak its traces: `OTEL_*` of
  their ConfigMaps, `KC_TRACING_*` set by the start command of Keycloak (it warns about them when tracing is off), off by
  default. Alloy hands them to Prometheus, Loki and Tempo. `OTEL_SDK_DISABLED`
  must not be in the `server.env` of the image (`packaging`): that file wins over the environment of the container.
- Bundlebee replaces every `{{…}}` of a file injected with `bundlebee-json-inline-file`, unknown ones by `null`: a file with
  Go templates or Grafana legends (`alerts.yml`, `*.tmpl`, dashboards) goes through `bundlebee-base64-file`, `prometheus.yml`
  and `alertmanager.yml` do not and may use placeholders.
- Two languages (`fr-FR`, `en-US`), folder and file names of `resources/monitoring/`. The dashboards are generated: change
  `grafana/generate_dashboards.py`, run it, commit the JSON. Alerts: English identifiers, texts of both languages in `alerts.yml`.
- `alerts.yml`: check it with `promtool check rules`. `elasticsearch_clusterinfo_up` is only refreshed every 5 minutes, do not
  use it in an alert.
- `alloy/config.alloy`: the tail sampling keeps whole traces in memory, so a single replica. Any new attribute with personal
  data goes in its `delete_matching_keys`; the events joined to the spans (Keycloak puts the account and the IP address there)
  only keep the fields of its `keep_matching_keys`. The logs of the applications come twice: OpenTelemetry (trace id, whole messages)
  and standard output (`source="stdout"`, 48 h, holds the last second before a crash): query with `source=""`.
- Open Liberty (26.0.0.11) never ends the span of a request that throws an exception: no trace for the pages in error 500.
  The dashboard reads them in the logs (`SRVE0777E`), do not build an alert or a table on `status_code >= 500` in Tempo.
- Solr 9.1.1 freezes for good when its metrics are asked for while it loads its core (`getSegmentCount` against `SolrCore.initSearcher`).
  Its `startupProbe` (`database.probes`) keeps the exporter away until the core answers: do not remove it, and always go through the Service.
- MariaDB and Elasticsearch only have a `readinessProbe`: no traffic until they answer, and the `ServiceDown` alert when they stop. No
  liveness check on purpose, a restart during a recovery could damage the data.
- Only open source tools in the monitoring, and their usage reports stay off.
- The `prometheus-simple`, `grafana-simple` and `loki-simple` alveoli of Bundlebee are development setups (`admin`/`admin`,
  NodePort, `nodes/proxy`, no volume, no alert): not used here.

## Placeholder documentation

- The plugin skips `pom` packaging by default, which would silently skip every goal
  (including `apply`/`delete`): `pom.xml` sets `<skipPackaging>none</skipPackaging>` —
  keep it.
- Without a cluster, `mvn bundlebee:lint@k8s`, `bundlebee:list-alveoli@k8s` and
  `bundlebee:process@k8s -Dbundlebee.process.output=target/rendered` check and render
  the descriptors.
- Placeholders should be documented in
  `bundlebee/placeholders.descriptions.properties`. The `placeholder-extract`
  execution (`process-classes`, `failOnInvalidDescription=true`, output in
  `target/generated/deployment`) is skipped by default
  (`bundlebee.placeholder-extract.skip=true`): run with
  `-Dbundlebee.placeholder-extract.skip=false` to check — it fails today because many
  placeholders (`citelibre-elasticsearch.*`, `bundlebee.environment`, …) are not
  described yet.

## Community files

- `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md` and `SECURITY.md` are identical copies in
  `packaging`, `demo`, `ops` and the org `.github` repository (org-wide default). When
  changing one, apply the same change to all four copies. Keep their links relative
  (`CODE_OF_CONDUCT.md`, `SECURITY.md`) or absolute and repo-independent.
- Issue and pull request templates live only in the org `.github` repository; do not add
  a `.github/ISSUE_TEMPLATE/` here, it would replace all the org templates.
