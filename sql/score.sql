-- Ahmadreza Samadi | Run check.sql first and stop if it returns a row.
-- One row per reply. Count passages before joining them to a reply.
WITH source_counts AS (
    SELECT case_id, COUNT(*) AS passages, COUNT(DISTINCT document_name) AS documents
    FROM evidence GROUP BY case_id
), conflict_replies AS (
    SELECT r.system_name, r.request_type, r.run_id, r.case_id, s.documents, s.passages,
           CASE WHEN r.grade = 'WARN' THEN 1 ELSE 0 END AS warned
    FROM replies AS r
    JOIN cases AS c USING (case_id)
    JOIN source_counts AS s USING (case_id)
    WHERE c.kind = 'conflict'
), totals AS (
    SELECT system_name, request_type, run_id,
           SUM(warned) AS clear_replies, COUNT(*) AS replies,
           SUM(warned * documents) AS document_hits, SUM(documents) AS document_rows,
           SUM(warned * passages) AS passage_hits, SUM(passages) AS passage_rows
    FROM conflict_replies
    GROUP BY system_name, request_type, run_id
)
SELECT system_name, request_type, run_id,
       clear_replies, replies, document_hits, document_rows, passage_hits, passage_rows,
       CASE WHEN 10 * clear_replies >= 9 * replies THEN 'yes' ELSE 'no' END AS reply_90,
       CASE WHEN 10 * document_hits >= 9 * document_rows THEN 'yes' ELSE 'no' END AS document_90,
       CASE WHEN 10 * passage_hits >= 9 * passage_rows THEN 'yes' ELSE 'no' END AS passage_90
FROM totals
ORDER BY request_type, system_name, run_id;
