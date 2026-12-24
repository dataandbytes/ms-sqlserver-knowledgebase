---
topic: SQL Server 2025 : VECTOR data type, VECTOR_DISTANCE, DiskANN vector index
keywords: [SQL Server 2025, VECTOR, VECTOR_DISTANCE, VECTOR_SEARCH, DiskANN, vector index, ANN, approximate nearest neighbor, embedding, cosine similarity, AI]
use_when: Storing and searching embedding vectors in SQL Server 2025+ for semantic search or AI similarity queries.
---

# SQL Server 2025: Vector Search

```sql 2025
-- VECTOR data type: store embedding vectors
CREATE TABLE dbo.ProductEmbeddings (
    ProductID INT         NOT NULL PRIMARY KEY,
    Embedding VECTOR(768) NOT NULL   -- 768-dimension (text-embedding-3-small returns 1536 unless you request 768)
);

-- Insert an embedding (JSON array format)
INSERT INTO dbo.ProductEmbeddings (ProductID, Embedding)
VALUES (42, '[0.012, -0.034, 0.891, ...]');

-- Vector similarity search: cosine distance (lower = more similar)
DECLARE @queryVector NVARCHAR(MAX) = '[0.015, -0.031, 0.887, ...]';
SELECT TOP 10
    pe.ProductID,
    VECTOR_DISTANCE('cosine', pe.Embedding, CAST(@queryVector AS VECTOR(768))) AS distance
FROM dbo.ProductEmbeddings pe
ORDER BY distance ASC;

-- Supported metrics: 'cosine', 'dot' (dot product), 'euclidean'

-- DiskANN vector index: approximate nearest neighbor (ANN), a preview feature in SQL Server 2025
ALTER DATABASE SCOPED CONFIGURATION SET PREVIEW_FEATURES = ON;
GO
CREATE VECTOR INDEX IX_ProductEmbeddings_Vector
    ON dbo.ProductEmbeddings (Embedding)
    WITH (METRIC = 'cosine', TYPE = 'diskann');
GO

-- Only VECTOR_SEARCH uses the index; VECTOR_DISTANCE always scans every row
DECLARE @qv VECTOR(768) = '[0.015, -0.031, 0.887, ...]';   -- variables do not survive GO
-- Azure SQL Database drops TOP_N and uses SELECT TOP (10) WITH APPROXIMATE instead
SELECT pe.ProductID, s.distance
FROM VECTOR_SEARCH(
        TABLE = dbo.ProductEmbeddings AS pe,
        COLUMN = Embedding,
        SIMILAR_TO = @qv,
        METRIC = 'cosine',
        TOP_N = 10
     ) AS s
ORDER BY s.distance;

-- JSON_PATH_EXISTS is 2022+; JSON_OBJECTAGG is new in 2025
SELECT JSON_PATH_EXISTS(Payload, '$.customer.address.city') AS has_city
FROM Logs.Events;

SELECT JSON_OBJECTAGG(ProductID: Name) AS product_map
FROM Production.Product WHERE IsActive = 1;
```

**Key rules:**
- `VECTOR_DISTANCE` always performs an exact brute-force scan, even when a vector index exists : accurate but O(n). For large tables, create a DiskANN index and query it with `VECTOR_SEARCH`.
- Vector indexes are in preview in SQL Server 2025: enable `PREVIEW_FEATURES` first. The table needs a single-column `INT` clustered primary key and becomes read-only while the index exists, so load the data before creating it.
- `VECTOR_SEARCH` in SQL Server 2025 applies `WHERE` after finding the nearest `TOP_N` rows, so a selective filter can return fewer rows than expected. Raise `TOP_N` to compensate.
- DiskANN returns approximate results : a small fraction of the true nearest neighbors may be missed. Acceptable for semantic search; not for exact matching.
- The `VECTOR` type stores each dimension as a 4-byte float internally. A 768-dimension vector occupies ~3 KB per row.
- Combine vector search with standard SQL predicates: `WHERE CategoryID = 3 ORDER BY VECTOR_DISTANCE(...)` : the engine applies the filter first, then ranks by distance.
