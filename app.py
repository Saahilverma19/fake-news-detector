"""
Flask web application for fake news detection.
Provides a form interface and results page.
"""

from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from text_analyzer import TextAnalyzer
from image_analyzer import ImageAnalyzer
from rule_engine import RuleEngine

app = Flask(__name__)
app.secret_key = 'fake-news-detector-secret-key'  # Change in production

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize analyzers
text_analyzer = TextAnalyzer()
image_analyzer = ImageAnalyzer()
rule_engine = RuleEngine()


def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Display the form page."""
    return render_template('form.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """Process the form submission and analyze the article."""
    try:
        # Get form data
        article_text = request.form.get('article_text', '').strip()
        headline = request.form.get('headline', '').strip()
        source_domain = request.form.get('source_domain', '').strip()
        author = request.form.get('author', '').strip()
        publication_date = request.form.get('publication_date', '').strip()
        claimed_event_date = request.form.get('claimed_event_date', '').strip()
        
        # Validate required field
        if not article_text:
            flash('Article text is required.', 'error')
            return redirect(url_for('index'))
        
        # Handle image upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                image_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(image_path)
        
        # Run text analysis
        text_features = text_analyzer.analyze(
            article_text=article_text,
            headline=headline,
            source_domain=source_domain,
            author=author
        )
        
        # Add source domain to features for rule evaluation
        text_features['source_domain'] = source_domain
        
        # Run image analysis if image was uploaded
        image_features = {}
        if image_path:
            image_features = image_analyzer.analyze(image_path, article_text)
        
        # Combine all features
        all_features = {**text_features, **image_features}
        
        # Apply rules and get results
        score, label, triggered_rules = rule_engine.evaluate(
            all_features,
            publication_date=publication_date if publication_date else None,
            claimed_event_date=claimed_event_date if claimed_event_date else None
        )
        
        # Clean up uploaded image
        if image_path and os.path.exists(image_path):
            try:
                os.remove(image_path)
            except:
                pass
        
        # Prepare results
        results = {
            'score': round(score, 2),
            'label': label,
            'triggered_rules': triggered_rules,
            'article_text': article_text[:500] + '...' if len(article_text) > 500 else article_text,
            'headline': headline,
            'source_domain': source_domain,
            'author': author
        }
        
        return render_template('results.html', results=results)
    
    except Exception as e:
        flash(f'An error occurred during analysis: {str(e)}', 'error')
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

