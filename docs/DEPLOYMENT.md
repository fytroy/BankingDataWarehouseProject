# Production Deployment Guide

## Prerequisites

- SQL Server (2016 or later)
- Python 3.8+
- ODBC Driver 17 for SQL Server

## 1. Environment Setup

```bash
# Copy environment template
cp .env.template .env

# Edit with your values
notepad .env