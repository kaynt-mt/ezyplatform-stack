# EzyERP operational-asset runtime cross-check — parent-only

**Status:** DONE_WITH_CONCERNS (parent-only)  
**Date:** 2026-12-13

Independent runtime lanes were not available; prior child-session creation attempts in this workflow were quota-blocked. This document therefore does **not** claim independent cross-check. It records the parent spot-check of decisive runtime evidence before publication.

| claim | parent spot-check result | verdict |
|---|---|---|
| fresh schema + alter conflict | exact scratch replay produced `ERROR 1060 (42S21) at line 17: Duplicate column name 'sellable'`; scratch DB dropped | confirmed |
| default allocation bypasses confirmation | fixture item `NONE`, asset directly `IN_USE` | confirmed |
| enabled confirmation creates pending state | fixture item `PENDING`, asset `PENDING_CONFIRMATION` | confirmed positive control |
| rejection reverses allocation | refuted: item became `REJECTED`, asset stayed `PENDING_CONFIRMATION` assigned to employee | defect confirmed |
| cross-branch scan accepted | branch-B asset scanned into branch-A count as `SURPLUS` | defect confirmed |
| draft resolution is enough | generated draft `DC26000001` could not complete (`assetBranchMismatch`), but count item stayed `DOCUMENT_CREATED` | audit defect confirmed |

No secrets, tokens, password hashes, QR bearer tokens or private environment data are included.
