"""Writes the Grafana dashboards of CiteLibre in dashboards/<language>/, in French and in English.

The dashboards are described below with their French texts, EN translates them (a missing translation stops the script).
Run it after a change, from any folder: python3 generate_dashboards.py
"""
import json
import pathlib

EN = {
    "CiteLibre : vue d'ensemble": "CiteLibre: overview",
    "L'état des services, les alertes et les ressources du serveur": "State of the services, alerts and resources of the server",
    "Sites, par leur adresse publique": "Sites, by their public address",
    "Chaque adresse est appelée toutes les minutes, depuis le cluster": "Each address is called every minute, from the cluster",
    "Composants": "Components",
    "Alertes en cours": "Current alerts",
    "Vide quand tout va bien": "Empty when all is well",
    "Aucune alerte": "No alert",
    "Disque libre": "Free disk space",
    "Mémoire libre du serveur": "Free memory of the server",
    "Certificat HTTPS, jours restants": "HTTPS certificate, days left",
    "Vide quand le site n'est pas en HTTPS": "Empty when the site does not use HTTPS",
    "Sans HTTPS": "No HTTPS",
    "Redémarrages sur 24 h": "Restarts in 24 h",
    "Temps de réponse des adresses publiques": "Response time of the public addresses",
    "Pages en erreur, par minute": "Pages in error, per minute",
    "Mémoire, en part de la limite": "Memory, share of the limit",
    "Processeur, en cœurs": "CPU, in cores",
    "CiteLibre : applications": "CiteLibre: applications",
    "RendezVous, Particip'EZ et ServiceEZ. Vide tant que citelibre.telemetry.disabled n'est pas à false": "RendezVous, Particip'EZ and ServiceEZ. Empty until citelibre.telemetry.disabled is false",
    "Pages par minute": "Pages per minute",
    "Sans les contrôles de santé de Kubernetes": "Without the health checks of Kubernetes",
    "Temps de réponse de 95 % des pages": "Response time of 95% of the pages",
    "Réponses par code": "Responses by code",
    "Sessions ouvertes": "Open sessions",
    "Mémoire Java utilisée": "Java memory in use",
    "Temps passé à libérer la mémoire": "Time spent freeing memory",
    "Connexions à la base": "Database connections",
    "Fils d'exécution du serveur": "Server threads",
    "CiteLibre : Keycloak": "CiteLibre: Keycloak",
    "Connexion des usagers et des agents": "Sign-in of the residents and the agents",
    "Requêtes par minute": "Requests per minute",
    "Temps de réponse moyen": "Average response time",
    "Connexions des utilisateurs, par heure": "Sign-ins, per hour",
    "Les échecs portent leur cause": "A failure shows its cause",
    "CiteLibre : bases de données": "CiteLibre: databases",
    "MariaDB, Elasticsearch et Solr": "MariaDB, Elasticsearch and Solr",
    "Connexions": "Connections",
    "Requêtes par seconde": "Queries per second",
    "État": "State",
    "yellow est normal avec un seul nœud": "yellow is normal with a single node",
    "Taille des index": "Size of the indexes",
    "Documents indexés": "Indexed documents",
    "CiteLibre : journaux et traces": "CiteLibre: logs and traces",
    "Les messages des services et le détail des pages. Peut contenir des données personnelles": "Messages of the services and detail of the pages. May contain personal data",
    "Erreurs dans les journaux, par minute": "Errors in the logs, per minute",
    "Journaux et traces": "Logs and traces",
    "Mails non envoyés, par heure": "Mails not sent, per hour",
    "Toutes les applications. Vide quand tout va bien": "All the applications. Empty when all is well",
    "Pages en erreur": "Pages in error",
    "Cliquer sur l'identifiant ouvre la trace": "Click the identifier to open the trace",
    "Pages de plus d'une seconde": "Pages over one second",
    "Messages d'erreur": "Error messages",
    "Ouvrir une ligne, puis « Tempo », mène à la page, et « Loki » aux autres messages de la même demande": "Open a line, then \"Tempo\" to reach the page, or \"Loki\" for the other messages of the same request",
    "La cause de chaque page en échec. Ouvrir une ligne, puis « Loki », montre tous les messages de la même demande": "The cause of each failed page. Open a line, then \"Loki\", to see all the messages of the same request",
    "Tous les messages": "All the messages",
    "En panne": "Down",
    "Heure": "Time",
    "Durée": "Duration",
    "Alerte": "Alert",
    "Conteneur": "Container",
    "Serveur": "Server",
    "Gravité": "Severity",
    "moyenne": "average",
    "actives": "active",
    "libres": "free",
    "ouvertes": "open",
    "limite": "limit",
    "requêtes": "queries",
    "lentes": "slow",
    "utilisée": "in use",
    "index": "indexes",
    "critique": "critical",
    "à surveiller": "to watch",
    "{{job}} (limite)": "{{job}} (limit)",
    "{{job}} (libres)": "{{job}} (free)",
    "{{job}} (actifs)": "{{job}} (active)",
    "{{pod}} (limite)": "{{pod}} (limit)",
    "Service arrêté": "Service stopped",
    "Redémarre en boucle": "Restarts in a loop",
    "Ne répond pas": "Does not answer",
    "Site injoignable": "Site unreachable",
    "Certificat bientôt expiré": "Certificate expires soon",
    "Trop d'erreurs": "Too many errors",
    "Réponses lentes": "Slow responses",
    "Mails non envoyés": "Mails not sent",
    "Disque presque plein": "Disk almost full",
    "Mémoire du serveur presque pleine": "Server memory almost full",
    "Mémoire du service presque pleine": "Service memory almost full",
    "Connexions à la base presque épuisées": "Database connections almost exhausted"
}

