-- Table des lignes rejetées lors de la vérification (Tâche 1 du TP3)
CREATE TABLE carburants_rejets (
    id              NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source          VARCHAR2(100) NOT NULL,
    endpoint        VARCHAR2(500) NOT NULL,
    external_id     VARCHAR2(200),
    rejected_at     TIMESTAMP WITH TIME ZONE DEFAULT SYSTIMESTAMP NOT NULL,
    run_id          VARCHAR2(100) NOT NULL,
    raison_rejet    VARCHAR2(1000) NOT NULL,
    payload         CLOB NOT NULL
);

COMMENT ON TABLE carburants_rejets IS 'Enregistrements rejetés par les règles de qualité avant validation en staging';
COMMENT ON COLUMN carburants_rejets.id IS 'Identifiant technique du rejet';
COMMENT ON COLUMN carburants_rejets.source IS 'Nom de la source';
COMMENT ON COLUMN carburants_rejets.endpoint IS 'URL ou origine du lot vérifié';
COMMENT ON COLUMN carburants_rejets.external_id IS 'Identifiant station si présent (peut être NULL si manquant/invalide)';
COMMENT ON COLUMN carburants_rejets.rejected_at IS 'Horodatage du rejet';
COMMENT ON COLUMN carburants_rejets.run_id IS 'Identifiant de l exécution ayant détecté le rejet';
COMMENT ON COLUMN carburants_rejets.raison_rejet IS 'Motif(s) détaillé(s) du rejet (règle(s) non respectée(s))';
COMMENT ON COLUMN carburants_rejets.payload IS 'Donnée brute conservée telle quelle (CLOB pour accepter même un JSON malformé ou atypique)';