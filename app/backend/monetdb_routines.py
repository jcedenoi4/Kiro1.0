"""Rutinas almacenadas para MonetDB.

Este modulo centraliza las funciones y procedimientos que reemplazan consultas
SQL largas embebidas en el codigo Python.
"""

REVIEW_ROUTINES = [
    """
    CREATE OR REPLACE FUNCTION vt_reviews(p_limite INT, p_offset INT)
    RETURNS TABLE (
        id_review INT,
        vino VARCHAR(500),
        pais VARCHAR(100),
        provincia VARCHAR(100),
        region VARCHAR(100),
        catador VARCHAR(100),
        bodega VARCHAR(200),
        variedad VARCHAR(100),
        designation VARCHAR(300),
        precio_rango VARCHAR(50),
        puntos_rango VARCHAR(50),
        points INT,
        price DOUBLE,
        description VARCHAR(5000)
    )
    BEGIN
        RETURN SELECT
            fr.id_review,
            dv.title        AS vino,
            dp.country      AS pais,
            dprov.province  AS provincia,
            dr.region_1     AS region,
            dc.taster_name  AS catador,
            db.winery       AS bodega,
            dvar.variety    AS variedad,
            ddes.designation,
            dpr.rango       AS precio_rango,
            dpu.rango       AS puntos_rango,
            fr.points,
            fr.price,
            fr.description
        FROM fact_reviews fr
        LEFT JOIN dim_vino        dv    ON fr.id_vino        = dv.id_vino
        LEFT JOIN dim_pais        dp    ON fr.id_pais        = dp.id_pais
        LEFT JOIN dim_provincia   dprov ON fr.id_provincia   = dprov.id_provincia
        LEFT JOIN dim_region      dr    ON fr.id_region      = dr.id_region
        LEFT JOIN dim_catador     dc    ON fr.id_catador     = dc.id_catador
        LEFT JOIN dim_bodega      db    ON fr.id_bodega      = db.id_bodega
        LEFT JOIN dim_variedad    dvar  ON fr.id_variedad    = dvar.id_variedad
        LEFT JOIN dim_designation ddes  ON fr.id_designation = ddes.id_designation
        LEFT JOIN dim_precio      dpr   ON fr.id_precio      = dpr.id_precio
        LEFT JOIN dim_puntos      dpu   ON fr.id_puntos      = dpu.id_puntos
        ORDER BY fr.id_review
        LIMIT 100000;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_search_reviews(p_texto VARCHAR(500), p_limite INT, p_offset INT)
    RETURNS TABLE (
        id_review INT,
        vino VARCHAR(500),
        pais VARCHAR(100),
        provincia VARCHAR(100),
        region VARCHAR(100),
        catador VARCHAR(100),
        bodega VARCHAR(200),
        variedad VARCHAR(100),
        designation VARCHAR(300),
        precio_rango VARCHAR(50),
        puntos_rango VARCHAR(50),
        points INT,
        price DOUBLE,
        description VARCHAR(5000)
    )
    BEGIN
        RETURN SELECT
            fr.id_review,
            dv.title        AS vino,
            dp.country      AS pais,
            dprov.province  AS provincia,
            dr.region_1     AS region,
            dc.taster_name  AS catador,
            db.winery       AS bodega,
            dvar.variety    AS variedad,
            ddes.designation,
            dpr.rango       AS precio_rango,
            dpu.rango       AS puntos_rango,
            fr.points,
            fr.price,
            fr.description
        FROM fact_reviews fr
        LEFT JOIN dim_vino        dv    ON fr.id_vino        = dv.id_vino
        LEFT JOIN dim_pais        dp    ON fr.id_pais        = dp.id_pais
        LEFT JOIN dim_provincia   dprov ON fr.id_provincia   = dprov.id_provincia
        LEFT JOIN dim_region      dr    ON fr.id_region      = dr.id_region
        LEFT JOIN dim_catador     dc    ON fr.id_catador     = dc.id_catador
        LEFT JOIN dim_bodega      db    ON fr.id_bodega      = db.id_bodega
        LEFT JOIN dim_variedad    dvar  ON fr.id_variedad    = dvar.id_variedad
        LEFT JOIN dim_designation ddes  ON fr.id_designation = ddes.id_designation
        LEFT JOIN dim_precio      dpr   ON fr.id_precio      = dpr.id_precio
        LEFT JOIN dim_puntos      dpu   ON fr.id_puntos      = dpu.id_puntos
        WHERE
            UPPER(CAST(fr.id_review AS VARCHAR)) LIKE UPPER(p_texto)
            OR UPPER(dv.title)        LIKE UPPER(p_texto)
            OR UPPER(dp.country)      LIKE UPPER(p_texto)
            OR UPPER(dc.taster_name)  LIKE UPPER(p_texto)
            OR UPPER(db.winery)       LIKE UPPER(p_texto)
            OR UPPER(dvar.variety)    LIKE UPPER(p_texto)
            OR UPPER(CAST(fr.points AS VARCHAR)) LIKE UPPER(p_texto)
            OR UPPER(CAST(fr.price  AS VARCHAR)) LIKE UPPER(p_texto)
        ORDER BY fr.id_review
        LIMIT 100000;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_count_reviews(p_texto VARCHAR(500))
    RETURNS TABLE (total BIGINT)
    BEGIN
        IF p_texto IS NULL OR p_texto = '' THEN
            RETURN SELECT COUNT(*) AS total FROM fact_reviews;
        END IF;

        RETURN SELECT COUNT(*) AS total
        FROM fact_reviews fr
        LEFT JOIN dim_vino      dv   ON fr.id_vino    = dv.id_vino
        LEFT JOIN dim_pais      dp   ON fr.id_pais    = dp.id_pais
        LEFT JOIN dim_catador   dc   ON fr.id_catador = dc.id_catador
        LEFT JOIN dim_bodega    db   ON fr.id_bodega  = db.id_bodega
        LEFT JOIN dim_variedad  dvar ON fr.id_variedad = dvar.id_variedad
        WHERE
            UPPER(CAST(fr.id_review AS VARCHAR)) LIKE UPPER(p_texto)
            OR UPPER(dv.title)       LIKE UPPER(p_texto)
            OR UPPER(dp.country)     LIKE UPPER(p_texto)
            OR UPPER(dc.taster_name) LIKE UPPER(p_texto)
            OR UPPER(db.winery)      LIKE UPPER(p_texto)
            OR UPPER(dvar.variety)   LIKE UPPER(p_texto)
            OR UPPER(CAST(fr.points AS VARCHAR)) LIKE UPPER(p_texto)
            OR UPPER(CAST(fr.price  AS VARCHAR)) LIKE UPPER(p_texto);
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_get_review(p_id_review INT)
    RETURNS TABLE (
        id_review INT,
        id_vino INT,
        id_pais INT,
        id_provincia INT,
        id_region INT,
        id_catador INT,
        id_bodega INT,
        id_variedad INT,
        id_designation INT,
        id_puntos INT,
        id_precio INT,
        points INT,
        price DOUBLE,
        description VARCHAR(5000)
    )
    BEGIN
        RETURN SELECT
            id_review, id_vino, id_pais, id_provincia, id_region,
            id_catador, id_bodega, id_variedad, id_designation,
            id_puntos, id_precio, points, price, description
        FROM fact_reviews
        WHERE id_review = p_id_review;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_update_review(
        p_id_review INT,
        p_points INT,
        p_price DOUBLE,
        p_description VARCHAR(5000)
    )
    BEGIN
        UPDATE fact_reviews
        SET
            points = p_points,
            price = p_price,
            description = p_description,
            id_puntos = CASE
                WHEN p_points IS NULL THEN -1
                WHEN p_points <= 85 THEN 1
                WHEN p_points <= 90 THEN 2
                WHEN p_points <= 95 THEN 3
                ELSE 4
            END,
            id_precio = CASE
                WHEN p_price IS NULL THEN -1
                WHEN p_price <= 20 THEN 1
                WHEN p_price <= 50 THEN 2
                WHEN p_price <= 100 THEN 3
                ELSE 4
            END
        WHERE id_review = p_id_review;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_delete_review(p_id_review INT)
    BEGIN
        DELETE FROM fact_reviews WHERE id_review = p_id_review;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_update_review_full(
        p_id_review INT,
        p_id_vino INT,
        p_id_pais INT,
        p_id_provincia INT,
        p_id_region INT,
        p_id_catador INT,
        p_id_bodega INT,
        p_id_variedad INT,
        p_id_designation INT,
        p_id_puntos INT,
        p_id_precio INT,
        p_points INT,
        p_price DOUBLE,
        p_description VARCHAR(5000)
    )
    BEGIN
        UPDATE fact_reviews
        SET id_vino = p_id_vino,
            id_pais = p_id_pais,
            id_provincia = p_id_provincia,
            id_region = p_id_region,
            id_catador = p_id_catador,
            id_bodega = p_id_bodega,
            id_variedad = p_id_variedad,
            id_designation = p_id_designation,
            id_puntos = p_id_puntos,
            id_precio = p_id_precio,
            points = p_points,
            price = p_price,
            description = p_description
        WHERE id_review = p_id_review;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_insert_review(
        p_id_review INT,
        p_id_vino INT,
        p_id_pais INT,
        p_id_provincia INT,
        p_id_region INT,
        p_id_catador INT,
        p_id_bodega INT,
        p_id_variedad INT,
        p_id_designation INT,
        p_id_puntos INT,
        p_id_precio INT,
        p_points INT,
        p_price DOUBLE,
        p_description VARCHAR(5000)
    )
    BEGIN
        INSERT INTO fact_reviews (
            id_review, id_vino, id_pais, id_provincia, id_region,
            id_catador, id_bodega, id_variedad, id_designation,
            id_puntos, id_precio, points, price, description
        )
        VALUES (
            p_id_review, p_id_vino, p_id_pais, p_id_provincia, p_id_region,
            p_id_catador, p_id_bodega, p_id_variedad, p_id_designation,
            p_id_puntos, p_id_precio, p_points, p_price, p_description
        );
    END
    """,
]


