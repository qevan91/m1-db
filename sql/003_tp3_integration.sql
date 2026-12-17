CREATE TABLE stations_carburants_int (
    id                      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    station_id              VARCHAR2(200) NOT NULL,
    code_postal             VARCHAR2(10),
    ville                   VARCHAR2(150),
    code_departement        VARCHAR2(5),
    departement             VARCHAR2(100),
    code_region             VARCHAR2(5),
    region                  VARCHAR2(100),
    prix_gazole             NUMBER(6, 3),
    prix_gazole_maj         TIMESTAMP WITH TIME ZONE,
    prix_e10                NUMBER(6, 3),
    prix_e10_maj            TIMESTAMP WITH TIME ZONE,
    prix_sp98               NUMBER(6, 3),
    prix_sp98_maj           TIMESTAMP WITH TIME ZONE,
    source_payload_hash     VARCHAR2(64) NOT NULL,
    updated_from_run_id     VARCHAR2(100) NOT NULL,
    updated_at              TIMESTAMP WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
    CONSTRAINT uq_stations_carburants_int_clé UNIQUE (station_id)
);

COMMENT ON TABLE stations_carburants_int IS 'Table intégrée et dédupliquée des stations carburants (une ligne par station_id)';
COMMENT ON COLUMN stations_carburants_int.station_id IS 'Clé métier : identifiant unique de la station';
COMMENT ON COLUMN stations_carburants_int.source_payload_hash IS 'Empreinte SHA-256 de la version retenue depuis staging pour garantir l idempotence';