-- 0018 onboarding state (D-ENG-062; guided_first_battle_spec.md G1, G5). Per-account, server side only.
-- `wild_resolved`: habitat wild encounters that ended (win, capture, loss, flee, idle expiry); it drives the early level band.
-- `guided_state` / `guided_attempts`: the guided first fight (pending -> done | skipped after max_attempts unsuccessful tries).
ALTER TABLE tamer_world
  ADD COLUMN wild_resolved   integer NOT NULL DEFAULT 0 CHECK (wild_resolved >= 0),
  ADD COLUMN guided_state    text    NOT NULL DEFAULT 'pending' CHECK (guided_state IN ('pending', 'done', 'skipped')),
  ADD COLUMN guided_attempts integer NOT NULL DEFAULT 0 CHECK (guided_attempts >= 0);
