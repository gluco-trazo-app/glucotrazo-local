"""Pruebas de los riesgos de las herramientas, sin simular servicios del equipo."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("configuracion", ROOT / "scripts/configuracion.py")
config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(config)


class HerramientasTest(unittest.TestCase):
    def test_generacion_conserva_claves_y_es_idempotente(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / ".env"
            ruta.write_text("OPENAI_API_KEY='externa de prueba'\nAPI_TOKEN_ANALISTA=ya-configurado\nJWT_SECRET=cambia-esto-ejemplo\n# comentario\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as salida:
                config.generar(ruta)
                primera = ruta.read_bytes()
                config.generar(ruta)
            valores = config.leer(ruta)
            self.assertEqual(primera, ruta.read_bytes())
            self.assertEqual(valores["OPENAI_API_KEY"], "externa de prueba")
            self.assertEqual(valores["API_TOKEN_ANALISTA"], "ya-configurado")
            self.assertEqual(len(valores["JWT_SECRET"]), 64)
            self.assertNotIn(valores["JWT_SECRET"], salida.getvalue())
            self.assertNotIn("externa de prueba", salida.getvalue())

    def test_env_no_ejecuta_shell(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / ".env"
            ruta.write_text('KEY=$(echo nunca-ejecutar)\nOTRO="literal # y espacios"\n', encoding="utf-8")
            self.assertEqual(config.leer(ruta)["KEY"], "$(echo nunca-ejecutar)")
            self.assertEqual(config.leer(ruta)["OTRO"], "literal # y espacios")

    def test_busqueda_detecta_archivo_nuevo_sin_revelar_secreto(self):
        with tempfile.TemporaryDirectory() as temporal:
            repo = Path(temporal) / "local"
            (repo / "scripts").mkdir(parents=True)
            shutil.copy(ROOT / "scripts/buscar_secretos.py", repo / "scripts")
            subprocess.run(["git", "init", str(repo)], check=True, capture_output=True)
            (repo / ".gitignore").write_text(".env\n", encoding="utf-8")
            secreto = "sk-" + "Z" * 24
            (repo / ".env").write_text(secreto, encoding="utf-8")
            limpio = subprocess.run([sys.executable, str(repo / "scripts/buscar_secretos.py"), "--solo-local"], capture_output=True, text=True)
            self.assertEqual(limpio.returncode, 0, limpio.stdout + limpio.stderr)
            (repo / "accidente.txt").write_text(secreto, encoding="utf-8")
            riesgo = subprocess.run([sys.executable, str(repo / "scripts/buscar_secretos.py"), "--solo-local"], capture_output=True, text=True)
            self.assertEqual(riesgo.returncode, 1)
            self.assertIn("accidente.txt:1", riesgo.stdout)
            self.assertNotIn(secreto, riesgo.stdout + riesgo.stderr)

    def test_puertos_rechaza_agente_expuesto_y_falso_exito_sin_containers(self):
        import json
        base = [{"Service": s, "State": "running", "Health": "healthy", "Publishers": [{"URL": "127.0.0.1", "PublishedPort": p}]} for s, p in [("api", 8000), ("web", 8080)]]
        base.extend({"Service": s, "State": "running", "Health": "healthy", "Publishers": []} for s in ("db", "orquestador", "comidas", "glucosa", "analista", "telegram"))
        comando = [sys.executable, str(ROOT / "scripts/verificar_puertos.py")]
        valido = subprocess.run(comando, input=json.dumps(base), capture_output=True, text=True)
        self.assertEqual(valido.returncode, 0, valido.stderr)
        agente = {"Service": "comidas", "State": "running", "Health": "healthy", "Publishers": [{"URL": "0.0.0.0", "PublishedPort": 8002}]}
        invalido = subprocess.run(comando, input=json.dumps(base + [agente]), capture_output=True, text=True)
        self.assertNotEqual(invalido.returncode, 0)
        vacio = subprocess.run(comando, input="", capture_output=True, text=True)
        self.assertNotEqual(vacio.returncode, 0)
        incompleto = subprocess.run(comando, input=json.dumps(base[:2]), capture_output=True, text=True)
        self.assertNotEqual(incompleto.returncode, 0)

    def test_versiones_rechaza_repos_ausentes(self):
        with tempfile.TemporaryDirectory() as temporal:
            repo = Path(temporal) / "local"
            (repo / "scripts").mkdir(parents=True)
            shutil.copy(ROOT / "scripts/verificar_versiones.py", repo / "scripts")
            resultado = subprocess.run([sys.executable, str(repo / "scripts/verificar_versiones.py")], capture_output=True, text=True)
            self.assertEqual(resultado.returncode, 1)
            self.assertIn("falta pyproject.toml", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