def instalar_rutinas_reviews(cur, log_fn=None) -> None:
    """Instala/actualiza las rutinas de consulta y CRUD de reseñas."""
    for sql in REVIEW_ROUTINES:
        cur.execute(sql)
    if log_fn:
        log_fn("   ✓ Rutinas almacenadas de fact_reviews instaladas")


AUTH_ROUTINES = [
    """
    CREATE OR REPLACE FUNCTION vt_auth_user(p_username VARCHAR(100))
    RETURNS TABLE (
        id_usuario INT,
        username VARCHAR(100),
        password_hash VARCHAR(64),
        nombre VARCHAR(200),
        rol VARCHAR(20),
        activo BOOLEAN
    )
    BEGIN
        RETURN SELECT id_usuario, username, password_hash, nombre, rol, activo
        FROM usuarios
        WHERE username = p_username AND activo = TRUE;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_usuarios()
    RETURNS TABLE (
        id_usuario INT,
        username VARCHAR(100),
        nombre VARCHAR(200),
        email VARCHAR(200),
        rol VARCHAR(20),
        activo BOOLEAN,
        creado_en TIMESTAMP
    )
    BEGIN
        RETURN SELECT id_usuario, username, nombre, email, rol, activo, creado_en
        FROM usuarios
        ORDER BY id_usuario;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_usuario_existe(p_username VARCHAR(100))
    RETURNS TABLE (total BIGINT)
    BEGIN
        RETURN SELECT COUNT(*) AS total FROM usuarios WHERE username = p_username;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_admins_activos()
    RETURNS TABLE (total BIGINT)
    BEGIN
        RETURN SELECT COUNT(*) AS total FROM usuarios WHERE rol = 'Admin' AND activo = TRUE;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_usuario_rol(p_id_usuario INT)
    RETURNS TABLE (rol VARCHAR(20))
    BEGIN
        RETURN SELECT rol FROM usuarios WHERE id_usuario = p_id_usuario;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_sesiones(p_limite INT)
    RETURNS TABLE (
        id_sesion INT,
        username VARCHAR(100),
        ip_address VARCHAR(50),
        exitoso BOOLEAN,
        creado_en TIMESTAMP
    )
    BEGIN
        RETURN SELECT id_sesion, username, ip_address, exitoso, creado_en
        FROM sesiones
        ORDER BY creado_en DESC
        LIMIT 1000;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_registrar_sesion(
        p_id_sesion INT,
        p_id_usuario INT,
        p_username VARCHAR(100),
        p_ip_address VARCHAR(50),
        p_exitoso BOOLEAN
    )
    BEGIN
        INSERT INTO sesiones (id_sesion, id_usuario, username, ip_address, exitoso, creado_en)
        VALUES (p_id_sesion, p_id_usuario, p_username, p_ip_address, p_exitoso, NOW());
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_insert_usuario(
        p_id_usuario INT,
        p_username VARCHAR(100),
        p_password_hash VARCHAR(64),
        p_nombre VARCHAR(200),
        p_email VARCHAR(200),
        p_rol VARCHAR(20)
    )
    BEGIN
        INSERT INTO usuarios (id_usuario, username, password_hash, nombre, email, rol, activo, creado_en)
        VALUES (p_id_usuario, p_username, p_password_hash, p_nombre, p_email, p_rol, TRUE, NOW());
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_update_usuario(
        p_id_usuario INT,
        p_nombre VARCHAR(200),
        p_email VARCHAR(200),
        p_rol VARCHAR(20)
    )
    BEGIN
        UPDATE usuarios SET nombre = p_nombre, email = p_email, rol = p_rol
        WHERE id_usuario = p_id_usuario;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_update_usuario_password(
        p_id_usuario INT,
        p_nombre VARCHAR(200),
        p_email VARCHAR(200),
        p_rol VARCHAR(20),
        p_password_hash VARCHAR(64)
    )
    BEGIN
        UPDATE usuarios
        SET nombre = p_nombre, email = p_email, rol = p_rol, password_hash = p_password_hash
        WHERE id_usuario = p_id_usuario;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_set_usuario_activo(p_id_usuario INT, p_activo BOOLEAN)
    BEGIN
        UPDATE usuarios SET activo = p_activo WHERE id_usuario = p_id_usuario;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_delete_usuario(p_id_usuario INT)
    BEGIN
        DELETE FROM usuarios WHERE id_usuario = p_id_usuario;
    END
    """,
]


