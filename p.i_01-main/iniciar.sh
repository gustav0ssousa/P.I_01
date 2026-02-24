#!/bin/bash

echo "========================================================"
echo "  ⚖️  SISTEMA IDP JURÍDICO - INICIALIZANDO..."
echo "========================================================"
echo ""

# 1. Verifica Docker
if ! command -v docker &> /dev/null
then
    echo "❌ ERRO: Docker não encontrado."
    exit
fi

echo "[1/3] Parando containers antigos..."
docker compose down > /dev/null 2>&1

echo "[2/3] Construindo e iniciando a arquitetura (App + Banco)..."
echo "      Isso pode levar alguns segundos..."

# Sobe os containers em modo 'detached' (background) e constrói se necessário
docker compose up -d --build

echo "[3/3] Aguardando o sistema ficar pronto..."
sleep 5

echo ""
echo "✅ SISTEMA ONLINE!"
echo "   Acesse: http://localhost:8501"
echo ""
echo "   Para desligar o sistema depois, rode: docker compose down"
echo "========================================================"

# Abre o navegador automaticamente no Linux
xdg-open http://localhost:8501 > /dev/null 2>&1 &
