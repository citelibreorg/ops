-- Mail server of Keycloak (address check, lost password): the citelibre.mail.* placeholders, resolved at deployment
INSERT INTO `REALM_SMTP_CONFIG` (`REALM_ID`, `NAME`, `VALUE`)
SELECT r.`ID`, c.`NAME`, c.`VALUE` FROM `REALM` r JOIN (
  SELECT 'host' AS `NAME`, '{{citelibre.mail.server}}' AS `VALUE`
  UNION SELECT 'port', '{{citelibre.mail.port}}'
  UNION SELECT 'from', '{{citelibre.mail.from}}'
  UNION SELECT 'fromDisplayName', 'CiteLibre'
  UNION SELECT 'starttls', '{{citelibre.mail.starttls}}'
  UNION SELECT 'ssl', 'false'
  UNION SELECT 'auth', IF('{{citelibre.mail.username:-}}' = '', 'false', 'true')
  UNION SELECT 'user', '{{citelibre.mail.username:-}}'
  UNION SELECT 'password', '{{citelibre.mail.password:-}}'
) c WHERE r.`NAME` IN ('citelibre_frontoffice', 'citelibre_backoffice');
