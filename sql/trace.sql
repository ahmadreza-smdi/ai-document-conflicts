-- Deliberately expand the join to inspect how often one reply gets counted.
-- Count by the full key, even though this release has one run per request.
SELECT r.system_name, r.request_type, r.run_id, r.case_id, c.kind, r.grade,
       COUNT(DISTINCT e.document_name) AS documents, COUNT(*) AS passage_rows
FROM replies AS r
JOIN cases AS c USING (case_id)
JOIN evidence AS e USING (case_id)
GROUP BY r.system_name, r.request_type, r.run_id, r.case_id, c.kind, r.grade
ORDER BY r.request_type, r.system_name, r.run_id, r.case_id;
