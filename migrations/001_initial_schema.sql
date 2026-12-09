-- 001_initial_schema.sql
-- Modelo de datos del inventario. Una fila de `items` = una unidad fisica.
-- Aplicar en el editor SQL de Supabase (o con psql) una sola vez.

BEGIN;

CREATE TYPE item_status     AS ENUM ('borrador','listo','publicado','reservado','vendido','descartado');
CREATE TYPE item_condition  AS ENUM ('nuevo','excelente','bueno','regular','para_repuestos');
CREATE TYPE channel         AS ENUM ('mercadolibre','instagram','facebook');
CREATE TYPE listing_status  AS ENUM ('pendiente','publicado','error','pausado','cerrado');

-- Bodega central: fuente unica de verdad del inventario
CREATE TABLE items (
    id               BIGSERIAL PRIMARY KEY,
    sku              TEXT UNIQUE NOT NULL,
    category         TEXT NOT NULL,
    platform         TEXT,
    title            TEXT NOT NULL,
    condition        item_condition NOT NULL,
    completeness     TEXT,
    region           TEXT,
    tested_working   BOOLEAN NOT NULL DEFAULT FALSE,
    notes            TEXT,
    list_price_clp   INTEGER CHECK (list_price_clp IS NULL OR list_price_clp > 0),
    status           item_status NOT NULL DEFAULT 'borrador',
    acquired_at      DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_items_status   ON items(status);
CREATE INDEX idx_items_platform ON items(platform);

CREATE TABLE item_images (
    id        BIGSERIAL PRIMARY KEY,
    item_id   BIGINT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    url       TEXT NOT NULL,
    position  SMALLINT NOT NULL DEFAULT 0,
    is_cover  BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE INDEX idx_item_images_item ON item_images(item_id);

-- Una publicacion por item y canal
CREATE TABLE listings (
    id              BIGSERIAL PRIMARY KEY,
    item_id         BIGINT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    channel         channel NOT NULL,
    external_id     TEXT,
    external_url    TEXT,
    status          listing_status NOT NULL DEFAULT 'pendiente',
    published_title TEXT,
    published_body  TEXT,
    price_clp       INTEGER,
    published_at    TIMESTAMPTZ,
    last_error      TEXT,
    UNIQUE (item_id, channel)
);

CREATE INDEX idx_listings_status ON listings(status);

CREATE TABLE sales (
    id             BIGSERIAL PRIMARY KEY,
    item_id        BIGINT NOT NULL REFERENCES items(id),
    channel        channel NOT NULL,
    sold_price_clp INTEGER NOT NULL,
    fee_clp        INTEGER NOT NULL DEFAULT 0,
    shipping_clp   INTEGER NOT NULL DEFAULT 0,
    sold_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Bitacora de ejecuciones: sin esto el pipeline no es auditable
CREATE TABLE pipeline_runs (
    id          BIGSERIAL PRIMARY KEY,
    job_name    TEXT NOT NULL,
    started_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    ok          BOOLEAN,
    details     JSONB
);

CREATE INDEX idx_pipeline_runs_job ON pipeline_runs(job_name, started_at DESC);

-- updated_at automatico
CREATE OR REPLACE FUNCTION set_updated_at() RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_items_updated_at
    BEFORE UPDATE ON items
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- Neto por venta (sin costo de inventario)
CREATE VIEW v_sales_net AS
SELECT s.id, i.sku, i.title, i.platform, s.channel,
       s.sold_price_clp, s.fee_clp, s.shipping_clp,
       s.sold_price_clp - s.fee_clp - s.shipping_clp AS net_clp,
       s.sold_at
FROM sales s
JOIN items i ON i.id = s.item_id;

COMMIT;
