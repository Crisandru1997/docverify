CREATE TABLE subscriptions (
  user_id               UUID        PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  plan                  TEXT        NOT NULL DEFAULT 'free',
  flow_customer_id      TEXT,
  flow_subscription_id  TEXT,
  status                TEXT        NOT NULL DEFAULT 'inactive',
  current_period_end    TIMESTAMPTZ,
  created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE subscriptions ENABLE ROW LEVEL SECURITY;

-- Usuarios autenticados pueden leer su propia suscripción desde el frontend
CREATE POLICY "users_read_own_sub" ON subscriptions
  FOR SELECT TO authenticated
  USING (auth.uid() = user_id);
