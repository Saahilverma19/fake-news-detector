# Fake News Detector

A rule-based multimedia fake news detection system built with Python and Flask. This system analyzes news articles by evaluating them against a set of predefined rules to determine credibility.

## Features

- **Text Analysis**: Analyzes spelling errors, citations, emotional language, sensational words, and headline-body overlap
- **Image Analysis**: Uses OCR to extract text from images and checks for suspicious image properties
- **Rule-Based Detection**: 10 predefined rules stored in JSON format
- **Web Interface**: Simple Flask-based web application with form and results pages
- **Credibility Scoring**: Generates a score from 0-100 with classification labels

## Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Tesseract OCR (for image analysis):**
   - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki) and install
   - **macOS**: `brew install tesseract`
   - **Linux**: `sudo apt-get install tesseract-ocr`

   Note: The system will work without Tesseract, but image analysis features will be limited.

3. **Download NLTK data** (if not automatically downloaded):
   ```python
   import nltk
   nltk.download('punkt')
   nltk.download('stopwords')
   ```

## Usage

1. **Start the Flask application:**
   ```bash
   python app.py
   ```

2. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

3. **Fill out the form:**
   - **Article Text** (required): Paste the full text of the news article
   - **Headline** (optional): Enter the article headline
   - **Source Domain** (optional): Website domain where article was published
   - **Author** (optional): Name of the article author
   - **Publication Date** (optional): Date when article was published
   - **Claimed Event Date** (optional): Date of the event described in the article
   - **Image** (optional): Upload an image associated with the article

4. **Click "Analyze Article"** to see the results

## Rules

The system uses 10 rules stored in `rules.json`:

1. **Unverified source domain** (-15 points)
2. **High spelling error rate** (-10 points)
3. **Lack of citations** (-8 points)
4. **High emotional language frequency** (-12 points)
5. **High sensational word frequency** (-10 points)
6. **Low headline-body overlap** (-8 points)
7. **Image text mismatch** (-10 points)
8. **Missing author** (-5 points)
9. **Suspicious image properties** (-7 points)
10. **Publication date far from event date** (-12 points)

## Scoring System

- **Starting Score**: 50 points
- **Score Range**: 0-100 (clamped)
- **Classification**:
  - 0-40: Potentially Fake
  - 40-60: Uncertain
  - 60-100: Likely Legitimate

## Project Structure

```
.
├── app.py                 # Flask application
├── text_analyzer.py       # Text analysis module
├── image_analyzer.py      # Image analysis module
├── rule_engine.py         # Rule evaluation engine
├── rules.json             # Rule definitions
├── requirements.txt       # Python dependencies
├── templates/
│   ├── form.html         # Form page
│   └── results.html      # Results page
└── uploads/              # Temporary image storage (auto-created)
```

## Notes

- The system is rule-based and does not use machine learning
- All analysis is performed using simple Python string operations, regex, and basic libraries
- Image OCR may fail on some images; the system handles this gracefully
- The suspicious domains list can be expanded in `text_analyzer.py`
- Rules and weights can be modified in `rules.json`

## License

This project is for educational purposes as part of a multimedia class assignment.

