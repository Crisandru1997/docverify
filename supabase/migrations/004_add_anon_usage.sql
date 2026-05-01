-- Tabla para rastrear análisis de usuarios anónimos por IP
CREATE TABLE IF NOT EXISTS anon_usage (
  ip         TEXT        PRIMARY KEY,
  count      INTEGER     NOT NULL DEFAULT 0,
  first_seen TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_seen  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Solo el backend (service role) escribe aquí
ALTER TABLE anon_usage ENABLE ROW LEVEL SECURITY;

-- Upsert atómico para evitar race conditions al incrementar el contador
CREATE OR REPLACE FUNCTION increment_anon_usage(p_ip TEXT)
RETURNS void LANGUAGE sql SECURITY DEFINER AS $$
  INSERT INTO anon_usage (ip, count, first_seen, last_seen)
  VALUES (p_ip, 1, NOW(), NOW())
  ON CONFLICT (ip) DO UPDATE
    SET count     = anon_usage.count + 1,
        last_seen = NOW();
$$;