CLIENTE_ROUTINES = [
    """
    CREATE OR REPLACE FUNCTION vt_clientes(p_texto VARCHAR(500), p_limite INT, p_offset INT)
    RETURNS TABLE (
        id_cliente INT,
        nombre VARCHAR(200),
        email VARCHAR(200),
        empresa VARCHAR(200),
        telefono VARCHAR(50),
        plan VARCHAR(20),
        estado VARCHAR(20),
        fecha_inicio DATE,
        fecha_vence DATE,
        creado_en TIMESTAMP
    )
    BEGIN
        IF p_texto IS NULL OR p_texto = '' THEN
            RETURN SELECT id_cliente, nombre, email, empresa, telefono, plan, estado,
                          fecha_inicio, fecha_vence, creado_en
            FROM clientes
            ORDER BY id_cliente
            LIMIT 100000;
        END IF;

        RETURN SELECT id_cliente, nombre, email, empresa, telefono, plan, estado,
                      fecha_inicio, fecha_vence, creado_en
        FROM clientes
        WHERE UPPER(nombre) LIKE UPPER(p_texto)
           OR UPPER(email) LIKE UPPER(p_texto)
           OR UPPER(empresa) LIKE UPPER(p_texto)
        ORDER BY id_cliente
        LIMIT 100000;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_count_clientes(p_texto VARCHAR(500))
    RETURNS TABLE (total BIGINT)
    BEGIN
        IF p_texto IS NULL OR p_texto = '' THEN
            RETURN SELECT COUNT(*) AS total FROM clientes;
        END IF;

        RETURN SELECT COUNT(*) AS total
        FROM clientes
        WHERE UPPER(nombre) LIKE UPPER(p_texto)
           OR UPPER(email) LIKE UPPER(p_texto)
           OR UPPER(empresa) LIKE UPPER(p_texto);
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_clientes_por_vencer(p_dias INT)
    RETURNS TABLE (
        id_cliente INT,
        nombre VARCHAR(200),
        email VARCHAR(200),
        empresa VARCHAR(200),
        plan VARCHAR(20),
        estado VARCHAR(20),
        fecha_vence DATE
    )
    BEGIN
        RETURN SELECT id_cliente, nombre, email, empresa, plan, estado, fecha_vence
        FROM clientes
        WHERE estado = 'Activo'
          AND fecha_vence IS NOT NULL
          AND fecha_vence <= CURRENT_DATE + INTERVAL '30' DAY
          AND fecha_vence >= CURRENT_DATE
        ORDER BY fecha_vence;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_insert_cliente(
        p_id_cliente INT,
        p_nombre VARCHAR(200),
        p_email VARCHAR(200),
        p_empresa VARCHAR(200),
        p_telefono VARCHAR(50),
        p_plan VARCHAR(20),
        p_fecha_inicio DATE,
        p_fecha_vence DATE
    )
    BEGIN
        INSERT INTO clientes (id_cliente, nombre, email, empresa, telefono, plan, estado,
                              fecha_inicio, fecha_vence, creado_en)
        VALUES (p_id_cliente, p_nombre, p_email, p_empresa, p_telefono, p_plan, 'Activo',
                p_fecha_inicio, p_fecha_vence, NOW());
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_update_cliente(
        p_id_cliente INT,
        p_nombre VARCHAR(200),
        p_email VARCHAR(200),
        p_empresa VARCHAR(200),
        p_telefono VARCHAR(50),
        p_plan VARCHAR(20),
        p_estado VARCHAR(20),
        p_fecha_inicio DATE,
        p_fecha_vence DATE
    )
    BEGIN
        UPDATE clientes
        SET nombre = p_nombre, email = p_email, empresa = p_empresa, telefono = p_telefono,
            plan = p_plan, estado = p_estado, fecha_inicio = p_fecha_inicio, fecha_vence = p_fecha_vence
        WHERE id_cliente = p_id_cliente;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_delete_cliente(p_id_cliente INT)
    BEGIN
        DELETE FROM clientes WHERE id_cliente = p_id_cliente;
    END
    """,
]


