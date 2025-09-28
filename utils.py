import re
from datetime import datetime
import pandas as pd

def format_tweet_text(text, max_length=200):
    """Format tweet text for display"""
    if not text:
        return ""
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length] + "..."
    
    # Make hashtags and mentions bold
    text = re.sub(r'(#\w+)', r'**\1**', text)
    text = re.sub(r'(@\w+)', r'**\1**', text)
    
    return text

def get_sentiment_color(sentiment_label):
    """Get color for sentiment label"""
    color_map = {
        'positive': '#2E8B57',  # Sea Green
        'negative': '#DC143C',  # Crimson
        'neutral': '#4682B4'    # Steel Blue
    }
    return color_map.get(sentiment_label.lower(), '#808080')

def calculate_metrics(df):
    """Calculate sentiment metrics from DataFrame"""
    if df.empty:
        return {
            'total_tweets': 0,
            'positive_count': 0,
            'negative_count': 0,
            'neutral_count': 0,
            'positive_percent': 0.0,
            'negative_percent': 0.0,
            'neutral_percent': 0.0,
            'average_compound': 0.0
        }
    
    total_tweets = len(df)
    
    # Count sentiments
    sentiment_counts = df['sentiment_label'].value_counts()
    positive_count = sentiment_counts.get('positive', 0)
    negative_count = sentiment_counts.get('negative', 0)
    neutral_count = sentiment_counts.get('neutral', 0)
    
    # Calculate percentages
    positive_percent = (positive_count / total_tweets) * 100 if total_tweets > 0 else 0
    negative_percent = (negative_count / total_tweets) * 100 if total_tweets > 0 else 0
    neutral_percent = (neutral_count / total_tweets) * 100 if total_tweets > 0 else 0
    
    # Average compound score
    average_compound = df['compound_score'].mean() if 'compound_score' in df.columns else 0.0
    
    return {
        'total_tweets': total_tweets,
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
        'positive_percent': positive_percent,
        'negative_percent': negative_percent,
        'neutral_percent': neutral_percent,
        'average_compound': average_compound
    }

def format_timestamp(timestamp):
    """Format timestamp for display"""
    if isinstance(timestamp, str):
        timestamp = pd.to_datetime(timestamp)
    
    return timestamp.strftime("%H:%M:%S")

def clean_hashtag(hashtag):
    """Clean hashtag for processing"""
    return hashtag.lower().replace('#', '')

def extract_mentions(text):
    """Extract user mentions from tweet text"""
    if not text:
        return []
    
    mentions = re.findall(r'@(\w+)', text)
    return mentions

def extract_hashtags(text):
    """Extract hashtags from tweet text"""
    if not text:
        return []
    
    hashtags = re.findall(r'#(\w+)', text)
    return [tag.lower() for tag in hashtags]

def calculate_engagement_score(like_count, retweet_count, reply_count):
    """Calculate engagement score for a tweet"""
    # Simple weighted engagement score
    return (like_count * 1) + (retweet_count * 2) + (reply_count * 1.5)

def get_time_ago(timestamp):
    """Get human-readable time difference"""
    if isinstance(timestamp, str):
        timestamp = pd.to_datetime(timestamp)
    
    now = datetime.now()
    diff = now - timestamp.replace(tzinfo=None)
    
    if diff.days > 0:
        return f"{diff.days}d ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours}h ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes}m ago"
    else:
        return "just now"

def validate_keywords(keywords):
    """Validate and clean keywords input"""
    if not keywords:
        return []
    
    if isinstance(keywords, str):
        keywords = [kw.strip() for kw in keywords.split(',') if kw.strip()]
    
    # Remove empty keywords and duplicates
    clean_keywords = []
    for keyword in keywords:
        keyword = keyword.strip()
        if keyword and keyword not in clean_keywords:
            clean_keywords.append(keyword)
    
    return clean_keywords

def truncate_text(text, max_length=100, suffix="..."):
    """Truncate text to specified length"""
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix
