
-- PIPELINE METADATA
-- Database: retail_dw
-- Purpose: Track incremental extraction progress

CREATE SCHEMA IF NOT EXISTS metadata;

CREATE TABLE IF NOT EXISTS metadata.pipeline_watermarks (
    table_name TEXT PRIMARY KEY,
    last_watermark TIMESTAMPTZ,
    last_run_at TIMESTAMPTZ,
    rows_processed BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (rows_processed >= 0)
);