# readable names of the alerts of ../prometheus/alerts.yml
ALERTS = {
    "ServiceDown": "Service arrêté",
    "RestartLoop": "Redémarre en boucle",
    "ComponentNotAnswering": "Ne répond pas",
    "SiteUnreachable": "Site injoignable",
    "CertificateExpiresSoon": "Certificat bientôt expiré",
    "TooManyErrors": "Trop d'erreurs",
    "SlowResponses": "Réponses lentes",
    "MailNotSent": "Mails non envoyés",
    "DiskAlmostFull": "Disque presque plein",
    "ServerMemoryAlmostFull": "Mémoire du serveur presque pleine",
    "ServiceMemoryAlmostFull": "Mémoire du service presque pleine",
    "DatabaseConnectionsAlmostExhausted": "Connexions à la base presque épuisées"
}

# keys of the JSON that hold a text shown to the user
TEXTS = {"title", "description", "legendFormat", "noValue", "text", "alertname", "container", "node", "severity", "value"}


def english(node, key=None):
    if isinstance(node, dict):
        return {k: english(v, k) for k, v in node.items()}
    if isinstance(node, list):
        return [english(v, key) for v in node]
    if key in TEXTS and isinstance(node, str):
        if node in EN:
            return EN[node]
        if any(ord(c) > 127 for c in node):
            raise SystemExit("no English text for: " + node)
    return node


DATASOURCE = {"type": "prometheus", "uid": "prometheus"}
LOKI = {"type": "loki", "uid": "loki"}
TEMPO = {"type": "tempo", "uid": "tempo"}