ANALYTICS_ROUTINES = [
    """
    CREATE OR REPLACE FUNCTION vt_dashboard_puntos()
    RETURNS TABLE (rango VARCHAR(50), total BIGINT)
    BEGIN
        RETURN SELECT dp.rango, COUNT(*) AS total
        FROM fact_reviews fr
        JOIN dim_puntos dp ON fr.id_puntos = dp.id_puntos
        GROUP BY dp.rango, dp.id_puntos
        ORDER BY dp.id_puntos;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_dashboard_precio()
    RETURNS TABLE (rango VARCHAR(50), total BIGINT)
    BEGIN
        RETURN SELECT dp.rango, COUNT(*) AS total
        FROM fact_reviews fr
        JOIN dim_precio dp ON fr.id_precio = dp.id_precio
        GROUP BY dp.rango, dp.id_precio
        ORDER BY dp.id_precio;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_dashboard_paises()
    RETURNS TABLE (country VARCHAR(100), total BIGINT)
    BEGIN
        RETURN SELECT dp.country, COUNT(*) AS total
        FROM fact_reviews fr
        JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        GROUP BY dp.country
        ORDER BY total DESC
        LIMIT 10;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_dashboard_variedades()
    RETURNS TABLE (variety VARCHAR(100), total BIGINT)
    BEGIN
        RETURN SELECT dv.variety, COUNT(*) AS total
        FROM fact_reviews fr
        JOIN dim_variedad dv ON fr.id_variedad = dv.id_variedad
        WHERE dv.variety IS NOT NULL
        GROUP BY dv.variety
        ORDER BY total DESC
        LIMIT 15;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_top_vinos(
        p_pais VARCHAR(100),
        p_variedad VARCHAR(100),
        p_pts_min INT,
        p_orden VARCHAR(20),
        p_limite INT
    )
    RETURNS TABLE (
        title VARCHAR(500),
        country VARCHAR(100),
        variety VARCHAR(100),
        winery VARCHAR(200),
        taster_name VARCHAR(100),
        points INT,
        price DOUBLE,
        rel DOUBLE,
        description VARCHAR(5000)
    )
    BEGIN
        RETURN SELECT dv.title, dp.country, dvar.variety, db.winery, dc.taster_name,
                      fr.points, fr.price,
                      CAST(fr.points AS DOUBLE) / NULLIF(fr.price, 0) AS rel,
                      fr.description
        FROM fact_reviews fr
        LEFT JOIN dim_vino dv       ON fr.id_vino = dv.id_vino
        LEFT JOIN dim_pais dp       ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        LEFT JOIN dim_bodega db     ON fr.id_bodega = db.id_bodega
        LEFT JOIN dim_catador dc    ON fr.id_catador = dc.id_catador
        WHERE (p_pais IS NULL OR p_pais = '' OR dp.country = p_pais)
          AND (p_variedad IS NULL OR p_variedad = '' OR dvar.variety = p_variedad)
          AND fr.points >= p_pts_min
          AND fr.points IS NOT NULL
          AND fr.price IS NOT NULL
          AND fr.price > 0
        ORDER BY
          CASE WHEN p_orden = 'price' THEN fr.price END DESC,
          CASE WHEN p_orden = 'rel' THEN CAST(fr.points AS DOUBLE) / NULLIF(fr.price, 0) END DESC,
          fr.points DESC,
          fr.price ASC
        LIMIT 100;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_top_vinos_kpis(
        p_pais VARCHAR(100),
        p_variedad VARCHAR(100),
        p_pts_min INT
    )
    RETURNS TABLE (total BIGINT, avg_pts DOUBLE, avg_price DOUBLE, max_pts INT)
    BEGIN
        RETURN SELECT COUNT(*) AS total, AVG(fr.points) AS avg_pts,
                      AVG(fr.price) AS avg_price, MAX(fr.points) AS max_pts
        FROM fact_reviews fr
        LEFT JOIN dim_pais dp       ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE (p_pais IS NULL OR p_pais = '' OR dp.country = p_pais)
          AND (p_variedad IS NULL OR p_variedad = '' OR dvar.variety = p_variedad)
          AND fr.points >= p_pts_min
          AND fr.points IS NOT NULL
          AND fr.price IS NOT NULL
          AND fr.price > 0;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_busqueda_avanzada(
        p_texto VARCHAR(500),
        p_pais VARCHAR(100),
        p_variedad VARCHAR(100),
        p_catador VARCHAR(100),
        p_bodega VARCHAR(200),
        p_puntos_min INT,
        p_puntos_max INT,
        p_precio_min DOUBLE,
        p_precio_max DOUBLE,
        p_limite INT,
        p_offset INT
    )
    RETURNS TABLE (
        id_review INT,
        vino VARCHAR(500),
        pais VARCHAR(100),
        variedad VARCHAR(100),
        bodega VARCHAR(200),
        catador VARCHAR(100),
        provincia VARCHAR(100),
        precio_rango VARCHAR(50),
        puntos_rango VARCHAR(50),
        points INT,
        price DOUBLE
    )
    BEGIN
        RETURN SELECT fr.id_review, dv.title AS vino, dp.country AS pais,
                      dvar.variety AS variedad, db.winery AS bodega,
                      dc.taster_name AS catador, dprov.province AS provincia,
                      dpr.rango AS precio_rango, dpu.rango AS puntos_rango,
                      fr.points, fr.price
        FROM fact_reviews fr
        LEFT JOIN dim_vino dv ON fr.id_vino = dv.id_vino
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
        LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
        LEFT JOIN dim_provincia dprov ON fr.id_provincia = dprov.id_provincia
        LEFT JOIN dim_precio dpr ON fr.id_precio = dpr.id_precio
        LEFT JOIN dim_puntos dpu ON fr.id_puntos = dpu.id_puntos
        WHERE (p_pais = '' OR dp.country = p_pais)
          AND (p_variedad = '' OR dvar.variety = p_variedad)
          AND (p_catador = '' OR dc.taster_name = p_catador)
          AND (p_bodega = '' OR db.winery = p_bodega)
          AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
          AND fr.price >= p_precio_min AND fr.price <= p_precio_max
          AND (p_texto = ''
               OR UPPER(dv.title) LIKE UPPER(p_texto)
               OR UPPER(dp.country) LIKE UPPER(p_texto)
               OR UPPER(dvar.variety) LIKE UPPER(p_texto)
               OR UPPER(db.winery) LIKE UPPER(p_texto))
        ORDER BY fr.id_review
        LIMIT 100000;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_count_busqueda_avanzada(
        p_texto VARCHAR(500),
        p_pais VARCHAR(100),
        p_variedad VARCHAR(100),
        p_catador VARCHAR(100),
        p_bodega VARCHAR(200),
        p_puntos_min INT,
        p_puntos_max INT,
        p_precio_min DOUBLE,
        p_precio_max DOUBLE
    )
    RETURNS TABLE (total BIGINT)
    BEGIN
        RETURN SELECT COUNT(*) AS total
        FROM fact_reviews fr
        LEFT JOIN dim_vino dv ON fr.id_vino = dv.id_vino
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
        LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
        WHERE (p_pais = '' OR dp.country = p_pais)
          AND (p_variedad = '' OR dvar.variety = p_variedad)
          AND (p_catador = '' OR dc.taster_name = p_catador)
          AND (p_bodega = '' OR db.winery = p_bodega)
          AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
          AND fr.price >= p_precio_min AND fr.price <= p_precio_max
          AND (p_texto = ''
               OR UPPER(dv.title) LIKE UPPER(p_texto)
               OR UPPER(dp.country) LIKE UPPER(p_texto)
               OR UPPER(dvar.variety) LIKE UPPER(p_texto)
               OR UPPER(db.winery) LIKE UPPER(p_texto));
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_catadores_resumen()
    RETURNS TABLE (
        taster_name VARCHAR(100),
        total BIGINT,
        avg_pts DOUBLE,
        min_pts INT,
        max_pts INT,
        avg_price DOUBLE,
        variedades BIGINT,
        paises BIGINT
    )
    BEGIN
        RETURN SELECT dc.taster_name, COUNT(*) AS total,
                      AVG(fr.points) AS avg_pts, MIN(fr.points) AS min_pts,
                      MAX(fr.points) AS max_pts, AVG(fr.price) AS avg_price,
                      COUNT(DISTINCT fr.id_variedad) AS variedades,
                      COUNT(DISTINCT fr.id_pais) AS paises
        FROM fact_reviews fr
        JOIN dim_catador dc ON fr.id_catador = dc.id_catador
        WHERE dc.taster_name IS NOT NULL AND fr.points IS NOT NULL
        GROUP BY dc.taster_name
        HAVING COUNT(*) >= 10
        ORDER BY total DESC;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_catador_points(p_taster_name VARCHAR(100))
    RETURNS TABLE (points INT)
    BEGIN
        RETURN SELECT fr.points
        FROM fact_reviews fr
        JOIN dim_catador dc ON fr.id_catador = dc.id_catador
        WHERE dc.taster_name = p_taster_name AND fr.points IS NOT NULL
        LIMIT 3000;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_analytics_metric(
        p_metric VARCHAR(50),
        p_pais VARCHAR(100),
        p_variedad VARCHAR(100),
        p_catador VARCHAR(100),
        p_bodega VARCHAR(200),
        p_puntos_min INT,
        p_puntos_max INT,
        p_precio_min DOUBLE,
        p_precio_max DOUBLE
    )
    RETURNS TABLE (
        label1 VARCHAR(500),
        label2 VARCHAR(500),
        value1 DOUBLE,
        value2 DOUBLE,
        total BIGINT
    )
    BEGIN
        IF p_metric = 'hist_points' THEN
            RETURN SELECT CAST(fr.points AS VARCHAR) AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          CAST(fr.points AS DOUBLE) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          CAST(NULL AS BIGINT) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.points IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            LIMIT 20000;
        END IF;

        IF p_metric = 'scatter_price_points' THEN
            RETURN SELECT CAST(NULL AS VARCHAR(500)) AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          fr.price AS value1, CAST(fr.points AS DOUBLE) AS value2,
                          CAST(NULL AS BIGINT) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.price IS NOT NULL AND fr.points IS NOT NULL AND fr.price < 500
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            LIMIT 4000;
        END IF;

        IF p_metric = 'price_range' THEN
            RETURN SELECT dpr.rango AS label1, CAST(dpr.id_precio AS VARCHAR) AS label2,
                          CAST(dpr.id_precio AS DOUBLE) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            LEFT JOIN dim_precio dpr ON fr.id_precio = dpr.id_precio
            WHERE (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dpr.rango, dpr.id_precio
            ORDER BY dpr.id_precio;
        END IF;

        IF p_metric = 'avg_points_variety' THEN
            RETURN SELECT dvar.variety AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          AVG(fr.points) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.points IS NOT NULL AND dvar.variety IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dvar.variety
            HAVING COUNT(*) > 200
            ORDER BY value1 DESC
            LIMIT 10;
        END IF;

        IF p_metric = 'top_country_points' THEN
            RETURN SELECT dp.country AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          CAST(fr.points AS DOUBLE) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.points IS NOT NULL AND dp.country IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dp.country, fr.points
            ORDER BY COUNT(*) DESC
            LIMIT 12000;
        END IF;

        IF p_metric = 'top_variety_price' THEN
            RETURN SELECT dvar.variety AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          fr.price AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.price IS NOT NULL AND fr.price < 300 AND dvar.variety IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dvar.variety, fr.price
            ORDER BY COUNT(*) DESC
            LIMIT 9000;
        END IF;

        IF p_metric = 'avg_price_country' THEN
            RETURN SELECT dp.country AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          AVG(fr.price) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.price IS NOT NULL AND dp.country IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dp.country
            HAVING COUNT(*) > 100
            ORDER BY value1 DESC
            LIMIT 8;
        END IF;

        IF p_metric = 'avg_points_winery' THEN
            RETURN SELECT db.winery AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          AVG(fr.points) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.points IS NOT NULL AND db.winery IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY db.winery
            HAVING COUNT(*) > 50
            ORDER BY value1 DESC
            LIMIT 10;
        END IF;

        IF p_metric = 'avg_price_taster' THEN
            RETURN SELECT dc.taster_name AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          AVG(fr.price) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE fr.price IS NOT NULL AND dc.taster_name IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dc.taster_name
            HAVING COUNT(*) > 50
            ORDER BY value1 DESC
            LIMIT 8;
        END IF;

        IF p_metric = 'province_counts' THEN
            RETURN SELECT dprov.province AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          CAST(NULL AS DOUBLE) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            LEFT JOIN dim_provincia dprov ON fr.id_provincia = dprov.id_provincia
            WHERE dprov.province IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dprov.province
            ORDER BY total DESC
            LIMIT 10;
        END IF;

        IF p_metric = 'variety_counts' THEN
            RETURN SELECT dvar.variety AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                          CAST(NULL AS DOUBLE) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE dvar.variety IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dvar.variety
            ORDER BY total DESC
            LIMIT 15;
        END IF;

        IF p_metric = 'heatmap_country_variety' THEN
            RETURN SELECT dp.country AS label1, dvar.variety AS label2,
                          AVG(fr.points) AS value1, CAST(NULL AS DOUBLE) AS value2,
                          COUNT(*) AS total
            FROM fact_reviews fr
            LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
            LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
            LEFT JOIN dim_catador dc ON fr.id_catador = dc.id_catador
            LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
            WHERE dp.country IS NOT NULL AND dvar.variety IS NOT NULL AND fr.points IS NOT NULL
              AND (p_pais = '' OR dp.country = p_pais)
              AND (p_variedad = '' OR dvar.variety = p_variedad)
              AND (p_catador = '' OR dc.taster_name = p_catador)
              AND (p_bodega = '' OR db.winery = p_bodega)
              AND fr.points >= p_puntos_min AND fr.points <= p_puntos_max
              AND fr.price >= p_precio_min AND fr.price <= p_precio_max
            GROUP BY dp.country, dvar.variety
            HAVING COUNT(*) > 10
            ORDER BY dp.country
            LIMIT 500;
        END IF;

        RETURN SELECT CAST(NULL AS VARCHAR(500)) AS label1, CAST(NULL AS VARCHAR(500)) AS label2,
                      CAST(NULL AS DOUBLE) AS value1, CAST(NULL AS DOUBLE) AS value2,
                      CAST(NULL AS BIGINT) AS total
        WHERE 1 = 0;
    END
    """,
]


