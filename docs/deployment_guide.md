# Deployment Guide

## Architecture Requirements
- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- Python 3.8+ (untuk Local Testing)

## Environment Setup
1. Salin file `.env.example` menjadi `.env`.
2. Sesuaikan `REDIS_HOST` dan konfigurasi *timeout* Raft sesuai kebutuhan latensi jaringan Anda.

## Running the Cluster
Sistem dikonfigurasi untuk menjalankan 3 *Application Nodes* dan 1 *Redis Instance* sebagai State Store.
```bash
docker-compose -f docker/docker-compose.yml up --build