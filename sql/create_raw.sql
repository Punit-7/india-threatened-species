-- Run once: psql -f sql/create_raw.sql
create schema if not exists raw;

-- One row per species in the India list (all categories).
create table if not exists raw.india_list (
    assessment_id bigint primary key,
    sis_taxon_id bigint not null,
    scientific_name text not null,
    category text not null,
    year_published int,
    latest boolean,
    possibly_extinct boolean,
    url text,
    loaded_at timestamptz not null default now()
);

-- One row per full assessment. The whole API answer is kept as jsonb.
create table if not exists raw.assessments (
    assessment_id   bigint primary key,
    sis_taxon_id    bigint not null,
    category        text   not null,
    n_threats       int    not null,
    has_threat_text boolean not null,
    payload         jsonb  not null,
    loaded_at       timestamptz not null default now()
);

-- Rows that failed a check, and why.
create table if not exists raw.rejects (
    source    text not null,
    row_key   text,
    reason    text not null,
    raw_row   text,
    loaded_at timestamptz not null default now()
);

-- One row per load, so we know which Red List version is in the database.
create table if not exists raw.load_log (
    red_list_version text not null,
    list_rows        int  not null,
    assessment_rows  int  not null,
    rejected_rows    int  not null,
    loaded_at        timestamptz not null default now()
);
