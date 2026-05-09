#!/bin/bash
# setup.sh — Instala todo el entorno automáticamente

echo "🎓 Tutor Inteligente de IA — Setup"
echo "==================================="

# 1. Crear entorno virtual
echo "[1/3] Creando entorno virtual..."
python3 -m venv venv
source venv/bin/activate

# 2. Instalar dependencias
echo "[2/3] Instalando dependencias..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# 3. Crear carpetas necesarias
echo "[3/3] Creando carpetas..."
mkdir -p docs chroma_store

echo ""
echo "✅ Setup completo."
echo ""
echo "Próximos pasos:"
echo "  1. Activa el venv    : source venv/bin/activate"
echo "  2. Copia tus docs    : cp tu_archivo.pdf ./docs/"
echo "  3. Indexa            : cd src && python indexer.py"
echo "  4. Chatea            : cd src && python retriever.py"