class Dashboard:
    """Panels are placed from left to right on 24 columns, a new line starts when there is no room left."""

    def __init__(self, uid, title, description, variables=None):
        self.uid = uid
        self.title = title
        self.description = description
        self.variables = variables or []
        self.panels = []
        self.x = self.y = self.line_height = 0

    def new_line(self):
        self.x = 0
        self.y += self.line_height
        self.line_height = 0

    def add(self, kind, title, width, height, targets, unit=None, desc=None, opts=None, defaults=None, overrides=None,
            transf=None, source=DATASOURCE):
        """targets: list of (PromQL, LogQL or TraceQL expression, legend)"""
        if self.x + width > 24:
            self.new_line()
        queries = []
        for index, (expression, legend) in enumerate(targets):
            query = {"refId": chr(65 + index), "datasource": source, "expr": expression, "legendFormat": legend}
            if source is TEMPO:
                query = {"refId": chr(65 + index), "datasource": source, "queryType": "traceql", "query": expression,
                         "tableType": "traces", "limit": 50}
            elif source is LOKI:
                query["queryType"] = "range"
            elif kind == "timeseries" and "_bucket" in expression:
                query["exemplar"] = True  # points that open the trace of a page
            elif kind in ("stat", "table"):
                query.update({"instant": True, "range": False})
            if kind == "table" and source is DATASOURCE:
                query["format"] = "table"
            queries.append(query)
        panel = {
            "id": len(self.panels) + 1,
            "type": kind,
            "title": title,
            "datasource": source,
            "gridPos": {"x": self.x, "y": self.y, "w": width, "h": height},
            "targets": queries,
            "fieldConfig": {"defaults": {**({"unit": unit} if unit else {}), **(defaults or {})},
                            "overrides": overrides or []},
            "options": opts or {},
        }
        if desc:
            panel["description"] = desc
        if transf:
            panel["transformations"] = transf
        self.panels.append(panel)
        self.x += width
        self.line_height = max(self.line_height, height)

    def row(self, title):
        self.new_line()
        self.panels.append({"id": len(self.panels) + 1, "type": "row", "title": title, "collapsed": False,
                            "gridPos": {"x": 0, "y": self.y, "w": 24, "h": 1}, "panels": []})
        self.y += 1

    def chart(self, title, targets, unit=None, w=12, h=8, desc=None, source=DATASOURCE, **defaults):
        style = {"lineWidth": 2, "fillOpacity": 8, "showPoints": "never", "spanNulls": 120000}
        options = {"legend": {"displayMode": "list", "placement": "bottom", "showLegend": True},
                   "tooltip": {"mode": "multi", "sort": "desc"}}
        self.add("timeseries", title, w, h, targets, unit, desc, options, {"custom": style, "min": 0, **defaults},
                 source=source)

    def save(self):
        french = {
            "uid": self.uid,
            "title": self.title,
            "description": self.description,
            "tags": ["citelibre"],
            "timezone": "browser",
            "editable": False,
            "schemaVersion": 41,
            "version": 1,
            "refresh": "1m",
            "time": {"from": "now-6h", "to": "now"},
            "templating": {"list": self.variables},
            "links": [{"type": "dashboards", "title": "CiteLibre", "tags": ["citelibre"], "asDropdown": False,
                       "includeVars": False, "keepTime": True}],
            "annotations": {"list": []},
            "panels": self.panels,
        }
        for language, dashboard in (("fr-FR", french), ("en-US", english(french))):
            out = pathlib.Path(__file__).parent / "dashboards" / language / (self.uid + ".json")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(dashboard, indent=2, ensure_ascii=False) + "\n")


def thresholds(*steps):
    return {"mode": "absolute", "steps": [{"color": color, "value": value} for value, color in steps]}


LAST_VALUE = {"calcs": ["lastNotNull"], "fields": "", "values": False}
TILES = {"colorMode": "background", "graphMode": "none", "textMode": "value_and_name", "reduceOptions": LAST_VALUE}
NUMBER = {"colorMode": "value", "graphMode": "area", "textMode": "auto", "reduceOptions": LAST_VALUE}
UP_OR_DOWN = [{"type": "value", "options": {"0": {"text": "En panne", "color": "red"},
                                            "1": {"text": "OK", "color": "green"}}}]
# Kubernetes calls the health checks every few seconds: they would hide the real pages
PAGES = 'http_route!~"/health.*"'

board = Dashboard("citelibre-overview","CiteLibre : vue d'ensemble","L'état des services, les alertes et les ressources du serveur")
board.add("stat","Sites, par leur adresse publique",12,5,[('probe_success{job="site"}','{{service}}')],
          desc="Chaque adresse est appelée toutes les minutes, depuis le cluster",
          opts=TILES,
          defaults={"mappings":UP_OR_DOWN,"thresholds":thresholds((None,"red"),(1,"green"))})
