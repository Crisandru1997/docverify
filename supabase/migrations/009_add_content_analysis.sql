ALTER TABLE analyses
  ADD COLUMN IF NOT EXISTS content_analysis JSONB;
