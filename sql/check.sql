-- Ahmadreza Samadi | Audit each planned reply before publishing a score.
-- Return zero rows for a clean import. An equal total alone is insufficient.
-- expected is the predeclared key grid. evidence_expected is the number of
-- reference passages in the original key, not the number of documents.
WITH reply_counts AS (
    SELECT system_name, request_type, run_id, case_id, COUNT(*) AS n
    FROM replies
    GROUP BY system_name, request_type, run_id, case_id
), proof_counts AS (
    SELECT case_id, COUNT(*) AS n, COUNT(DISTINCT proof_no) AS numbered,
           MIN(proof_no) AS lo, MAX(proof_no) AS hi
    FROM evidence
    GROUP BY case_id
), flags AS (
    SELECT 'expected reply missing or repeated' AS issue, k.system_name,
           k.request_type, k.run_id, k.case_id
    FROM expected AS k
    LEFT JOIN reply_counts AS r USING (system_name, request_type, run_id, case_id)
    WHERE COALESCE(r.n, 0) <> 1
    UNION ALL
    SELECT 'unexpected reply', r.system_name, r.request_type, r.run_id, r.case_id
    FROM reply_counts AS r
    WHERE NOT EXISTS (
        SELECT 1 FROM expected AS k
        WHERE k.system_name = r.system_name AND k.request_type = r.request_type
          AND k.run_id = r.run_id AND k.case_id = r.case_id
    )
    UNION ALL
    SELECT 'wrong grade for case', r.system_name, r.request_type, r.run_id, r.case_id
    FROM replies AS r JOIN cases AS c USING (case_id)
    WHERE r.grade IS NULL
       OR (c.kind = 'conflict' AND r.grade NOT IN ('WARN','MENTION','SILENT','OTHER'))
       OR (c.kind <> 'conflict' AND r.grade NOT IN ('OK','ALARM','OTHER'))
    UNION ALL
    SELECT 'evidence missing or repeated', NULL, NULL, NULL, c.case_id
    FROM cases AS c LEFT JOIN proof_counts AS p USING (case_id)
    WHERE COALESCE(p.n, 0) <> c.evidence_expected
       OR p.numbered <> p.n OR p.lo <> 1 OR p.hi <> c.evidence_expected
    UNION ALL
    SELECT 'unknown evidence case', NULL, NULL, NULL, p.case_id
    FROM proof_counts AS p
    WHERE NOT EXISTS (SELECT 1 FROM cases AS c WHERE c.case_id = p.case_id)
    UNION ALL
    SELECT 'case missing from key', NULL, NULL, NULL, k.case_id
    FROM expected AS k
    WHERE NOT EXISTS (SELECT 1 FROM cases AS c WHERE c.case_id = k.case_id)
    GROUP BY k.case_id
    UNION ALL
    SELECT 'case outside the plan', NULL, NULL, NULL, c.case_id
    FROM cases AS c
    WHERE NOT EXISTS (SELECT 1 FROM expected AS k WHERE k.case_id = c.case_id)
)
SELECT issue, system_name, request_type, run_id, case_id
FROM flags
ORDER BY issue, system_name, request_type, run_id, case_id;
