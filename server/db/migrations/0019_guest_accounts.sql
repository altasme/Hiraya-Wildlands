-- 0019 guest accounts (D-ENG-067, director decision KI-ENG-060). Throwaway browser-prototype accounts are labelled, not privileged: the flag changes no rule.
-- The API only lets a registration that declares itself a guest use the reserved guest email domain, and refuses that domain otherwise.
ALTER TABLE accounts ADD COLUMN is_guest boolean NOT NULL DEFAULT false;
-- Accounts that already used the guest domain before the flag existed (staging databases).
UPDATE accounts SET is_guest = true WHERE email LIKE '%@guest.hiraya.test';
