CREATE TABLE contact_messages (
  id         UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
  name       TEXT         NOT NULL,
  email      TEXT         NOT NULL,
  subject    TEXT,
  message    TEXT         NOT NULL,
  created_at TIMESTAMPTZ  DEFAULT NOW()
);
