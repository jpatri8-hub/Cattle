-- v17: a task can be assigned to more than one person (e.g. Paul and Garrett).
-- tasks.assigned_to stays as the first assignee for older code paths; this
-- table is the full list.
CREATE TABLE IF NOT EXISTS task_assignees (
  task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  PRIMARY KEY (task_id, user_id)
);
CREATE INDEX IF NOT EXISTS idx_task_assignees_user ON task_assignees(user_id);

INSERT OR IGNORE INTO task_assignees (task_id, user_id)
  SELECT id, assigned_to FROM tasks WHERE assigned_to IS NOT NULL;
