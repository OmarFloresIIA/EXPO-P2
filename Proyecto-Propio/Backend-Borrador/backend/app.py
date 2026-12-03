import os
from datetime import date
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

# Carga las credenciales desde el archivo .env en la raíz de Backend-Borrador
ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

app = Flask(__name__)
# Permite peticiones desde la página publicada en GitHub Pages
CORS(app)

ESTATUS_VALIDOS = ("REGISTRADO", "EN PROCESO", "ENVIADO", "ENTREGADO", "CANCELADO")


def conectar_bd():
    password = os.environ.get("APP_DB_PASSWORD")
    if not password:
        raise RuntimeError("Falta APP_DB_PASSWORD en el archivo .env")
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "5434")),
        dbname=os.environ.get("DB_NAME", "ventas_industriales"),
        user=os.environ.get("DB_USER", "usuario_app"),
        password=password,
    )


@app.get("/estado")
def estado():
    try:
        with conectar_bd() as conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM cliente;")
            total_clientes = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM pedido;")
            total_pedidos = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM envio;")
            total_envios = cur.fetchone()[0]
        return jsonify(
            {
                "ok": True,
                "bd": "conectada",
                "clientes": total_clientes,
                "pedidos": total_pedidos,
                "envios": total_envios,
            }
        )
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 500


@app.get("/clientes")
def listar_clientes():
    q = (request.args.get("q") or "").strip()
    tipo = (request.args.get("tipo") or "").strip().upper()
    limite = min(int(request.args.get("limit") or 50), 200)

    filtros = []
    params = []

    if q:
        filtros.append(
            """
            (
                CAST(c.numerocliente AS TEXT) ILIKE %s
                OR c.razonsocial ILIKE %s
                OR c.correocliente ILIKE %s
                OR COALESCE(c.rfc, '') ILIKE %s
                OR COALESCE(c.idfiscalglobal, '') ILIKE %s
            )
            """
        )
        patron = f"%{q}%"
        params.extend([patron, patron, patron, patron, patron])

    if tipo in ("NACIONAL", "EXPORTACION"):
        filtros.append("c.tipocliente = %s")
        params.append(tipo)

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""
    params.append(limite)

    with conectar_bd() as conn, conn.cursor() as cur:
        cur.execute(
            f"""
            SELECT
                c.numerocliente,
                c.razonsocial,
                c.correocliente,
                c.telefonocliente,
                c.tipocliente,
                c.rfc,
                c.estadoorigen,
                c.idfiscalglobal,
                c.paisreceptor,
                (SELECT COUNT(*) FROM pedido p WHERE p.numerocliente = c.numerocliente) AS total_pedidos,
                (SELECT COUNT(*) FROM sucursal s WHERE s.numerocliente = c.numerocliente) AS total_sucursales
            FROM cliente c
            {where_sql}
            ORDER BY c.numerocliente DESC
            LIMIT %s;
            """,
            params,
        )
        filas = [
            {
                "numeroCliente": f[0],
                "razonSocial": f[1],
                "correoCliente": f[2],
                "telefonoCliente": f[3],
                "tipoCliente": f[4],
                "RFC": f[5],
                "estadoOrigen": f[6],
                "idFiscalGlobal": f[7],
                "paisReceptor": f[8],
                "totalPedidos": f[9],
                "totalSucursales": f[10],
            }
            for f in cur.fetchall()
        ]
    return jsonify(filas)


@app.post("/clientes")
def registrar_cliente():
    datos = request.get_json(silent=True) or {}
    tipo = (datos.get("tipoCliente") or "NACIONAL").strip().upper()

    conn = conectar_bd()
    try:
        with conn.cursor() as cur:
            numero = datos.get("numeroCliente")
            if not numero:
                cur.execute("SELECT COALESCE(MAX(numerocliente), 0) + 1 FROM cliente;")
                numero = cur.fetchone()[0]

            if tipo == "NACIONAL":
                rfc = datos.get("RFC")
                regimen = datos.get("regimenFiscal")
                estado = datos.get("estadoOrigen")
                id_fiscal, pais = None, None
            else:
                rfc, regimen, estado = None, None, None
                id_fiscal = datos.get("idFiscalGlobal")
                pais = datos.get("paisReceptor")

            cur.execute(
                """
                INSERT INTO cliente (
                    numerocliente, razonsocial, correocliente, telefonocliente,
                    tipocliente, rfc, regimenfiscal, estadoorigen,
                    idfiscalglobal, paisreceptor
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING numerocliente, razonsocial, correocliente;
                """,
                (
                    int(numero),
                    datos.get("razonSocial"),
                    datos.get("correoCliente"),
                    datos.get("telefonoCliente"),
                    tipo,
                    rfc,
                    regimen,
                    estado,
                    id_fiscal,
                    pais,
                ),
            )
            creado = cur.fetchone()
        conn.commit()
        return jsonify(
            {
                "ok": True,
                "mensaje": "Cliente registrado correctamente",
                "numeroCliente": creado[0],
                "razonSocial": creado[1],
                "correoCliente": creado[2],
            }
        ), 201
    except psycopg2.Error as exc:
        conn.rollback()
        return jsonify({"ok": False, "error": exc.pgerror or str(exc)}), 400
    except Exception as exc:
        conn.rollback()
        return jsonify({"ok": False, "error": str(exc)}), 400
    finally:
        conn.close()


