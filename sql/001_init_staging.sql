-- Table brute des réponses de l'API carburants (couche staging)
CREATE TABLE carburants_raw (
    id              NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source          VARCHAR2(100) NOT NULL,
    endpoint        VARCHAR2(500) NOT NULL,
    external_id     VARCHAR2(200) NOT NULL,
    ingested_at     TIMESTAMP WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
    run_id          VARCHAR2(100) NOT NULL,
    payload         JSON NOT NULL,
    payload_hash    VARCHAR2(64) NOT NULL,
    CONSTRAINT uq_carburants_raw UNIQUE (source, external_id, payload_hash)
);

COMMENT ON TABLE carburants_raw IS 'Données brutes issues de l API carburants (une ligne par objet validé)';
COMMENT ON COLUMN carburants_raw.id IS 'Identifiant technique interne de la ligne en staging';
COMMENT ON COLUMN carburants_raw.source IS 'Nom de la source (ex. data-gouv-carburants)';
COMMENT ON COLUMN carburants_raw.endpoint IS 'URL appelée sans secret';
COMMENT ON COLUMN carburants_raw.external_id IS 'Identifiant métier de la station dans la source (champ id du JSON)';
COMMENT ON COLUMN carburants_raw.ingested_at IS 'Horodatage d insertion en staging';
COMMENT ON COLUMN carburants_raw.run_id IS 'Identifiant unique de l exécution du script';
COMMENT ON COLUMN carburants_raw.payload IS 'Objet JSON brut renvoyé par l API';
COMMENT ON COLUMN carburants_raw.payload_hash IS 'Empreinte SHA-256 canonique du payload pour éviter les doublons';