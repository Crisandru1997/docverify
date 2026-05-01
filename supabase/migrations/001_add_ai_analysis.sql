-- Agrega columna para almacenar resultados del análisis de Veryfi
ALTER TABLE analyses ADD COLUMN ai_analysis JSONB DEFAULT NULL;