board.add("stat","Composants",12,5,[('mysql_up','MariaDB'),
          ('max(elasticsearch_cluster_health_status{color=~"green|yellow"}) or vector(0)','Elasticsearch'),
          ('max(up{job="keycloak"}) or vector(0)','Keycloak'),
          ('min(solr_ping) or vector(0)','Solr'),
          ('min(up{job=~"alloy|loki|tempo"}) or vector(0)','Journaux et traces')],
          opts=TILES,
          defaults={"mappings":UP_OR_DOWN,"thresholds":thresholds((None,"red"),(1,"green"))})
board.add("table","Alertes en cours",24,6,[('sum by (alertname, service, container, node, severity) (ALERTS{alertstate="firing"})','')],
          desc="Vide quand tout va bien",
          opts={"showHeader":True},
          defaults={"noValue":"Aucune alerte"},
          overrides=[{"matcher":{"id":"byName","options":"alertname"},"properties":[{"id":"mappings","value":[{"type":"value","options":{k:{"text":v} for k,v in ALERTS.items()}}]}]},
          {"matcher":{"id":"byName","options":"severity"},"properties":[{"id":"mappings","value":[{"type":"value","options":{"critical":{"text":"critique","color":"red"},"warning":{"text":"à surveiller","color":"orange"}}}]},{"id":"custom.cellOptions","value":{"type":"color-text"}}]}],
          transf=[{"id":"organize","options":{"excludeByName":{"Time":True,"Value":True},"indexByName":{"severity":0,"alertname":1,"service":2,"container":3,"node":4},"renameByName":{"alertname":"Alerte","service":"Service","container":"Conteneur","node":"Serveur","severity":"Gravité"}}}])
board.add("stat","Disque libre",6,4,[('min(node_filesystem_avail_bytes{fstype!~"tmpfs|overlay|squashfs"} / node_filesystem_size_bytes)','')],"percentunit",
          opts=NUMBER,
          defaults={"thresholds":thresholds((None,"red"),(0.05,"orange"),(0.15,"green"))})
board.add("stat","Mémoire libre du serveur",6,4,[('min(node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)','')],"percentunit",
          opts=NUMBER,
          defaults={"thresholds":thresholds((None,"red"),(0.05,"orange"),(0.10,"green"))})
board.add("stat","Certificat HTTPS, jours restants",6,4,[('(min(probe_ssl_earliest_cert_expiry{job="site"}) - time()) / 86400','')],
          desc="Vide quand le site n'est pas en HTTPS",
          opts=NUMBER,
          defaults={"decimals":0,"noValue":"Sans HTTPS","thresholds":thresholds((None,"red"),(14,"orange"),(30,"green"))})
board.add("stat","Redémarrages sur 24 h",6,4,[('sum(increase(kube_pod_container_status_restarts_total[24h]))','')],
          opts=NUMBER,
          defaults={"decimals":0,"thresholds":thresholds((None,"green"),(1,"orange"),(5,"red"))})
board.chart("Temps de réponse des adresses publiques",[('probe_duration_seconds{job="site"}','{{service}}')],"s")
board.chart("Pages en erreur, par minute",[('sum by (job) (rate(http_server_request_duration_seconds_count{http_response_status_code=~"5..", '+PAGES+'}[5m])) * 60 or sum by (job) (rate(http_server_request_duration_seconds_count{'+PAGES+'}[5m])) * 0','{{job}}')],"short")
board.chart("Mémoire, en part de la limite",[('max by (container) (container_memory_working_set_bytes) / (max by (container) (container_spec_memory_limit_bytes) > 0)','{{container}}')],"percentunit",max=1)
board.chart("Processeur, en cœurs",[('sum by (container) (rate(container_cpu_usage_seconds_total[5m]))','{{container}}')],"short")
board.save()

application = [{"name":"app","label":"Application","type":"query","datasource":DATASOURCE,"query":{"query":"label_values(http_server_request_duration_seconds_count, job)","refId":"app"},"definition":"label_values(http_server_request_duration_seconds_count, job)","refresh":2,"sort":1,"multi":True,"includeAll":True,"allValue":"citelibre-.+","current":{"text":["All"],"value":["$__all"]}}]
JOB = 'job=~"$app"'
board = Dashboard("citelibre-applications","CiteLibre : applications","RendezVous, Particip'EZ et ServiceEZ. Vide tant que citelibre.telemetry.disabled n'est pas à false",application)
board.chart("Pages par minute",[('sum by (job) (rate(http_server_request_duration_seconds_count{'+JOB+','+PAGES+'}[5m])) * 60','{{job}}')],"short",
          desc="Sans les contrôles de santé de Kubernetes")
