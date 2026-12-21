-- 0009 capture to collection (ENG-015). GDD §5.5: a captured Beast joins the collection as `captured`.
-- `source_battle_id` makes the capture idempotent: one battle can create at most one Beast, whatever is retried.
ALTER TABLE beasts ADD COLUMN source_battle_id uuid UNIQUE REFERENCES battles (id) ON DELETE RESTRICT;
