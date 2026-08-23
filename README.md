# 🎙️ VoicePilot – Autonomous Data Analyst

VoicePilot is an AI-powered data analysis application that allows users to upload CSV or Excel datasets and analyze them using natural language or voice commands.

## 🚀 Features

- 📁 Upload CSV and Excel datasets
- 📊 Dataset overview and statistics
- 🔍 Data quality analysis
- 🧠 Automatic numerical and categorical column classification
- 📈 Statistical summary
- 📊 Automatic data visualizations
- 💬 Ask questions about your dataset using natural language
- 🤖 Autonomous AI Data Analyst
- 🎙️ Voice-based data analysis
- 🧠 Automatic tool selection for analysis
- 💡 AI-generated insights
- ⚡ Cached dataset loading for better performance

## 🏗️ Architecture

```text
                    🎙️ VoicePilot
                         |
              +----------+----------+
              |                     |
         Text Question         Voice Question
              |                     |
              |                Speech-to-Text
              |                     |
              +----------+----------+
                         |
                         v
                    AI Agent
                         |
                  Tool Selection
                         |
              +----------+----------+
              |                     |
          Data Analysis        Visualization
              |                     |
              +----------+----------+
                         |
                         v
                  Analysis Result
                         |
                         v
                    AI Insight