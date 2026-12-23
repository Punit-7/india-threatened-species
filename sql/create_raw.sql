-- Run once: psql -f sql/create_raw.sql
create schema if not exists raw;
create schema if not exists ai;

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

-- Every AI answer, so results can be checked and repeated.
create table if not exists ai.llm_outputs (
    item_id        bigint not null,       -- assessment_id
    task           text   not null,       -- e.g. 'threat_tags'
    model          text   not null,       -- e.g. 'llama3.2:3b' or 'keyword_rules'
    prompt_version text   not null,       -- e.g. 'v1_bare'
    prompt         text   not null,
    raw_output     text   not null,       -- exactly what came back
    parsed_ok      boolean not null,      -- false if the answer was not valid JSON
    codes          int[],                 -- the threat codes we read from the answer
    created_at     timestamptz not null default now(),
    primary key (item_id, task, model, prompt_version)
);