-- 0005 purchases, payment events, feature flags (ENG-007). TECHNICAL_ARCHITECTURE §4.2, §9; D-ENG-020.
-- Real-money purchases are PHP centavos (D-30) and have their own append-only history (CLAUDE.md §4):
-- purchase_log (every status change) and payment_events (every webhook, exactly as received).

CREATE TABLE feature_flags (
  key        text        PRIMARY KEY,
  enabled    boolean     NOT NULL DEFAULT false,
  updated_at timestamptz NOT NULL DEFAULT now()
);
-- Payments, withdrawals and referral go live only through these flags, which the client (director) controls (CLAUDE.md §4).
INSERT INTO feature_flags (key) VALUES ('payments_enabled'), ('withdrawals_enabled'), ('referral_enabled'), ('pvp_enabled');

CREATE TABLE purchases (
  id               uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  account_id       uuid        NOT NULL REFERENCES accounts (id) ON DELETE RESTRICT,
  sku_id           text        NOT NULL CHECK (sku_id <> ''),
  sku_kind         text        NOT NULL CHECK (sku_kind <> ''),   -- copied from data/skus at purchase time
  target_id        text,                                          -- beast id (tame) or species id (starter); NULL for items
  price_centavos   bigint      NOT NULL CHECK (price_centavos > 0),  -- resolved by the server, never sent by the client
  currency         text        NOT NULL DEFAULT 'PHP' CHECK (currency = 'PHP'),
  status           text        NOT NULL DEFAULT 'created'
                               CHECK (status IN ('created', 'pending', 'paid', 'fulfilled', 'failed', 'expired', 'refunded', 'reversed')),
  provider         text        NOT NULL CHECK (provider <> ''),
  provider_ref     text,
  checkout_url     text,
  expires_at       timestamptz,
  idem_key         uuid        NOT NULL,
  created_at       timestamptz NOT NULL DEFAULT now(),
  updated_at       timestamptz NOT NULL DEFAULT now(),
  paid_at          timestamptz,
  UNIQUE (account_id, idem_key),
  UNIQUE (provider, provider_ref)
);
CREATE INDEX purchases_status_idx ON purchases (status, created_at);
-- One live purchase per target (stops paying twice for the same taming) and one starter Beast per account (PROPOSED, D-ENG-020).
CREATE UNIQUE INDEX purchases_live_target_idx ON purchases (account_id, sku_id, target_id)
  WHERE target_id IS NOT NULL AND status IN ('created', 'pending', 'paid', 'fulfilled');
CREATE UNIQUE INDEX purchases_one_starter_idx ON purchases (account_id)
  WHERE sku_kind = 'starter_beast' AND status IN ('created', 'pending', 'paid', 'fulfilled');

CREATE TABLE purchase_log (
  id          bigserial   PRIMARY KEY,
  purchase_id uuid        NOT NULL REFERENCES purchases (id) ON DELETE RESTRICT,
  from_status text,
  to_status   text        NOT NULL,
  reason      text        NOT NULL CHECK (reason <> ''),
  detail      jsonb       NOT NULL DEFAULT '{}'::jsonb,
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX purchase_log_purchase_idx ON purchase_log (purchase_id, id);

CREATE TABLE payment_events (
  id           bigserial   PRIMARY KEY,
  provider     text        NOT NULL,
  provider_ref text,                       -- NULL when the body could not be parsed
  event_id     text,                       -- the provider's own event id, when known
  raw          text        NOT NULL,       -- the body exactly as received
  signature_ok boolean     NOT NULL,
  outcome      text        NOT NULL,       -- what we did: applied, duplicate, ignored, flagged, bad_signature, unknown_purchase
  received_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX payment_events_ref_idx ON payment_events (provider, provider_ref);

CREATE TRIGGER purchase_log_append_only BEFORE UPDATE OR DELETE ON purchase_log FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER purchase_log_no_truncate BEFORE TRUNCATE ON purchase_log FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER payment_events_append_only BEFORE UPDATE OR DELETE ON payment_events FOR EACH ROW EXECUTE FUNCTION ledger_forbid_mutation();
CREATE TRIGGER payment_events_no_truncate BEFORE TRUNCATE ON payment_events FOR EACH STATEMENT EXECUTE FUNCTION ledger_forbid_mutation();

-- Privileges for the application role (created in 0004). Flags are changed by the owner, never by the app.
GRANT SELECT ON feature_flags TO hiraya_app;
GRANT SELECT, INSERT, UPDATE ON purchases TO hiraya_app;
REVOKE DELETE, TRUNCATE ON purchases FROM hiraya_app;
GRANT SELECT, INSERT ON purchase_log, payment_events TO hiraya_app;
REVOKE UPDATE, DELETE, TRUNCATE ON purchase_log, payment_events FROM hiraya_app;
GRANT USAGE, SELECT ON SEQUENCE purchase_log_id_seq, payment_events_id_seq TO hiraya_app;
