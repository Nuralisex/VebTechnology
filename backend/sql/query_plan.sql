-- Compare the owner/status index with a sequential scan on real task data.
-- Add representative records first; PostgreSQL may correctly prefer a scan on small tables.
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, title, status, priority, created_at
FROM tasks
WHERE owner_id = 1 AND status = 'todo'
ORDER BY created_at DESC, id DESC
LIMIT 20;

-- Check database constraints and the many-to-many join path.
EXPLAIN (ANALYZE, BUFFERS)
SELECT t.id, t.title, tag.name
FROM tasks AS t
JOIN task_tags AS link ON link.task_id = t.id
JOIN tags AS tag ON tag.id = link.tag_id
WHERE t.owner_id = 1;
