-- Migration: Add submission tracking fields to leads table
-- Date: 2026-01-02
-- Description: Adds submission_count and last_submission_at columns to track lead resubmissions

BEGIN;

-- Add submission_count column
ALTER TABLE leads 
ADD COLUMN submission_count INTEGER NOT NULL DEFAULT 1;

-- Add last_submission_at column
ALTER TABLE leads 
ADD COLUMN last_submission_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW();

-- Update existing rows to set last_submission_at from created_at
UPDATE leads 
SET last_submission_at = created_at 
WHERE last_submission_at = NOW();

COMMIT;
