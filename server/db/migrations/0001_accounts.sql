-- 0001 accounts, sessions, tamers (ENG-004a). TECHNICAL_ARCHITECTURE §4.2, §13.
-- Money is never stored here; see 0003_ledgers.sql.
CREATE EXTENSION IF NOT EXISTS citext;

CREATE TABLE accounts (
  id                  uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  email               citext      NOT NULL UNIQUE CHECK (char_length(email) BETWEEN 3 AND 254),
  password_hash       text        NOT NULL CHECK (password_hash <> ''),
  status              text        NOT NULL DEFAULT 'active'
                                  CHECK (status IN ('active', 'suspended', 'closed')),
  -- Account verification for withdrawals; the method is TBD (Q-A1), so only the state is stored.
  verification_status text        NOT NULL DEFAULT 'unverified'
                                  CHECK (verification_status IN ('unverified', 'pending', 'verified', 'rejected')),
  created_at          timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE sessions (
  id          uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id  uuid        NOT NULL REFERENCES accounts (id) ON DELETE CASCADE,
  token_hash  bytea       NOT NULL UNIQUE,  -- hash of the refresh token; the raw token is never stored
  expires_at  timestamptz NOT NULL,
  revoked_at  timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX sessions_account_idx ON sessions (account_id);

CREATE TABLE tamers (
  id                  uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id          uuid        NOT NULL UNIQUE REFERENCES accounts (id) ON DELETE RESTRICT,
  -- GDD §3.2: unique, 3-16 characters. Profanity filtering is done by the API (TR).
  name                citext      NOT NULL UNIQUE CHECK (char_length(name) BETWEEN 3 AND 16),
  appearance          jsonb       NOT NULL DEFAULT '{}'::jsonb,
  region_id           text        NOT NULL,
  pos_x               integer     NOT NULL,
  pos_y               integer     NOT NULL,
  last_trainer_center text,
  created_at          timestamptz NOT NULL DEFAULT now()
);
