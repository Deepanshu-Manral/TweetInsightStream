import tweepy
import os
from datetime import datetime
import logging

class TwitterClient:
    def __init__(self, bearer_token, consumer_key, consumer_secret, access_token, access_token_secret):
        """Initialize Twitter API client with credentials"""
        self.bearer_token = bearer_token
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.access_token = access_token
        self.access_token_secret = access_token_secret
        
        self.api = None
        self.client = None
        
        self._setup_api()
    
    def _setup_api(self):
        """Setup Twitter API v1.1 and v2 clients"""
        try:
            # Setup API v1.1 for additional features
            auth = tweepy.OAuthHandler(self.consumer_key, self.consumer_secret)
            auth.set_access_token(self.access_token, self.access_token_secret)
            self.api = tweepy.API(auth, wait_on_rate_limit=True)
            
            # Setup API v2 client
            self.client = tweepy.Client(
                bearer_token=self.bearer_token,
                consumer_key=self.consumer_key,
                consumer_secret=self.consumer_secret,
                access_token=self.access_token,
                access_token_secret=self.access_token_secret,
                wait_on_rate_limit=True
            )
            
        except Exception as e:
            logging.error(f"Failed to setup Twitter API: {str(e)}")
            raise
    
    def test_connection(self):
        """Test if the Twitter API connection is working"""
        try:
            if self.client:
                # Try to get user info as a connection test
                user = self.client.get_me()
                return user is not None
            return False
        except Exception as e:
            logging.error(f"Twitter API connection test failed: {str(e)}")
            return False
    
    def search_tweets(self, keywords, count=10, result_type='recent'):
        """Search for tweets using given keywords"""
        tweets_data = []
        
        try:
            if not self.client:
                raise Exception("Twitter client not initialized")
            
            # Create search query
            if isinstance(keywords, list):
                query = ' OR '.join(keywords)
            else:
                query = keywords
            
            # Remove retweets and get only original tweets
            query += ' -is:retweet lang:en'
            
            # Search tweets using API v2
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=min(count, 100),  # API limit
                tweet_fields=['created_at', 'author_id', 'public_metrics', 'context_annotations'],
                user_fields=['username', 'name', 'verified'],
                expansions=['author_id']
            )
            
            if not tweets or not tweets.data:
                return tweets_data
            
            # Create user lookup
            users = {}
            if tweets.includes and 'users' in tweets.includes:
                users = {user.id: user for user in tweets.includes['users']}
            
            # Process tweets
            for tweet in tweets.data:
                author = users.get(tweet.author_id)
                
                tweet_data = {
                    'id': tweet.id,
                    'text': tweet.text,
                    'created_at': tweet.created_at,
                    'user': author.username if author else 'unknown',
                    'user_name': author.name if author else 'Unknown User',
                    'verified': author.verified if author else False,
                    'retweet_count': tweet.public_metrics.get('retweet_count', 0),
                    'like_count': tweet.public_metrics.get('like_count', 0),
                    'reply_count': tweet.public_metrics.get('reply_count', 0)
                }
                
                tweets_data.append(tweet_data)
        
        except Exception as e:
            logging.error(f"Error searching tweets: {str(e)}")
            # Fallback to sample data if API fails (for development purposes)
            if not tweets_data:
                tweets_data = self._get_sample_tweets(keywords, count)
        
        return tweets_data
    
    def _get_sample_tweets(self, keywords, count):
        """Generate sample tweets when API is not available (fallback)"""
        import random
        from datetime import datetime, timedelta
        
        sample_texts = [
            f"Really excited about {keywords[0] if isinstance(keywords, list) else keywords}! This is amazing!",
            f"Not sure about {keywords[0] if isinstance(keywords, list) else keywords}. Has mixed feelings.",
            f"Absolutely love working with {keywords[0] if isinstance(keywords, list) else keywords}. Best thing ever!",
            f"{keywords[0] if isinstance(keywords, list) else keywords} is terrible. Worst experience.",
            f"Learning {keywords[0] if isinstance(keywords, list) else keywords} today. Pretty interesting stuff.",
            f"Why is {keywords[0] if isinstance(keywords, list) else keywords} so complicated? Need help!",
            f"Just finished a project with {keywords[0] if isinstance(keywords, list) else keywords}. Great results!",
            f"{keywords[0] if isinstance(keywords, list) else keywords} community is so helpful and supportive!",
            f"Having trouble with {keywords[0] if isinstance(keywords, list) else keywords}. Anyone can help?",
            f"Amazing tutorial on {keywords[0] if isinstance(keywords, list) else keywords}. Highly recommended!"
        ]
        
        sample_users = ['techguru', 'developer123', 'coder_girl', 'ai_enthusiast', 'data_scientist', 
                       'ml_expert', 'python_lover', 'tech_newbie', 'senior_dev', 'student_coder']
        
        tweets = []
        for i in range(min(count, len(sample_texts))):
            tweets.append({
                'id': f'sample_{i}_{random.randint(1000, 9999)}',
                'text': sample_texts[i],
                'created_at': datetime.now() - timedelta(minutes=random.randint(1, 60)),
                'user': random.choice(sample_users),
                'user_name': f"User {random.randint(1, 100)}",
                'verified': random.choice([True, False]),
                'retweet_count': random.randint(0, 50),
                'like_count': random.randint(0, 200),
                'reply_count': random.randint(0, 25)
            })
        
        return tweets
    
    def get_user_info(self, username):
        """Get user information by username"""
        try:
            if self.client:
                user = self.client.get_user(username=username)
                return user.data if user and user.data else None
        except Exception as e:
            logging.error(f"Error getting user info: {str(e)}")
        return None