REPORT_ROUTINES = [
    """
    CREATE OR REPLACE FUNCTION vt_historial_reportes(p_limite INT)
    RETURNS TABLE (
        id_reporte INT,
        tipo VARCHAR(50),
        titulo VARCHAR(300),
        formato VARCHAR(10),
        filtros VARCHAR(1000),
        registros INT,
        usuario VARCHAR(100),
        nombre_archivo VARCHAR(300),
        generado_en TIMESTAMP
    )
    BEGIN
        RETURN SELECT id_reporte, tipo, titulo, formato, filtros, registros,
                      usuario, nombre_archivo, generado_en
        FROM reportes_generados
        ORDER BY generado_en DESC
        LIMIT 1000;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_insert_reporte(
        p_id_reporte INT,
        p_tipo VARCHAR(50),
        p_titulo VARCHAR(300),
        p_formato VARCHAR(10),
        p_filtros VARCHAR(1000),
        p_registros INT,
        p_usuario VARCHAR(100),
        p_nombre_archivo VARCHAR(300)
    )
    BEGIN
        INSERT INTO reportes_generados
            (id_reporte, tipo, titulo, formato, filtros, registros, usuario, nombre_archivo, generado_en)
        VALUES
            (p_id_reporte, p_tipo, p_titulo, p_formato, p_filtros, p_registros, p_usuario, p_nombre_archivo, NOW());
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_reporte_resumen_ejecutivo()
    RETURNS TABLE (
        pais VARCHAR(100),
        total_resenas BIGINT,
        puntuacion_promedio DOUBLE,
        precio_promedio DOUBLE,
        vinos_unicos BIGINT,
        bodegas BIGINT
    )
    BEGIN
        RETURN SELECT dp.country AS pais, COUNT(*) AS total_resenas,
                      ROUND(AVG(fr.points), 2) AS puntuacion_promedio,
                      ROUND(AVG(fr.price), 2) AS precio_promedio,
                      COUNT(DISTINCT fr.id_vino) AS vinos_unicos,
                      COUNT(DISTINCT fr.id_bodega) AS bodegas
        FROM fact_reviews fr
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        GROUP BY dp.country
        ORDER BY total_resenas DESC
        LIMIT 20;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_reporte_analisis_region(p_pais VARCHAR(100))
    RETURNS TABLE (
        pais VARCHAR(100),
        region VARCHAR(100),
        total_resenas BIGINT,
        puntuacion_promedio DOUBLE,
        precio_promedio DOUBLE,
        bodegas BIGINT
    )
    BEGIN
        RETURN SELECT dp.country AS pais, dr.region_1 AS region, COUNT(*) AS total_resenas,
                      ROUND(AVG(fr.points), 2) AS puntuacion_promedio,
                      ROUND(AVG(fr.price), 2) AS precio_promedio,
                      COUNT(DISTINCT fr.id_bodega) AS bodegas
        FROM fact_reviews fr
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_region dr ON fr.id_region = dr.id_region
        WHERE p_pais = '' OR UPPER(dp.country) LIKE UPPER(p_pais)
        GROUP BY dp.country, dr.region_1
        ORDER BY total_resenas DESC
        LIMIT 30;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_reporte_analisis_bodega()
    RETURNS TABLE (
        bodega VARCHAR(200),
        pais VARCHAR(100),
        total_resenas BIGINT,
        puntuacion_promedio DOUBLE,
        precio_promedio DOUBLE,
        puntuacion_maxima INT
    )
    BEGIN
        RETURN SELECT db.winery AS bodega, dp.country AS pais, COUNT(*) AS total_resenas,
                      ROUND(AVG(fr.points), 2) AS puntuacion_promedio,
                      ROUND(AVG(fr.price), 2) AS precio_promedio,
                      MAX(fr.points) AS puntuacion_maxima
        FROM fact_reviews fr
        LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        GROUP BY db.winery, dp.country
        ORDER BY puntuacion_promedio DESC
        LIMIT 30;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_reporte_price_quality()
    RETURNS TABLE (
        vino VARCHAR(500),
        bodega VARCHAR(200),
        pais VARCHAR(100),
        variedad VARCHAR(100),
        puntuacion INT,
        precio DOUBLE,
        ratio_calidad_precio DOUBLE
    )
    BEGIN
        RETURN SELECT dv.title AS vino, db.winery AS bodega, dp.country AS pais,
                      dvar.variety AS variedad, fr.points AS puntuacion, fr.price AS precio,
                      ROUND(CAST(fr.points AS DOUBLE) / NULLIF(fr.price, 0), 3) AS ratio_calidad_precio
        FROM fact_reviews fr
        LEFT JOIN dim_vino dv ON fr.id_vino = dv.id_vino
        LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE fr.price IS NOT NULL AND fr.price > 0 AND fr.points >= 90
        ORDER BY ratio_calidad_precio DESC
        LIMIT 50;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_reporte_top_vinos(p_min_pts INT)
    RETURNS TABLE (
        vino VARCHAR(500),
        bodega VARCHAR(200),
        pais VARCHAR(100),
        variedad VARCHAR(100),
        puntuacion INT,
        precio DOUBLE
    )
    BEGIN
        RETURN SELECT dv.title AS vino, db.winery AS bodega, dp.country AS pais,
                      dvar.variety AS variedad, fr.points AS puntuacion, fr.price AS precio
        FROM fact_reviews fr
        LEFT JOIN dim_vino dv ON fr.id_vino = dv.id_vino
        LEFT JOIN dim_bodega db ON fr.id_bodega = db.id_bodega
        LEFT JOIN dim_pais dp ON fr.id_pais = dp.id_pais
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE fr.points >= p_min_pts
        ORDER BY fr.points DESC
        LIMIT 50;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_reporte_variedad()
    RETURNS TABLE (
        variedad VARCHAR(100),
        total_resenas BIGINT,
        puntuacion_promedio DOUBLE,
        precio_promedio DOUBLE,
        paises BIGINT,
        bodegas BIGINT
    )
    BEGIN
        RETURN SELECT dvar.variety AS variedad, COUNT(*) AS total_resenas,
                      ROUND(AVG(fr.points), 2) AS puntuacion_promedio,
                      ROUND(AVG(fr.price), 2) AS precio_promedio,
                      COUNT(DISTINCT fr.id_pais) AS paises,
                      COUNT(DISTINCT fr.id_bodega) AS bodegas
        FROM fact_reviews fr
        LEFT JOIN dim_variedad dvar ON fr.id_variedad = dvar.id_variedad
        WHERE dvar.variety IS NOT NULL
        GROUP BY dvar.variety
        ORDER BY total_resenas DESC
        LIMIT 30;
    END
    """,
]


