-- Empty database: Keycloak creates its tables at the first start, then the realms of
-- bundlebee/resources/keycloak/realms/. No dump here: it would publish private keys, secrets and accounts.
-- One collation for the database and all its tables: the Keycloak upgrades fail when they differ
ALTER DATABASE CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_520_ci;
