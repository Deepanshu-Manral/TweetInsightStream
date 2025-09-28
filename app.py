import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
import threading
from datetime import datetime, timedelta
import os
from collections import deque

from twitter_client import TwitterClient
from sentiment_analyzer import SentimentAnalyzer
from data_processor import DataProcessor
from utils import format_tweet_text, get_sentiment_color, calculate_metrics
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="Twitter Sentiment Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'tweets_data' not in st.session_state:
    st.session_state.tweets_data = deque(maxlen=1000)
if 'is_streaming' not in st.session_state:
    st.session_state.is_streaming = False
if 'twitter_client' not in st.session_state:
    st.session_state.twitter_client = None
if 'sentiment_analyzer' not in st.session_state:
    st.session_state.sentiment_analyzer = SentimentAnalyzer()
if 'data_processor' not in st.session_state:
    st.session_state.data_processor = DataProcessor()

def initialize_twitter_client():
    """Initialize Twitter client with API credentials"""
    try:
        twitter_client = TwitterClient(
            bearer_token=os.getenv("TWITTER_BEARER_TOKEN", ""),
            consumer_key=os.getenv("TWITTER_CONSUMER_KEY", ""),
            consumer_secret=os.getenv("TWITTER_CONSUMER_SECRET", ""),
            access_token=os.getenv("TWITTER_ACCESS_TOKEN", ""),
            access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")
        )
        return twitter_client
    except Exception as e:
        st.error(f"Failed to initialize Twitter client: {str(e)}")
        return None

def stream_tweets(keywords, tweet_count=10):
    """Stream tweets in background thread"""
    if st.session_state.twitter_client is None:
        return
    
    try:
        result = st.session_state.twitter_client.search_tweets(keywords, count=tweet_count)
        
        # Handle API errors
        if isinstance(result, dict) and result.get('error'):
            st.error(f"Twitter API Error: {result.get('error_message', 'Unknown error')}")
            return
        
        tweets = result if isinstance(result, list) else []
        
        for tweet in tweets:
            if not st.session_state.is_streaming:
                break
                
            # Analyze sentiment
            sentiment_scores = st.session_state.sentiment_analyzer.analyze_sentiment(tweet['text'])
            
            # Process and store tweet data
            processed_tweet = {
                'id': tweet['id'],
                'text': tweet['text'],
                'created_at': tweet['created_at'],
                'user': tweet['user'],
                'sentiment_scores': sentiment_scores,
                'sentiment_label': sentiment_scores['label'],
                'compound_score': sentiment_scores['compound'],
                'vader_scores': sentiment_scores['vader'],
                'textblob_scores': sentiment_scores['textblob']
            }
            
            st.session_state.tweets_data.append(processed_tweet)
            
            # Small delay to prevent overwhelming the API
            time.sleep(0.1)
            
    except Exception as e:
        st.error(f"Error streaming tweets: {str(e)}")

