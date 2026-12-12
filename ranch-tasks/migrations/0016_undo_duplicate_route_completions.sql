-- Repair: on Dec 10 and Dec 11 a feed route completed itself on its last stop
-- and was then marked complete again seconds later, which completed the NEXT
-- run with no stops checked and pushed each route a run ahead. Put the due
-- dates back and remove those two empty completions. Each step only runs if
-- the data is still exactly as found, so it is a no-op once fixed or changed.

UPDATE tasks SET due_date = '2026-12-14', updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
  WHERE id = 12 AND title = 'M-W-F feed route' AND due_date = '2026-12-16'
    AND EXISTS (SELECT 1 FROM completions WHERE id = 132 AND task_id = 12 AND due_date = '2026-12-14');

UPDATE tasks SET due_date = '2026-12-15', updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
  WHERE id = 13 AND title = 'T-TH feed route' AND due_date = '2026-12-17'
    AND EXISTS (SELECT 1 FROM completions WHERE id = 128 AND task_id = 13 AND due_date = '2026-12-15');

DELETE FROM completions
  WHERE (id = 132 AND task_id = 12 AND due_date = '2026-12-14' AND completed_on = '2026-12-11')
     OR (id = 128 AND task_id = 13 AND due_date = '2026-12-15' AND completed_on = '2026-12-10');
