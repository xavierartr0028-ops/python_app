from flask import Flask, render_template, request, jsonify
import json, os

app = Flask(__name__)

ARCHIVO = "categorias_data.json"
ARCHIVO_ORDEN = "orden_categorias.json"

def cargar_json(path, default):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return default

def guardar_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

# Cargar datos
data = cargar_json(ARCHIVO, {"General": []})
orden = cargar_json(ARCHIVO_ORDEN, list(data.keys()))

@app.route("/")
def index():
    return render_template("index.html", data=data, orden=orden)

@app.route("/agregar_categoria", methods=["POST"])
def agregar_categoria():
    nombre = request.json["categoria"]
    if nombre not in data:
        data[nombre] = []
        orden.append(nombre)
        guardar_json(ARCHIVO, data)
        guardar_json(ARCHIVO_ORDEN, orden)
    return jsonify({"ok": True})

@app.route("/agregar_producto", methods=["POST"])
def agregar_producto():
    producto = request.json
    cat = producto["categoria"]
    data[cat].append({
        "producto": producto["producto"],
        "cantidad": producto["cantidad"],
        "precioUnitario": producto["precio"]
    })
    guardar_json(ARCHIVO, data)
    return jsonify({"ok": True})

@app.route("/eliminar_producto", methods=["POST"])
def eliminar_producto():
    datos = request.json
    cat = datos["categoria"]
    index = datos["index"]
    data[cat].pop(index)
    guardar_json(ARCHIVO, data)
    return jsonify({"ok": True})

@app.route("/mover", methods=["POST"])
def mover():
    req = request.json
    cat = req["categoria"]
    direccion = req["direccion"]
    pos = orden.index(cat)

    if direccion == "arriba" and pos > 0:
        orden[pos], orden[pos-1] = orden[pos-1], orden[pos]
    elif direccion == "abajo" and pos < len(orden)-1:
        orden[pos], orden[pos+1] = orden[pos+1], orden[pos]

    guardar_json(ARCHIVO_ORDEN, orden)
    return jsonify({"ok": True})

@app.route("/eliminar_categoria", methods=["POST"])
def eliminar_categoria():
    cat = request.json["categoria"]
    if cat != "General":
        data["General"].extend(data[cat])
        del data[cat]
        orden.remove(cat)
        guardar_json(ARCHIVO, data)
        guardar_json(ARCHIVO_ORDEN, orden)
    return jsonify({"ok": True})

@app.post("/sumar_producto")
def sumar_producto():
    data = request.json
    data_inv = cargar_json(ARCHIVO, {})
    item = data_inv[data["categoria"]][data["index"]]
    item["cantidad"] += 1
    guardar_json(ARCHIVO, data_inv)
    return "ok"

@app.post("/restar_producto")
def restar_producto():
    data = request.json
    data_inv = cargar_json(ARCHIVO, {})
    item = data_inv[data["categoria"]][data["index"]]
    if item["cantidad"] > 0:
        item["cantidad"] -= 1
    guardar_json(ARCHIVO, data_inv)
    return "ok"

@app.get("/obtener_producto")
def obtener_producto():
    cat = request.args.get("categoria")
    idx = int(request.args.get("index"))
    data_inv = cargar_json(ARCHIVO, {})
    return data_inv[cat][idx]

@app.post("/editar_producto")
def editar_producto():
    data = request.json
    data_inv = cargar_json(ARCHIVO, {})
    item = data_inv[data["categoria"]][data["index"]]
    item["producto"] = data["producto"]
    item["cantidad"] = data["cantidad"]
    item["precioUnitario"] = data["precio"]
    guardar_json(ARCHIVO, data_inv)
    return "ok"

app.run(host="0.0.0.0", port=8080, debug=True)