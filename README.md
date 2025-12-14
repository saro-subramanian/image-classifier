# Image Classifier Web Application

A powerful web-based image classifier powered by Claude AI's advanced vision capabilities. Upload images and receive detailed AI-powered classifications with transparent cost tracking.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)

---

## Features

- **Drag-and-Drop Interface**: Intuitive image upload with drag-and-drop support
- **Real-Time Preview**: Instant image preview with metadata display (filename, size, dimensions)
- **AI-Powered Classification**: Detailed image classification using Claude 3.5 Haiku vision API
- **Comprehensive Results**: Get primary object identification, specific details, scene context, confidence levels, and attributes
- **Transparent Cost Tracking**: Real-time API cost display after each classification
- **Responsive Design**: Beautiful, modern UI that works on desktop, tablet, and mobile devices
- **Error Handling**: Comprehensive client and server-side validation with user-friendly error messages
- **Supported Formats**: JPEG, PNG, and GIF images (up to 5MB)

---

## Tech Stack

### Backend
- **Flask** 3.0.0 - Python web framework
- **Claude API** (Anthropic) - AI vision capabilities
- **Pillow** 10.1.0 - Image processing
- **python-dotenv** 1.0.0 - Environment variable management
- **Flask-CORS** 4.0.0 - Cross-origin resource sharing

### Frontend
- **Vanilla HTML5** - Semantic markup
- **CSS3** - Modern styling with gradients and animations
- **JavaScript (ES6+)** - Client-side logic with async/await

