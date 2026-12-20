DataOps Intelligence — RAG Troubleshooting Assistant

A production-oriented Retrieval-Augmented Generation (RAG) application designed to assist data engineers with troubleshooting Airflow, PySpark, PostgreSQL, Kafka, dbt and data quality issues.

Business Problem

Data engineers frequently spend time searching documentation and troubleshooting runbooks to resolve pipeline failures. This project provides a centralized, context-aware troubleshooting assistant that generates grounded answers with source citations.

Key Features

Document ingestion for PDF, TXT and Markdown files.

Incremental indexing using content hashing.

Semantic and BM25 hybrid retrieval.

Reciprocal Rank Fusion (RRF).

Source citation validation.

Relevance-based abstention.

REST APIs using FastAPI.

Interactive Streamlit chatbot.

API key authentication and sliding-window rate limiting.

Basic prompt injection detection and output validation.

Automated evaluation and regression testing.

Application logging and latency tracking.

Architecture

User
  |
Streamlit Frontend
  |
FastAPI Backend
  |
Authentication & Rate Limiting
  |
Input Guardrails
  |
Hybrid Retrieval
  |-- BM25 Search
  |-- ChromaDB Semantic Search
  |
Reciprocal Rank Fusion
  |
Relevance Guardrail
  |
Ollama LLM
  |
Citation & Output Validation
  |
Grounded Response

Technology Stack

Component

Technology

Language

Python

Backend

FastAPI, Uvicorn

Frontend

Streamlit

LLM

Qwen2.5 1.5B

Embeddings

Nomic Embed Text (768 dimensions)

Vector Database

ChromaDB

Keyword Retrieval

BM25

Rank Fusion

RRF

Model Serving

Ollama

Testing

Pytest

Version Control

Git, GitHub