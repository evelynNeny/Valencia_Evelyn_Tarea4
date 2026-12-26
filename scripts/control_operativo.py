
import argparse
import json
import math
import time
import urllib.request
import urllib.error
from pathlib import Path


def solicitar(url, timeout):
    inicio = time.perf_counter()

    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=timeout) as response:
            codigo = response.status
            contenido = response.read().decode("utf-8")

    except urllib.error.HTTPError as error:
        codigo = error.code
        contenido = error.read().decode("utf-8", errors="replace")

    except Exception as error:
        codigo = None
        contenido = str(error)

    latencia = (time.perf_counter() - inicio) * 1000
    return codigo, contenido, latencia


def percentil90(valores):
    ordenados = sorted(valores)
    posicion = math.ceil(0.90 * len(ordenados)) - 1
    return round(ordenados[posicion], 2)


def ejecutar(args):
    base = args.base_url.rstrip("/")
    resultados = []
    latencias = []
    errores = 0

    rutas = [
        ("/salud", "salud"),
        ("/pedidos/limite", "pedidos")
    ]

    for ruta, tipo in rutas:
        correctas = 0
        print(f"\nComprobando {ruta}...")

        for numero in range(1, args.solicitudes + 1):
            codigo, contenido, latencia = solicitar(
                base + ruta, args.timeout
            )

            latencias.append(latencia)
            correcto = codigo == 200

            if correcto and tipo == "pedidos":
                try:
                    datos = json.loads(contenido)
                    correcto = (
                        datos.get("limite_pedidos")
                        == args.limite_esperado
                    )
                except (ValueError, AttributeError):
                    correcto = False

            if correcto:
                correctas += 1
            else:
                errores += 1

            resultados.append({
                "ruta": ruta,
                "solicitud": numero,
                "http": codigo,
                "latencia_ms": round(latencia, 2),
                "correcta": correcto
            })

        print(f"Correctas: {correctas}/{args.solicitudes}")

    total = len(resultados)
    tasa = round(errores / total * 100, 2)
    p90 = percentil90(latencias)

    aprobado = tasa <= 1 and p90 <= 500

    informe = {
        "tipo_datos": "MEDICIONES REALES LOCALES",
        "escenario": args.escenario,
        "imagen": args.imagen,
        "limite_esperado": args.limite_esperado,
        "solicitudes_por_ruta": args.solicitudes,
        "total_solicitudes": total,
        "errores": errores,
        "tasa_errores_porcentaje": tasa,
        "latencia_p90_ms": p90,
        "aprobado": aprobado,
        "resultados": resultados
    }

    archivo = Path(args.output)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(
        json.dumps(informe, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n========== RESULTADO ==========")
    print(f"Total solicitudes: {total}")
    print(f"Errores: {errores}")
    print(f"Tasa de errores: {tasa}%")
    print(f"Latencia p90: {p90} ms")
    print(f"Resultado: {'APROBADO' if aprobado else 'RECHAZADO'}")
    print(f"Informe: {archivo}")

    return 0 if aprobado else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8080")
    parser.add_argument("--limite-esperado", type=int, default=5)
    parser.add_argument("--solicitudes", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--escenario", default="no especificado")
    parser.add_argument("--imagen", default="no especificada")
    parser.add_argument("--output", default="resultados/operativo.json")

    args = parser.parse_args()

    if args.solicitudes < 1:
        parser.error("--solicitudes debe ser mayor que cero")

    raise SystemExit(ejecutar(args))
