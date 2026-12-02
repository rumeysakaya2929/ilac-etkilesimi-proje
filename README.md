---
title: AI Drug Interaction System
emoji: 💊
colorFrom: pink
colorTo: gray
sdk: docker
pinned: false
license: mit
---

# 💊 AI Drug Interaction System

An AI-assisted mobile application developed as part of an Artificial Intelligence course project. The system retrieves relevant medication interaction records and uses Google Gemini to generate a natural-language analysis.

## Overview

The application allows users to select multiple medications and request an interaction analysis. The backend searches a ChromaDB collection for relevant records and passes the retrieved information to the Gemini model. The generated response is then displayed in the Flutter mobile application.

The project demonstrates a Retrieval-Augmented Generation (RAG) workflow that combines information retrieval with a large language model.

## Features

- Create a basic user profile
- View and manually add medications
- Select multiple medications for analysis
- Retrieve related interaction records from ChromaDB
- Generate AI-assisted analysis using Google Gemini
- Display analysis results in the mobile application

## How It Works

1. The user selects two or more medications in the mobile application.
2. The Flutter application sends the medication list to the backend through a FastAPI endpoint.
3. The backend creates medication pairs and searches ChromaDB for related interaction records.
4. The retrieved records and medication list are sent to Google Gemini.
5. The generated analysis is returned through the API and displayed in the mobile application.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API |
| Google Gemini API | AI integration |
| ChromaDB | Vector database |
| RAG | Information retrieval and generation |
| Pandas | Data processing |
| Flutter & Dart | Mobile application |
| Docker | Containerization |

## Project Structure

- `main.py` – Backend API and Gemini integration
- `veri_temizleme.py` – Data cleaning
- `veritabani_olustur.py` – Vector database creation
- `ilac-etkilesim-api/` – Backend files
- `ilac_etkilesimi_mobil/` – Flutter mobile application

## Disclaimer

This project is an educational software prototype and has not been clinically validated. Its outputs may be incomplete or incorrect and must not be used to make decisions about medication, dosage, or treatment. Always consult a qualified healthcare professional. Do not enter real personal or health information into the application.