board.chart("Temps de réponse de 95 % des pages",[('histogram_quantile(0.95, sum by (job, le) (rate(http_server_request_duration_seconds_bucket{'+JOB+','+PAGES+'}[5m])))','{{job}}')],"s")
board.chart("Réponses par code",[('sum by (job, http_response_status_code) (rate(http_server_request_duration_seconds_count{'+JOB+','+PAGES+'}[5m])) * 60','{{job}} {{http_response_status_code}}')],"short")
board.chart("Sessions ouvertes",[('sum by (job) (io_openliberty_session_live{'+JOB+'})','{{job}}')],"short")
board.row("Java")
board.chart("Mémoire Java utilisée",[('max by (job) (sum by (job, instance) (jvm_memory_used_bytes{'+JOB+',jvm_memory_type="heap"}))','{{job}}'),
          ('max by (job) (sum by (job, instance) (jvm_memory_limit_bytes{'+JOB+',jvm_memory_type="heap"}))','{{job}} (limite)')],"bytes")
board.chart("Temps passé à libérer la mémoire",[('sum by (job) (rate(jvm_gc_duration_seconds_sum{'+JOB+'}[5m]))','{{job}}')],"percentunit")
board.chart("Connexions à la base",[('sum by (job) (io_openliberty_connection_pool_connection_count{'+JOB+'})','{{job}}'),
          ('sum by (job) (io_openliberty_connection_pool_connection_free{'+JOB+'})','{{job}} (libres)')],"short")
board.chart("Fils d'exécution du serveur",[('sum by (job) (io_openliberty_threadpool_active_threads{'+JOB+'})','{{job}} (actifs)'),
          ('sum by (job) (io_openliberty_threadpool_size{'+JOB+'})','{{job}}')],"short")
board.save()

board = Dashboard("citelibre-keycloak","CiteLibre : Keycloak","Connexion des usagers et des agents")
JOB = 'job="keycloak"'
board.chart("Requêtes par minute",[('sum by (outcome) (rate(http_server_requests_seconds_count{'+JOB+'}[5m])) * 60','{{outcome}}')],"short")
board.chart("Temps de réponse moyen",[('sum(rate(http_server_requests_seconds_sum{'+JOB+'}[5m])) / sum(rate(http_server_requests_seconds_count{'+JOB+'}[5m]))','moyenne')],"s")
board.chart("Connexions des utilisateurs, par heure",[('sum by (realm, error) (increase(keycloak_user_events_total{'+JOB+',event="login"}[1h]))','{{realm}} {{error}}')],"short",
          desc="Les échecs portent leur cause")
board.chart("Mémoire Java utilisée",[('sum by (pod) (jvm_memory_used_bytes{'+JOB+',area="heap"})','{{pod}}'),
          ('sum by (pod) (jvm_memory_max_bytes{'+JOB+',area="heap"} > 0)','{{pod}} (limite)')],"bytes")
board.chart("Connexions à la base",[('sum(agroal_active_count{'+JOB+'})','actives'),
          ('sum(agroal_available_count{'+JOB+'})','libres')],"short")
board.save()

board = Dashboard("citelibre-databases","CiteLibre : bases de données","MariaDB, Elasticsearch et Solr")
board.row("MariaDB")
board.chart("Connexions",[('mysql_global_status_threads_connected','ouvertes'),
          ('mysql_global_variables_max_connections','limite')],"short")
board.chart("Requêtes par seconde",[('rate(mysql_global_status_queries[5m])','requêtes'),
          ('rate(mysql_global_status_slow_queries[5m])','lentes')],"short")
