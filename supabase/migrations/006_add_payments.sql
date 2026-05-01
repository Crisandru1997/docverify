CREATE TABLE payments (
  id          UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     UUID         REFERENCES auth.users(id) ON DELETE CASCADE,
  amount      INTEGER      NOT NULL,
  currency    TEXT         NOT NULL DEFAULT 'CLP',
  status      TEXT         NOT NULL DEFAULT 'paid',
  description TEXT,
  flow_order  TEXT,
  created_at  TIMESTAMPTZ  DEFAULT NOW()
);

ALTER TABLE payments ENABLE ROW LEVEL SECURITY;

CREATE POLICY "users_read_own_payments" ON payments
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id);
