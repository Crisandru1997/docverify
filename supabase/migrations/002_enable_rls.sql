-- Habilita Row Level Security en la tabla analyses.
-- El backend usa la service role key (bypass RLS), así que esto
-- solo bloquea acceso directo desde clientes con la anon key.
ALTER TABLE analyses ENABLE ROW LEVEL SECURITY;

-- Deniega todo acceso anónimo directo (select, insert, update, delete).
-- Todos los accesos deben pasar por el backend Flask.
CREATE POLICY "deny_anon_access" ON analyses
  AS RESTRICTIVE
  TO anon
  USING (false)
  WITH CHECK (false);
