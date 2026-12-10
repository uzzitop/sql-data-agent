from pathlib import Path
import yaml


def cargar_preguntas():
    ruta=Path(__file__).parent/"dorado"/"preguntas.yaml"

    with open(ruta,encoding="utf-8") as f:
        preguntas=yaml.safe_load(f)

    return preguntas

def test_yaml_es_lista():
    preguntas = cargar_preguntas()

    assert isinstance(preguntas,list),"El YAML debe ser una lista de preguntas"    

def test_ids_unicos():

    preguntas = cargar_preguntas()
    vistos=set()

    for pregunta in preguntas:
        assert pregunta["id"] not in vistos, f"El id :{pregunta['id']} esta repetido"
        vistos.add(pregunta["id"])


def test_campos_completos():
    preguntas = cargar_preguntas()
    campos= ["id","categoria","question","sql","expected"]
    for pregunta in preguntas:
        for campo in campos:
            assert campo in pregunta, f"falta {campo} en la pregunta {pregunta['id']}"


def test_categoria_valida():

    preguntas = cargar_preguntas()
    categorias_validas = ["facil", "join", "fechas"]
    for pregunta in preguntas:

        assert pregunta["categoria"] in categorias_validas,f"La categoria {pregunta['categoria']} no es valida en la pregunta {pregunta['id']}"