---

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8 or higher**
- **pip** package manager
- **Anthropic API key** ([Get one here](https://console.anthropic.com/))

---

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd image-classifier
```

### 2. Create and Activate Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
ANTHROPIC_API_KEY=your_api_key_here
FLASK_ENV=development
FLASK_DEBUG=True
MAX_CONTENT_LENGTH=5242880
ALLOWED_EXTENSIONS=jpg,jpeg,png,gif
PORT=5001
```

**Important**: Replace `your_api_key_here` with your actual Anthropic API key.

---

## Usage

### 1. Start the Backend Server

```bash
python backend/app.py
```

The server will start at **http://localhost:5001**

You should see:
```
[INFO] Starting Image Classifier API on port 5001
[INFO] Debug mode: True
 * Serving Flask app 'app'
 * Debug mode: on
```

### 2. Serve the Frontend

Open a new terminal window and navigate to the frontend directory:

**Option 1: Python HTTP Server**
```bash
cd frontend
python3 -m http.server 8000
```

Access the application at **http://localhost:8000**

**Option 2: Open Directly**
```bash
open frontend/index.html
```
(May have CORS issues with some browsers)

### 3. Use the Application

1. **Upload an Image**:
   - Drag and drop an image onto the upload zone, OR
   - Click "Browse Files" to select an image
   - Supported formats: JPEG, PNG, GIF (max 5MB)

2. **Preview**:
   - View your image with metadata
   - Click "Classify Image" to process

3. **View Results**:
   - See detailed classification results
   - **API cost is displayed prominently** in a gold banner
   - View primary object, details, scene context, confidence level, and attributes

4. **Classify Another**:
   - Click "Classify Another Image" to start over

---

## Project Structure

```
image-classifier/
├── venv/                      # Virtual environment (gitignored)
├── backend/
│   ├── app.py                # Flask application & API endpoints
│   ├── image_classifier.py   # Claude API integration
│   ├── utils.py              # Helper functions (validation, cost calculation)
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── index.html            # Main HTML structure
│   ├── styles.css            # CSS styling (responsive design)
│   ├── app.js                # JavaScript logic
│   └── assets/               # Static assets (if any)
├── .env                      # Environment variables (gitignored)
├── .gitignore                # Git ignore file
├── README.md                 # This file
└── CLAUDE.md                 # Architecture documentation
```

---

## API Endpoints

### `POST /api/classify`

Classify an uploaded image.

**Request:**
```json
{
  "image": "base64_encoded_image_string",
  "mime_type": "image/jpeg"
}
```

**Response (Success - 200):**
```json
{
  "success": true,
  "classification": {
    "primary_object": "Golden Retriever Dog",
    "details": "Young golden retriever, approximately 2-3 years old...",
    "scene_context": "Outdoor setting, grassy field, bright daylight",
    "confidence": "High",
    "object_count": 1,
    "attributes": ["furry", "golden coat", "friendly expression"],
    "raw_response": "Full Claude response..."
  },
  "metadata": {
    "format": "JPEG",
    "dimensions": "1920x1080",
    "size": "1.2 MB",
    "mode": "RGB"
  },
  "cost": {
    "input_tokens": 1250,
    "output_tokens": 425,
    "total_cost": 0.0027,
    "formatted_cost": "$0.0027",
    "model_used": "claude-3-5-haiku-20241022"
  }
}
```

**Error Response (400/500):**
```json
{
  "success": false,
  "error": "Error message",
  "error_code": "ERROR_CODE"
}
```

### `GET /api/health`

Health check endpoint.

**Response (200):**
```json
{
  "status": "healthy",
  "service": "Image Classifier API",
  "version": "1.0.0"
}
```

---

## API Cost Information

This application uses **Claude 3.5 Haiku** for cost-effective image classification.

### Pricing

| Token Type | Cost per Million Tokens |
|------------|------------------------|
| Input      | $0.80                  |
| Output     | $4.00                  |

### Average Cost Per Classification

| Image Complexity | Est. Tokens (In/Out) | Est. Cost |
|------------------|----------------------|-----------|
| Simple Object    | 800 / 300            | $0.0018   |
| Complex Scene    | 1,500 / 500          | $0.0032   |
| Multiple Objects | 1,800 / 600          | $0.0038   |

**Typical Range**: $0.0020 - $0.0035 per classification

The actual cost for each classification is displayed prominently after processing.

---

## Supported Image Formats

- **JPEG** (.jpg, .jpeg)
- **PNG** (.png)
- **GIF** (.gif)

**Maximum File Size**: 5MB

---

## Error Handling

The application handles various error scenarios:

| Error Type | Status Code | Description |
|------------|-------------|-------------|
| Invalid File Type | 400 | File format not supported |
| File Too Large | 413 | File exceeds 5MB limit |
| Validation Error | 400 | Image validation failed |
| API Error | 500 | Claude API request failed |
| Network Error | 500 | Backend server unavailable |

All errors are displayed to users with clear, actionable messages.

---

## Development

### Running in Development Mode

The application is configured for development by default (`FLASK_DEBUG=True` in `.env`).

**Benefits**:
- Auto-reload on code changes
- Detailed error messages
- Debug console access

### Code Quality

The codebase follows these best practices:
- **PEP 8** style guide for Python
- **ES6+** JavaScript standards
- Comprehensive docstrings and comments
- Type hints for Python functions
- Separation of concerns (MVC pattern)

### Logging

Backend logs are written to console and include:
- Request processing
- API calls to Claude
- Token usage and costs
- Error traces

---

## Troubleshooting

### Issue: Backend won't start - "Port already in use"

**Solution**: Change the port in `.env`:
```
PORT=8080
```

Also update `frontend/app.js`:
```javascript
const API_BASE_URL = 'http://localhost:8080';
```

On macOS, port 5000 is often used by AirPlay Receiver.

### Issue: "CORS error" in browser console

**Solution**:
1. Ensure Flask-CORS is installed: `pip install flask-cors`
2. Make sure backend is running before loading frontend
3. Use the Python HTTP server method to serve frontend

### Issue: "API key not found" or authentication errors

**Solution**:
1. Check `.env` file exists in project root
2. Verify `ANTHROPIC_API_KEY` is set correctly
3. Ensure no extra spaces or quotes around the API key
4. Restart the backend server after changing `.env`

### Issue: Classification fails with "Internal server error"

**Solution**:
1. Check backend console/logs for detailed error
2. Verify internet connection (API calls require network)
3. Confirm API key is valid and has credits
4. Check image is under 5MB and in supported format

### Issue: Frontend can't connect to backend

**Solution**:
1. Verify backend is running: `curl http://localhost:5001/api/health`
2. Check firewall settings
3. Ensure correct port in `frontend/app.js`
4. Try accessing backend URL directly in browser

---

## Future Enhancements

Potential features for future versions:

- **Classification History**: Local storage of recent classifications
- **Export Results**: Download as JSON/PDF
- **Batch Processing**: Upload and classify multiple images at once
- **User Accounts**: Save classification history to cloud
- **Advanced Filtering**: Filter by confidence, object type
- **Mobile App**: Native iOS/Android applications
- **Comparison Mode**: Compare classifications side-by-side
- **Custom Models**: Fine-tune Claude for specific use cases

---

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## Acknowledgments

- **Anthropic** for the Claude AI vision API
- **Flask** for the excellent Python web framework
- Inspired by the need for transparent, cost-effective AI-powered image classification

---

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the [CLAUDE.md](CLAUDE.md) file for architecture details

---

## Quick Start Summary

```bash
# 1. Setup
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r backend/requirements.txt

# 2. Configure
# Create .env file with your ANTHROPIC_API_KEY

# 3. Run backend
python backend/app.py

# 4. Run frontend (in new terminal)
cd frontend && python3 -m http.server 8000

# 5. Open browser
# Navigate to http://localhost:8000
```

---

**Built with ❤️ using Claude Code** | [Report Bug](https://github.com/your-repo/issues) | [Request Feature](https://github.com/your-repo/issues)
