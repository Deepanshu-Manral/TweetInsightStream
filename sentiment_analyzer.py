import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
import re
import string
import logging

class SentimentAnalyzer:
    def __init__(self):
        """Initialize the sentiment analyzer with VADER"""
        self._download_nltk_data()
        self.sia = SentimentIntensityAnalyzer()
        self.stemmer = PorterStemmer()
        
        try:
            self.stop_words = set(stopwords.words('english'))
        except:
            self.stop_words = set()
    
    def _download_nltk_data(self):
        """Download required NLTK data"""
        required_data = [
            'vader_lexicon',
            'punkt',
            'stopwords',
            'averaged_perceptron_tagger'
        ]
        
        for data in required_data:
            try:
                nltk.data.find(f'tokenizers/{data}')
            except LookupError:
                try:
                    nltk.download(data, quiet=True)
                except Exception as e:
                    logging.warning(f"Could not download {data}: {str(e)}")
    
    def clean_text(self, text):
        """Clean and preprocess tweet text"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove user mentions and hashtags (but keep the text)
        text = re.sub(r'@\w+|#\w+', '', text)
        
        # Remove extra whitespaces
        text = re.sub(r'\s+', ' ', text)
        
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Remove numbers
        text = re.sub(r'\d+', '', text)
        
        # Tokenize
        try:
            tokens = word_tokenize(text)
        except:
            tokens = text.split()
        
        # Remove stop words and stem
        cleaned_tokens = []
        for token in tokens:
            if token not in self.stop_words and len(token) > 2:
                try:
                    stemmed_token = self.stemmer.stem(token)
                    cleaned_tokens.append(stemmed_token)
                except:
                    cleaned_tokens.append(token)
        
        return ' '.join(cleaned_tokens)
    
    def analyze_sentiment(self, text):
        """Analyze sentiment using VADER"""
        if not text:
            return {
                'compound': 0.0,
                'pos': 0.0,
                'neu': 1.0,
                'neg': 0.0,
                'label': 'neutral'
            }
        
        try:
            # Get VADER scores
            scores = self.sia.polarity_scores(text)
            
            # Determine sentiment label based on compound score
            compound = scores['compound']
            if compound >= 0.05:
                label = 'positive'
            elif compound <= -0.05:
                label = 'negative'
            else:
                label = 'neutral'
            
            return {
                'compound': compound,
                'pos': scores['pos'],
                'neu': scores['neu'],
                'neg': scores['neg'],
                'label': label
            }
            
        except Exception as e:
            logging.error(f"Error analyzing sentiment: {str(e)}")
            return {
                'compound': 0.0,
                'pos': 0.0,
                'neu': 1.0,
                'neg': 0.0,
                'label': 'neutral'
            }
    
    def batch_analyze(self, texts):
        """Analyze sentiment for a batch of texts"""
        results = []
        for text in texts:
            result = self.analyze_sentiment(text)
            results.append(result)
        return results
    
    def get_sentiment_summary(self, texts):
        """Get summary statistics for a collection of texts"""
        if not texts:
            return {
                'total_count': 0,
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0,
                'average_compound': 0.0,
                'positive_percentage': 0.0,
                'negative_percentage': 0.0,
                'neutral_percentage': 0.0
            }
        
        results = self.batch_analyze(texts)
        
        positive_count = sum(1 for r in results if r['label'] == 'positive')
        negative_count = sum(1 for r in results if r['label'] == 'negative')
        neutral_count = sum(1 for r in results if r['label'] == 'neutral')
        total_count = len(results)
        
        average_compound = sum(r['compound'] for r in results) / total_count
        
        return {
            'total_count': total_count,
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'average_compound': average_compound,
            'positive_percentage': (positive_count / total_count) * 100,
            'negative_percentage': (negative_count / total_count) * 100,
            'neutral_percentage': (neutral_count / total_count) * 100
        }
