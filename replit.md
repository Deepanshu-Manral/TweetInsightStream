# Overview

This is a real-time Twitter sentiment analysis dashboard built with Streamlit. The application streams tweets based on search queries or hashtags, performs sentiment analysis using both VADER and TextBlob algorithms, and presents the results through interactive visualizations and real-time metrics. Users can monitor public sentiment trends, analyze tweet patterns over time, and gain insights into social media conversations around specific topics.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Streamlit Web Framework**: Single-page application with real-time updates and interactive widgets
- **Plotly Visualization Engine**: Interactive charts including time series, sentiment distribution, and real-time metrics
- **Session State Management**: Maintains application state across user interactions using Streamlit's session state

## Backend Architecture
- **Modular Component Design**: Separated into distinct classes for specific responsibilities:
  - `TwitterClient`: Handles Twitter API v1.1 and v2 integration using Tweepy
  - `SentimentAnalyzer`: Processes text sentiment using VADER and TextBlob algorithms
  - `DataProcessor`: Manages data transformation and time-series analysis
- **Real-time Data Processing**: Deque-based circular buffer (max 1000 tweets) for memory-efficient streaming
- **Threading Support**: Background processing capabilities for continuous data streams

## Data Processing Pipeline
- **Dual Sentiment Analysis**: VADER (lexicon-based) and TextBlob (machine learning-based) for comprehensive sentiment scoring
- **Text Preprocessing**: URL removal, mention/hashtag processing, stopword filtering, and stemming using NLTK
- **Time-series Aggregation**: 5-minute time bins for trend analysis and pattern detection
- **Real-time Metrics Calculation**: Live sentiment distribution, average scores, and tweet volume tracking

## Authentication and Authorization
- **Environment Variable Configuration**: Secure credential management through environment variables
- **OAuth 1.0a Integration**: Twitter API authentication using consumer keys and access tokens
- **Bearer Token Support**: Twitter API v2 authentication for enhanced features

# External Dependencies

## Social Media APIs
- **Twitter API v1.1 & v2**: Tweet streaming, search, and user data access via Tweepy library
- **Rate Limiting Compliance**: Built-in rate limit handling for sustained data collection

## Natural Language Processing
- **NLTK Library**: Sentiment analysis (VADER), text tokenization, stopwords, and stemming
- **TextBlob**: Additional sentiment analysis and text processing capabilities

## Data Visualization and UI
- **Streamlit**: Web application framework with real-time updates and interactive components
- **Plotly Express & Graph Objects**: Interactive charts, time series plots, and dashboard visualizations
- **Pandas**: Data manipulation, time series processing, and DataFrame operations

## Python Libraries
- **Threading**: Concurrent processing for background tasks
- **Collections (deque)**: Memory-efficient circular buffer for tweet storage
- **Datetime**: Time-based analysis and data aggregation
- **OS**: Environment variable access for secure configuration
- **Logging**: Error tracking and debugging capabilities