@app.get("/pedidos")
def listar_pedidos():
    q = (request.args.get("q") or "").strip()
    estatus = (request.args.get("estatus") or "").strip().upper()
    limite = min(int(request.args.get("limit") or 50), 200)

    filtros = []
    params = []

    if q:
        filtros.append(
            """
            (
                CAST(p.folio AS TEXT) ILIKE %s
                OR CAST(p.numerocliente AS TEXT) ILIKE %s
                OR c.razonsocial ILIKE %s
                OR COALESCE(e.numeroguia, '') ILIKE %s
            )
            """
        )
        patron = f"%{q}%"
        params.extend([patron, patron, patron, patron])

    if estatus in ESTATUS_VALIDOS:
        filtros.append("p.estatus = %s")
        params.append(estatus)

    where_sql = f"WHERE {' AND '.join(filtros)}" if filtros else ""
    params.append(limite)

    with conectar_bd() as conn, conn.cursor() as cur:
        cur.execute(
            f"""
            SELECT
                p.folio,
                p.numerocliente,
                c.razonsocial,
                c.tipocliente,
                p.estatus,
                p.dia,
                p.mes,
                p.anio,
                e.numeroguia,
                t.nombreempresa,
                COALESCE(d.partidas, 0) AS partidas,
                COALESCE(d.total_usd, 0) AS total_usd
            FROM pedido p
            JOIN cliente c ON c.numerocliente = p.numerocliente
            LEFT JOIN envio e ON e.folio = p.folio
            LEFT JOIN transportista t ON t.clavetransportista = e.clavetransportista
            LEFT JOIN (
                SELECT
                    folio,
                    COUNT(*) AS partidas,
                    SUM(precioaplicado * cantidad) AS total_usd
                FROM detalle
                GROUP BY folio
            ) d ON d.folio = p.folio
            {where_sql}
            ORDER BY p.anio DESC, p.mes DESC, p.dia DESC, p.folio DESC
            LIMIT %s;
            """,
            params,
        )
        filas = [
            {
                "folio": f[0],
                "numeroCliente": f[1],
                "razonSocial": f[2],
                "tipoCliente": f[3],
                "estatus": f[4],
                "fecha": f"{f[5]:02d}/{f[6]:02d}/{f[7]}",
                "numeroGuia": f[8],
                "transportista": f[9],
                "partidas": int(f[10]),
                "totalUSD": float(f[11]),
            }
            for f in cur.fetchall()
        ]
    return jsonify(filas)


