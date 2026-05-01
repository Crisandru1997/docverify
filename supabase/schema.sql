-- Tabla principal de resultados de análisis DocVerify
CREATE TABLE analyses (
  id          UUID         PRIMARY KEY,
  filename    TEXT         NOT NULL,
  filesize    TEXT,
  filetype    TEXT,
  pages       INTEGER,
  score       INTEGER,
  scanned     TEXT,
  critical    JSONB        DEFAULT '[]'::jsonb,
  warnings    JSONB        DEFAULT '[]'::jsonb,
  ok          JSONB        DEFAULT '[]'::jsonb,
  meta        JSONB        DEFAULT '[]'::jsonb,
  raw         JSONB        DEFAULT '[]'::jsonb,
  created_at  TIMESTAMPTZ  DEFAULT NOW()
);