ALERTA_ROUTINES = [
    """
    CREATE OR REPLACE FUNCTION vt_alertas(p_usuario VARCHAR(100), p_solo_activas BOOLEAN)
    RETURNS TABLE (
        id_alerta INT,
        id_cliente INT,
        nombre VARCHAR(200),
        tipo VARCHAR(50),
        umbral DOUBLE,
        activa BOOLEAN,
        usuario VARCHAR(100),
        creado_en TIMESTAMP
    )
    BEGIN
        RETURN SELECT id_alerta, id_cliente, nombre, tipo, umbral, activa, usuario, creado_en
        FROM alertas_configuradas
        WHERE (p_usuario = '' OR usuario = p_usuario)
          AND (p_solo_activas = FALSE OR activa = TRUE)
        ORDER BY id_alerta DESC;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_insert_alerta(
        p_id_alerta INT,
        p_id_cliente INT,
        p_nombre VARCHAR(200),
        p_tipo VARCHAR(50),
        p_umbral DOUBLE,
        p_usuario VARCHAR(100)
    )
    BEGIN
        INSERT INTO alertas_configuradas
            (id_alerta, id_cliente, nombre, tipo, umbral, activa, usuario, creado_en)
        VALUES
            (p_id_alerta, p_id_cliente, p_nombre, p_tipo, p_umbral, TRUE, p_usuario, NOW());
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_update_alerta(
        p_id_alerta INT,
        p_nombre VARCHAR(200),
        p_tipo VARCHAR(50),
        p_umbral DOUBLE
    )
    BEGIN
        UPDATE alertas_configuradas
        SET nombre = p_nombre, tipo = p_tipo, umbral = p_umbral
        WHERE id_alerta = p_id_alerta;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_set_alerta_activa(p_id_alerta INT, p_activa BOOLEAN)
    BEGIN
        UPDATE alertas_configuradas SET activa = p_activa WHERE id_alerta = p_id_alerta;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_delete_alerta(p_id_alerta INT)
    BEGIN
        DELETE FROM alertas_disparadas WHERE id_alerta = p_id_alerta;
        DELETE FROM alertas_configuradas WHERE id_alerta = p_id_alerta;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_evaluar_alerta(p_tipo VARCHAR(50), p_umbral DOUBLE)
    RETURNS TABLE (total BIGINT, valor DOUBLE)
    BEGIN
        IF p_tipo = 'precio_menor' THEN
            RETURN SELECT COUNT(*) AS total, AVG(fr.price) AS valor
            FROM fact_reviews fr
            WHERE fr.price IS NOT NULL AND fr.price < p_umbral AND fr.points >= 90;
        END IF;

        IF p_tipo = 'puntuacion_mayor' THEN
            RETURN SELECT COUNT(*) AS total, AVG(fr.points) AS valor
            FROM fact_reviews fr
            WHERE fr.points IS NOT NULL AND fr.points > p_umbral;
        END IF;

        RETURN SELECT CAST(0 AS BIGINT) AS total, CAST(0 AS DOUBLE) AS valor;
    END
    """,
    """
    CREATE OR REPLACE PROCEDURE vt_insert_disparo_alerta(
        p_id_disparo INT,
        p_id_alerta INT,
        p_nombre_alerta VARCHAR(200),
        p_tipo VARCHAR(50),
        p_umbral DOUBLE,
        p_valor_encontrado DOUBLE,
        p_vinos_encontrados INT
    )
    BEGIN
        INSERT INTO alertas_disparadas
            (id_disparo, id_alerta, nombre_alerta, tipo, umbral, valor_encontrado, vinos_encontrados, disparado_en)
        VALUES
            (p_id_disparo, p_id_alerta, p_nombre_alerta, p_tipo, p_umbral,
             p_valor_encontrado, p_vinos_encontrados, NOW());
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_disparos(p_id_alerta INT, p_limite INT)
    RETURNS TABLE (
        id_disparo INT,
        id_alerta INT,
        nombre_alerta VARCHAR(200),
        tipo VARCHAR(50),
        umbral DOUBLE,
        valor_encontrado DOUBLE,
        vinos_encontrados INT,
        disparado_en TIMESTAMP
    )
    BEGIN
        RETURN SELECT id_disparo, id_alerta, nombre_alerta, tipo, umbral,
                      valor_encontrado, vinos_encontrados, disparado_en
        FROM alertas_disparadas
        WHERE p_id_alerta = 0 OR id_alerta = p_id_alerta
        ORDER BY disparado_en DESC
        LIMIT 1000;
    END
    """,
    """
    CREATE OR REPLACE FUNCTION vt_count_disparos_recientes(p_horas INT)
    RETURNS TABLE (total BIGINT)
    BEGIN
        RETURN SELECT COUNT(*) AS total
        FROM alertas_disparadas
        WHERE disparado_en >= NOW() - INTERVAL '24' HOUR;
    END
    """,
]


def _instalar(cur, rutinas):
    for sql in rutinas:
        cur.execute(sql)


def instalar_rutinas_app(cur, log_fn=None) -> None:
    """Instala todas las rutinas almacenadas conocidas por la aplicacion."""
    grupos = [
        ("fact_reviews", REVIEW_ROUTINES),
        ("auth", AUTH_ROUTINES),
        ("clientes", CLIENTE_ROUTINES),
        ("analitica", ANALYTICS_ROUTINES),
        ("reportes", REPORT_ROUTINES),
        ("alertas", ALERTA_ROUTINES),
    ]
    for nombre, rutinas in grupos:
        try:
            _instalar(cur, rutinas)
            if log_fn:
                log_fn(f"   ✓ Rutinas almacenadas de {nombre} instaladas")
        except Exception as e:
            if log_fn:
                log_fn(f"   ⚠ Rutinas de {nombre} no instaladas: {e}")