@app.get("/pedidos/<int:folio>")
def detalle_pedido(folio):
    with conectar_bd() as conn, conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                p.folio, p.estatus, p.dia, p.mes, p.anio,
                c.numerocliente, c.razonsocial, c.correocliente, c.telefonocliente, c.tipocliente
            FROM pedido p
            JOIN cliente c ON c.numerocliente = p.numerocliente
            WHERE p.folio = %s;
            """,
            (folio,),
        )
        cab = cur.fetchone()
        if not cab:
            return jsonify({"ok": False, "error": f"Pedido {folio} no encontrado"}), 404

        cur.execute(
            """
            SELECT
                e.numeroguia, e.costoflete, e.dia, e.mes, e.anio,
                t.clavetransportista, t.nombreempresa, t.telefonoatencion,
                s.clavesucursal, s.nombreplanta, s.ciudad, cu.estado, eu.pais
            FROM envio e
            JOIN transportista t ON t.clavetransportista = e.clavetransportista
            JOIN sucursal s ON s.numerocliente = e.numerocliente AND s.clavesucursal = e.clavesucursal
            JOIN ciudad_ubicacion cu ON cu.ciudad = s.ciudad
            JOIN estado_ubicacion eu ON eu.estado = cu.estado
            WHERE e.folio = %s;
            """,
            (folio,),
        )
        env = cur.fetchone()

        cur.execute(
            """
            SELECT
                d.claveparcial, d.claveproducto, pr.modeloproducto, mp.tipoproducto,
                d.cantidad, d.precioaplicado
            FROM detalle d
            JOIN producto pr ON pr.claveproducto = d.claveproducto
            JOIN modelo_producto mp ON mp.modeloproducto = pr.modeloproducto
            WHERE d.folio = %s
            ORDER BY d.claveparcial;
            """,
            (folio,),
        )
        detalles = [
            {
                "claveParcial": r[0],
                "claveProducto": r[1],
                "modeloProducto": r[2],
                "tipoProducto": r[3],
                "cantidad": r[4],
                "precioAplicado": float(r[5]),
                "subtotalUSD": round(float(r[5]) * r[4], 2),
            }
            for r in cur.fetchall()
        ]

    return jsonify(
        {
            "ok": True,
            "pedido": {
                "folio": cab[0],
                "estatus": cab[1],
                "fecha": f"{cab[2]:02d}/{cab[3]:02d}/{cab[4]}",
            },
            "cliente": {
                "numeroCliente": cab[5],
                "razonSocial": cab[6],
                "correoCliente": cab[7],
                "telefonoCliente": cab[8],
                "tipoCliente": cab[9],
            },
            "envio": None
            if not env
            else {
                "numeroGuia": env[0],
                "costoFlete": float(env[1]),
                "fechaEnvio": f"{env[2]:02d}/{env[3]:02d}/{env[4]}",
                "claveTransportista": env[5],
                "transportista": env[6],
                "telefonoTransportista": env[7],
                "claveSucursal": env[8],
                "nombrePlanta": env[9],
                "ciudad": env[10],
                "estado": env[11],
                "pais": env[12],
            },
            "detalles": detalles,
        }
    )


@app.post("/pedidos")
def registrar_pedido():
    datos = request.get_json(silent=True) or {}
    hoy = date.today()

    conn = conectar_bd()
    try:
        with conn.cursor() as cur:
            folio = datos.get("folio")
            if not folio:
                cur.execute("SELECT COALESCE(MAX(folio), 0) + 1 FROM pedido;")
                folio = cur.fetchone()[0]

            cur.execute(
                """
                INSERT INTO pedido (folio, numerocliente, estatus, dia, mes, anio)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING folio, numerocliente, estatus;
                """,
                (
                    int(folio),
                    int(datos["numeroCliente"]),
                    (datos.get("estatus") or "REGISTRADO").strip().upper(),
                    int(datos.get("dia") or hoy.day),
                    int(datos.get("mes") or hoy.month),
                    int(datos.get("anio") or hoy.year),
                ),
            )
            creado = cur.fetchone()
        conn.commit()
        return jsonify(
            {
                "ok": True,
                "mensaje": "Pedido registrado correctamente",
                "folio": creado[0],
                "numeroCliente": creado[1],
                "estatus": creado[2],
            }
        ), 201
    except psycopg2.Error as exc:
        conn.rollback()
        return jsonify({"ok": False, "error": exc.pgerror or str(exc)}), 400
    except Exception as exc:
        conn.rollback()
        return jsonify({"ok": False, "error": str(exc)}), 400
    finally:
        conn.close()


@app.patch("/pedidos/<int:folio>/estatus")
def actualizar_estatus_pedido(folio):
    datos = request.get_json(silent=True) or {}
    nuevo_estatus = (datos.get("estatus") or "").strip().upper()
    if nuevo_estatus not in ESTATUS_VALIDOS:
        return jsonify({"ok": False, "error": "Estatus inválido"}), 400

    conn = conectar_bd()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE pedido
                SET estatus = %s
                WHERE folio = %s
                RETURNING folio, estatus;
                """,
                (nuevo_estatus, folio),
            )
            actualizado = cur.fetchone()
            if not actualizado:
                conn.rollback()
                return jsonify({"ok": False, "error": f"Pedido {folio} no encontrado"}), 404
        conn.commit()
        return jsonify(
            {
                "ok": True,
                "folio": actualizado[0],
                "estatus": actualizado[1],
            }
        )
    except psycopg2.Error as exc:
        conn.rollback()
        return jsonify({"ok": False, "error": exc.pgerror or str(exc)}), 400
    finally:
        conn.close()


if __name__ == "__main__":
    puerto = int(os.environ.get("API_PORT", "5000"))
    app.run(host="127.0.0.1", port=puerto, debug=True)