def main():
    # Title and header
    st.title("🐦 Twitter Sentiment Analysis Dashboard")
    st.markdown("Real-time sentiment analysis of Twitter data using VADER and TextBlob for comparison")
    
    # Sidebar controls
    st.sidebar.header("🔧 Controls")
    
    # API Status check
    if st.session_state.twitter_client is None:
        st.session_state.twitter_client = initialize_twitter_client()
    
    api_status = "🟢 Connected" if st.session_state.twitter_client and st.session_state.twitter_client.test_connection() else "🔴 Disconnected"
    st.sidebar.markdown(f"**Twitter API Status:** {api_status}")
    
    # Keywords input
    keywords_input = st.sidebar.text_input(
        "Keywords/Hashtags",
        value="python, AI, #MachineLearning",
        help="Enter keywords or hashtags separated by commas"
    )
    
    keywords = [keyword.strip() for keyword in keywords_input.split(',') if keyword.strip()]
    
    # Tweet count slider
    tweet_count = st.sidebar.slider("Tweets per fetch", min_value=5, max_value=50, value=10)
    
    # Streaming controls
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        start_disabled = st.session_state.is_streaming or api_status == "🔴 Disconnected"
        if st.button("🚀 Start Streaming", disabled=start_disabled, key="start_stream"):
            if not keywords:
                st.error("Please enter at least one keyword!")
            else:
                st.session_state.is_streaming = True
                st.success("Streaming started!")
                st.rerun()
    
    with col2:
        if st.button("⏹️ Stop Streaming", disabled=not st.session_state.is_streaming):
            st.session_state.is_streaming = False
            st.success("Streaming stopped!")
            st.rerun()
    
    # Clear data button
    if st.sidebar.button("🗑️ Clear Data"):
        st.session_state.tweets_data.clear()
        st.success("Data cleared!")
        st.rerun()
    
    # Demo mode toggle (always available for testing)
    st.sidebar.markdown("---")
    demo_mode = st.sidebar.checkbox("Demo Mode (sample data)", value=False)
    if demo_mode and st.sidebar.button("Load Sample Data", key="demo_load"):
        # Create offline sample data without API dependency
        keyword = keywords[0] if keywords else "technology"
        sample_texts = [
            f"Really excited about {keyword}! This is amazing technology that will change everything!",
            f"Not sure about {keyword}. Mixed feelings on this development.",
            f"Absolutely love working with {keyword}. Best innovation I've seen!",
            f"{keyword} is terrible. Worst experience ever, very disappointed.",
            f"Learning {keyword} today. Pretty interesting and useful stuff.",
            f"Why is {keyword} so complicated? Need better documentation.",
            f"Just finished a project with {keyword}. Great results and happy with outcome!",
            f"{keyword} community is so helpful and supportive! Love the collaboration.",
            f"Having trouble with {keyword}. Anyone can help with this issue?",
            f"Amazing tutorial on {keyword}. Highly recommended for beginners!"
        ]
        
        sample_users = ['techguru', 'developer123', 'coder_girl', 'ai_enthusiast', 'data_scientist', 
                       'ml_expert', 'python_lover', 'tech_newbie', 'senior_dev', 'student_coder']
        
        for i, text in enumerate(sample_texts[:tweet_count]):
            sentiment_scores = st.session_state.sentiment_analyzer.analyze_sentiment(text)
            processed_tweet = {
                'id': f'demo_{i}_{random.randint(1000, 9999)}',
                'text': text,
                'created_at': datetime.now() - timedelta(minutes=random.randint(1, 60)),
                'user': random.choice(sample_users),
                'sentiment_scores': sentiment_scores,
                'sentiment_label': sentiment_scores['label'],
                'compound_score': sentiment_scores['compound'],
                'vader_scores': sentiment_scores['vader'],
                'textblob_scores': sentiment_scores['textblob']
            }
            st.session_state.tweets_data.append(processed_tweet)
        
        st.success(f"Loaded {len(sample_texts[:tweet_count])} sample tweets for demo")
        st.rerun()
    
    # Auto-refresh toggle
    auto_refresh = st.sidebar.checkbox("Auto-refresh (5s)", value=True)
    
    # Main content area
    if len(st.session_state.tweets_data) == 0:
        st.info("📊 No data available. Start streaming to see real-time sentiment analysis!")
        return
    
    # Convert data to DataFrame
    df = pd.DataFrame(list(st.session_state.tweets_data))
    df = st.session_state.data_processor.process_dataframe(df)
    
    # Calculate metrics
    metrics = calculate_metrics(df)
    
    # Display metrics
    st.header("📈 Live Sentiment Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Tweets", metrics['total_tweets'])
    
    with col2:
        st.metric(
            "Positive", 
            f"{metrics['positive_count']} ({metrics['positive_percent']:.1f}%)",
            delta=f"{metrics['positive_percent']:.1f}%"
        )
    
    with col3:
        st.metric(
            "Negative", 
            f"{metrics['negative_count']} ({metrics['negative_percent']:.1f}%)",
            delta=f"-{metrics['negative_percent']:.1f}%"
        )
    
    with col4:
        st.metric(
            "Neutral", 
            f"{metrics['neutral_count']} ({metrics['neutral_percent']:.1f}%)",
            delta=f"{metrics['neutral_percent']:.1f}%"
        )
    
    # Sentiment distribution pie chart
    st.header("🥧 Sentiment Distribution")
    
    fig_pie = px.pie(
        values=[metrics['positive_count'], metrics['negative_count'], metrics['neutral_count']],
        names=['Positive', 'Negative', 'Neutral'],
        color_discrete_map={'Positive': '#2E8B57', 'Negative': '#DC143C', 'Neutral': '#4682B4'},
        title="Current Sentiment Distribution"
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)
    
    # Historical sentiment trends
    st.header("📊 Historical Sentiment Trends")
    
    # Group by time intervals for trending
    df_trends = st.session_state.data_processor.create_time_series(df)
    
    if len(df_trends) > 1:
        fig_trends = px.line(
            df_trends, 
            x='timestamp', 
            y=['positive_avg', 'negative_avg', 'neutral_avg'],
            title="Sentiment Trends Over Time",
            labels={'value': 'Average Sentiment Score', 'timestamp': 'Time'},
            color_discrete_map={
                'positive_avg': '#2E8B57',
                'negative_avg': '#DC143C', 
                'neutral_avg': '#4682B4'
            }
        )
        fig_trends.update_layout(legend_title="Sentiment Type")
        st.plotly_chart(fig_trends, use_container_width=True)
    else:
        st.info("Need more data points to show trends. Keep streaming!")
    
    # VADER vs TextBlob Comparison
    st.header("⚖️ VADER vs TextBlob Comparison")
    
    if 'vader_scores' in df.columns and 'textblob_scores' in df.columns:
        # Extract scores for comparison
        vader_compounds = []
        textblob_polarities = []
        agreements = []
        
        for _, row in df.iterrows():
            vader_data = row.get('vader_scores', {})
            textblob_data = row.get('textblob_scores', {})
            
            vader_compounds.append(vader_data.get('compound', 0))
            textblob_polarities.append(textblob_data.get('polarity', 0))
            
            vader_label = vader_data.get('label', 'neutral')
            textblob_label = textblob_data.get('label', 'neutral')
            agreements.append(vader_label == textblob_label)
        
        # Agreement percentage
        agreement_pct = (sum(agreements) / len(agreements)) * 100 if agreements else 0
        st.metric("Method Agreement", f"{agreement_pct:.1f}%")
        
        # Scatter plot comparing VADER compound vs TextBlob polarity
        fig_scatter = px.scatter(
            x=vader_compounds,
            y=textblob_polarities,
            title="VADER Compound vs TextBlob Polarity",
            labels={'x': 'VADER Compound Score', 'y': 'TextBlob Polarity'},
            color=[get_sentiment_color(df.iloc[i]['sentiment_label']) for i in range(len(df))]
        )
        fig_scatter.add_hline(y=0, line_dash="dash", line_color="gray")
        fig_scatter.add_vline(x=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Sentiment score distribution
    st.header("📈 Sentiment Score Distribution")
    
    fig_hist = px.histogram(
        df, 
        x='compound_score', 
        nbins=30,
        title="Distribution of VADER Compound Sentiment Scores",
        labels={'compound_score': 'Compound Sentiment Score', 'count': 'Number of Tweets'},
        color_discrete_sequence=['#4682B4']
    )
    fig_hist.add_vline(x=0.05, line_dash="dash", line_color="green", annotation_text="Positive Threshold")
    fig_hist.add_vline(x=-0.05, line_dash="dash", line_color="red", annotation_text="Negative Threshold")
    st.plotly_chart(fig_hist, use_container_width=True)
    
    # Recent tweets with sentiment
    st.header("🐦 Recent Tweets with Sentiment Analysis")
    
    # Show latest tweets
    recent_tweets = df.tail(10).iloc[::-1]  # Show last 10 tweets, most recent first
    
    for _, tweet in recent_tweets.iterrows():
        sentiment_color = get_sentiment_color(tweet['sentiment_label'])
        
        with st.container():
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.markdown(f"**@{tweet['user']}** - {tweet['created_at'].strftime('%H:%M:%S')}")
                st.markdown(f"{format_tweet_text(tweet['text'])}")
                
                # Sentiment scores - both VADER and TextBlob
                vader_scores = tweet.get('vader_scores', tweet['sentiment_scores'].get('vader', {}))
                textblob_scores = tweet.get('textblob_scores', tweet['sentiment_scores'].get('textblob', {}))
                
                vader_text = f"VADER - Pos: {vader_scores.get('pos', 0):.2f} | Neg: {vader_scores.get('neg', 0):.2f} | Neu: {vader_scores.get('neu', 0):.2f} | Compound: {vader_scores.get('compound', 0):.2f}"
                textblob_text = f"TextBlob - Polarity: {textblob_scores.get('polarity', 0):.2f} | Subjectivity: {textblob_scores.get('subjectivity', 0):.2f}"
                
                st.caption(vader_text)
                st.caption(textblob_text)
                
                # Agreement indicator
                vader_label = vader_scores.get('label', 'neutral')
                textblob_label = textblob_scores.get('label', 'neutral')
                agreement = "✅" if vader_label == textblob_label else "❌"
                st.caption(f"Agreement: {agreement} (VADER: {vader_label}, TextBlob: {textblob_label})")
            
            with col2:
                st.markdown(
                    f"<div style='background-color: {sentiment_color}; color: white; padding: 10px; border-radius: 5px; text-align: center;'>"
                    f"<strong>{tweet['sentiment_label'].upper()}</strong><br>"
                    f"{tweet['compound_score']:.2f}"
                    f"</div>", 
                    unsafe_allow_html=True
                )
            
            st.divider()
    
    # Background streaming
    if st.session_state.is_streaming and keywords:
        # Start streaming in background
        threading.Thread(
            target=stream_tweets, 
            args=(keywords, tweet_count), 
            daemon=True
        ).start()
    
    # Auto-refresh logic
    if auto_refresh and st.session_state.is_streaming:
        time.sleep(5)
        st.rerun()

if __name__ == "__main__":
    main()
