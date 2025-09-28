import pandas as pd
from datetime import datetime, timedelta
import numpy as np

class DataProcessor:
    def __init__(self):
        """Initialize the data processor"""
        pass
    
    def process_dataframe(self, df):
        """Process the tweets DataFrame for analysis"""
        if df.empty:
            return df
        
        # Ensure datetime column
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at'])
        
        # Extract sentiment components if they exist
        if 'sentiment_scores' in df.columns:
            # Handle new dual sentiment structure
            sentiment_df = pd.json_normalize(df['sentiment_scores'])
            df = pd.concat([df, sentiment_df], axis=1)
        
        # Extract VADER and TextBlob scores separately if available
        if 'vader_scores' in df.columns:
            vader_df = pd.json_normalize(df['vader_scores']).add_prefix('vader_')
            df = pd.concat([df, vader_df], axis=1)
            
        if 'textblob_scores' in df.columns:
            textblob_df = pd.json_normalize(df['textblob_scores']).add_prefix('textblob_')
            df = pd.concat([df, textblob_df], axis=1)
        
        # Add time-based features
        if 'created_at' in df.columns:
            df['hour'] = df['created_at'].dt.hour
            df['minute'] = df['created_at'].dt.minute
            df['time_bin'] = df['created_at'].dt.floor('5min')  # 5-minute bins
        
        # Sort by creation time
        if 'created_at' in df.columns:
            df = df.sort_values('created_at')
        
        return df
    
    def create_time_series(self, df, time_interval='5min'):
        """Create time series data for trending analysis"""
        if df.empty or 'created_at' not in df.columns:
            return pd.DataFrame()
        
        try:
            # Create time bins
            df_copy = df.copy()
            df_copy['time_bin'] = df_copy['created_at'].dt.floor(time_interval)
            
            # Group by time bins and calculate averages
            agg_dict = {}
            
            # Add VADER columns if available
            if 'vader_pos' in df_copy.columns:
                agg_dict.update({
                    'vader_pos': 'mean',
                    'vader_neg': 'mean', 
                    'vader_neu': 'mean',
                    'vader_compound': 'mean'
                })
            # Fallback to old structure
            elif 'pos' in df_copy.columns:
                agg_dict.update({
                    'pos': 'mean',
                    'neg': 'mean',
                    'neu': 'mean',
                    'compound': 'mean'
                })
            
            # Add TextBlob columns if available
            if 'textblob_polarity' in df_copy.columns:
                agg_dict.update({
                    'textblob_polarity': 'mean',
                    'textblob_subjectivity': 'mean'
                })
            
            if not agg_dict:
                return pd.DataFrame()
                
            time_series = df_copy.groupby('time_bin').agg(agg_dict).reset_index()
            
            # Rename columns for clarity
            rename_dict = {'time_bin': 'timestamp'}
            
            if 'vader_pos' in time_series.columns:
                rename_dict.update({
                    'vader_pos': 'positive_avg',
                    'vader_neg': 'negative_avg',
                    'vader_neu': 'neutral_avg',
                    'vader_compound': 'compound_avg'
                })
            elif 'pos' in time_series.columns:
                rename_dict.update({
                    'pos': 'positive_avg',
                    'neg': 'negative_avg',
                    'neu': 'neutral_avg',
                    'compound': 'compound_avg'
                })
            
            time_series = time_series.rename(columns=rename_dict)
            
            return time_series
            
        except Exception as e:
            return pd.DataFrame()
    
    def get_trending_topics(self, df, top_n=10):
        """Extract trending topics from tweets"""
        if df.empty or 'text' not in df.columns:
            return []
        
        import re
        from collections import Counter
        
        # Extract hashtags
        hashtags = []
        for text in df['text']:
            hashtags.extend(re.findall(r'#\w+', text.lower()))
        
        # Get most common hashtags
        hashtag_counts = Counter(hashtags)
        return hashtag_counts.most_common(top_n)
    
    def get_user_activity(self, df):
        """Analyze user activity patterns"""
        if df.empty or 'user' not in df.columns:
            return pd.DataFrame()
        
        try:
            user_stats = df.groupby('user').agg({
                'text': 'count',
                'compound': 'mean',
                'sentiment_label': lambda x: x.mode().iloc[0] if not x.empty else 'neutral'
            }).reset_index()
            
            user_stats = user_stats.rename(columns={
                'text': 'tweet_count',
                'compound': 'avg_sentiment',
                'sentiment_label': 'dominant_sentiment'
            })
            
            return user_stats.sort_values('tweet_count', ascending=False)
            
        except Exception as e:
            return pd.DataFrame()
    
    def calculate_sentiment_momentum(self, df, window_size=10):
        """Calculate sentiment momentum (rate of change)"""
        if df.empty or len(df) < window_size:
            return 0.0
        
        try:
            # Sort by time
            df_sorted = df.sort_values('created_at')
            
            # Calculate rolling average of compound scores
            df_sorted['rolling_sentiment'] = df_sorted['compound'].rolling(
                window=window_size, min_periods=1
            ).mean()
            
            # Calculate momentum (change over time)
            if len(df_sorted) >= 2:
                recent_avg = df_sorted['rolling_sentiment'].tail(window_size//2).mean()
                earlier_avg = df_sorted['rolling_sentiment'].head(window_size//2).mean()
                momentum = recent_avg - earlier_avg
                return momentum
            
            return 0.0
            
        except Exception as e:
            return 0.0
    
    def filter_by_engagement(self, df, min_likes=0, min_retweets=0):
        """Filter tweets by engagement metrics"""
        if df.empty:
            return df
        
        try:
            filtered_df = df[
                (df.get('like_count', 0) >= min_likes) & 
                (df.get('retweet_count', 0) >= min_retweets)
            ]
            return filtered_df
        except:
            return df
    
    def get_sentiment_distribution_by_hour(self, df):
        """Get sentiment distribution by hour of day"""
        if df.empty or 'hour' not in df.columns:
            return pd.DataFrame()
        
        try:
            hourly_sentiment = df.groupby(['hour', 'sentiment_label']).size().unstack(
                fill_value=0
            ).reset_index()
            
            return hourly_sentiment
            
        except Exception as e:
            return pd.DataFrame()
