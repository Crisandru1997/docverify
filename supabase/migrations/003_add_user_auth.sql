-- Vincula análisis a usuarios autenticados de Supabase Auth
ALTER TABLE analyses
  ADD COLUMN IF NOT EXISTS user_id UUID REFERENCES auth.users(id) ON DELETE SET NULL;

-- Índice para la consulta de conteo mensual por usuario (backend /upload)
CREATE INDEX IF NOT EXISTS analyses_user_month_idx
  ON analyses (user_id, created_at)
  WHERE user_id IS NOT NULL;

-- Permite a usuarios autenticados leer solo sus propias filas (frontend ProfileScreen)
CREATE POLICY "users_select_own" ON analyses
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id);
