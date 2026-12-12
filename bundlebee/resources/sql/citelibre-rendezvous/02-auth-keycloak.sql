-- Keycloak authentication: upserts, the dump may already hold these plugin statuses
INSERT INTO core_datastore VALUES ('core.plugins.status.mylutece-database.installed', 'false') ON DUPLICATE KEY UPDATE entity_value = VALUES(entity_value);

INSERT INTO core_datastore VALUES ('core.plugins.status.adminauthenticationoauth2.installed', 'true') ON DUPLICATE KEY UPDATE entity_value = VALUES(entity_value);
INSERT INTO core_datastore VALUES ('core.plugins.status.mylutece-oauth2.installed', 'true') ON DUPLICATE KEY UPDATE entity_value = VALUES(entity_value);
INSERT INTO core_datastore VALUES ('core.plugins.status.oauth2.installed', 'true') ON DUPLICATE KEY UPDATE entity_value = VALUES(entity_value);