board.row("Elasticsearch")
board.add("stat","État",6,8,[('sum by (color) (elasticsearch_cluster_health_status == 1)','{{color}}')],
          desc="yellow est normal avec un seul nœud",
          opts={**TILES,"textMode":"name"},
          defaults={"thresholds":thresholds((None,"green"))},
          overrides=[{"matcher":{"id":"byName","options":c},"properties":[{"id":"color","value":{"mode":"fixed","fixedColor":e}}]} for c,e in (("red","red"),("yellow","yellow"),("green","green"))])
board.chart("Mémoire Java utilisée",[('max(elasticsearch_jvm_memory_used_bytes{area="heap"})','utilisée'),
          ('max(elasticsearch_jvm_memory_max_bytes{area="heap"})','limite')],"bytes",w=9)
board.chart("Taille des index",[('sum(elasticsearch_indices_store_size_bytes)','index')],"bytes",w=9)
board.row("Solr")
board.chart("Documents indexés",[('sum by (core) (solr_metrics_core_searcher_documents{item="numDocs"})','{{core}}')],"short")
board.chart("Mémoire Java utilisée",[('sum(solr_metrics_jvm_memory_heap_bytes{item="used"})','utilisée'),
          ('sum(solr_metrics_jvm_memory_heap_bytes{item="max"})','limite')],"bytes")
board.save()

service = [{"name":"service","label":"Service","type":"query","datasource":LOKI,"query":{"label":"service_name","stream":"","type":1,"refId":"service"},"refresh":2,"sort":1,"multi":True,"includeAll":True,"allValue":".+","current":{"text":["All"],"value":["$__all"]}}]
# source="" leaves out the second copy of the logs of the applications, see ../alloy/config.alloy
LOGS = '{service_name=~"$service", source=""}'
ERRORS = LOGS + ' | detected_level=~"error|critical|fatal"'
# fields already in the message, for the panels that show lines
QUIET = " | drop cause, scope_name, thread_name, io_openliberty_message_id"
# read in the logs: Open Liberty (26.0.0.11) never sends the trace of a page that ends with an exception
FAILURES = LOGS + ' |= "SRVE0777E" | regexp `^SRVE0777E[^\\n]*\\n\\s*(?P<cause>[^\\n]+)` | line_format "{{.service_name}} : {{or .cause __line__}}"' + QUIET
LINES = {"showTime":True,"wrapLogMessage":True,"enableLogDetails":True,"sortOrder":"Descending","dedupStrategy":"none"}
TRACES = [{"id":"organize","options":{"excludeByName":{"traceService":True}}}]
COLUMNS = [{"matcher":{"id":"byName","options":name},"properties":[{"id":"displayName","value":label},{"id":"custom.width","value":width}]}
           for name,label,width in (("traceID","Trace",260),("startTime","Heure",180),("traceName","Page",None),("traceDuration","Durée",100))]
board = Dashboard("citelibre-logs","CiteLibre : journaux et traces","Les messages des services et le détail des pages. Peut contenir des données personnelles",service)
board.chart("Erreurs dans les journaux, par minute",[('sum by (service_name) (count_over_time('+ERRORS+' [5m])) / 5','{{service_name}}')],"short",w=16,h=7,source=LOKI)
board.chart("Mails non envoyés, par heure",[('sum by (service_name) (increase(citelibre_mail_errors_total[1h]))','{{service_name}}')],"short",w=8,h=7,
          desc="Toutes les applications. Vide quand tout va bien",noValue="0")
board.add("logs","Pages en erreur",24,8,[(FAILURES,'')],
          desc="La cause de chaque page en échec. Ouvrir une ligne, puis « Loki », montre tous les messages de la même demande",opts=LINES,source=LOKI)
board.add("table","Pages de plus d'une seconde",24,6,[('{ resource.service.name =~ "$service" && nestedSetParent < 0 && duration > 1s }','')],
          desc="Cliquer sur l'identifiant ouvre la trace",transf=TRACES,overrides=COLUMNS,source=TEMPO)
board.add("logs","Messages d'erreur",24,11,[(ERRORS + QUIET,'')],
          desc="Ouvrir une ligne, puis « Tempo », mène à la page, et « Loki » aux autres messages de la même demande",opts=LINES,source=LOKI)
board.add("logs","Tous les messages",24,11,[(LOGS + QUIET,'')],opts=LINES,source=LOKI)
board.save()
