"""
Flask application for image classification API.

This module provides a RESTful API for image classification using Claude's vision API.
It handles image upload, validation, classification, and cost calculation.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
from dotenv import load_dotenv

# Add backend directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from image_classifier import ImageClassifier
from utils import (
    validate_image,
    calculate_cost,
    format_error_response
)

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for frontend communication
CORS(app)

# Configuration from environment variables
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 5242880))  # 5MB default
ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,gif').split(','))

# Initialize classifier (singleton instance)
classifier = ImageClassifier()


@app.route('/api/classify', methods=['POST'])
def classify_image():
    """
    Main endpoint for image classification.

    This endpoint accepts a base64-encoded image with its MIME type,
    validates it, classifies it using Claude's vision API, and returns
    detailed classification results along with API cost information.

    Expected JSON payload:
        {
            "image": "base64_encoded_string",
            "mime_type": "image/jpeg"
        }

    Returns:
        JSON response with classification results and cost:
        {
            "success": true,
            "classification": {
                "primary_object": "Golden Retriever Dog",
                "details": "Young golden retriever...",
                "scene_context": "Outdoor setting...",
                "confidence": "High",
                "object_count": 1,
                "attributes": ["furry", "golden coat", ...],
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

    Error responses (400, 413, 500):
        {
            "success": false,
            "error": "Error message",
            "error_code": "ERROR_CODE"
        }

    Status Codes:
        200: Success - Image classified successfully
        400: Bad Request - Invalid input or validation failure
        413: Payload Too Large - File exceeds 5MB limit
        500: Internal Server Error - API or processing error
    """
    try:
        # Parse request data
        data = request.get_json()

        # Validate request has required fields
        if not data or 'image' not in data or 'mime_type' not in data:
            app.logger.warning("Request missing required fields")
            return jsonify(format_error_response(
                "Missing required fields: 'image' and 'mime_type'",
                "MISSING_FIELDS"
            )), 400

        base64_data = data['image']
        mime_type = data['mime_type']

        app.logger.info(f"Received classification request for {mime_type}")

        # Validate image
        validation = validate_image(base64_data, mime_type)
        if not validation['valid']:
            app.logger.warning(f"Image validation failed: {validation['error']}")
            return jsonify(format_error_response(
                validation['error'],
                "VALIDATION_ERROR"
            )), 400

        # Extract metadata from validation
        metadata = validation['metadata']
        app.logger.info(f"Image validated: {metadata['format']}, {metadata['dimensions']}, {metadata['size']}")

        # Classify image using Claude
        app.logger.info("Sending image to Claude API for classification...")
        classification, usage = classifier.classify_image(base64_data, mime_type)
        app.logger.info(f"Classification successful. Tokens: {usage['input_tokens']} in, {usage['output_tokens']} out")

        # Calculate cost
        cost_data = calculate_cost(usage, classifier.model)
        app.logger.info(f"Classification cost: {cost_data['formatted_cost']}")

        # Build successful response
        response = {
            "success": True,
            "classification": classification,
            "metadata": metadata,
            "cost": cost_data
        }

        return jsonify(response), 200

    except Exception as e:
        # Log the full error for debugging
        app.logger.error(f"Classification error: {str(e)}", exc_info=True)

        # Return user-friendly error message
        return jsonify(format_error_response(
            f"Internal server error: {str(e)}",
            "INTERNAL_ERROR"
        )), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint to verify API is running.

    This endpoint can be used to check if the API server is up and running.
    Useful for monitoring and deployment health checks.

    Returns:
        JSON response with service status:
        {
            "status": "healthy",
            "service": "Image Classifier API",
            "version": "1.0.0"
        }

    Status Code:
        200: Service is healthy and running
    """
    return jsonify({
        "status": "healthy",
        "service": "Image Classifier API",
        "version": "1.0.0"
    }), 200


@app.errorhandler(413)
def request_entity_too_large(error):
    """
    Handle file size too large errors (> 5MB).

    This error handler is triggered when a request exceeds the
    MAX_CONTENT_LENGTH configuration.

    Args:
        error: Flask error object

    Returns:
        JSON error response with 413 status code
    """
    app.logger.warning("Request entity too large (> 5MB)")
    return jsonify(format_error_response(
        "File size exceeds 5MB limit",
        "FILE_TOO_LARGE"
    )), 413


@app.errorhandler(500)
def internal_server_error(error):
    """
    Handle internal server errors.

    Catches unhandled exceptions and returns a generic error message
    without exposing internal details.

    Args:
        error: Flask error object

    Returns:
        JSON error response with 500 status code
    """
    app.logger.error(f"Internal server error: {str(error)}")
    return jsonify(format_error_response(
        "Internal server error occurred",
        "INTERNAL_ERROR"
    )), 500


@app.errorhandler(404)
def not_found(error):
    """
    Handle 404 Not Found errors.

    Returns a friendly error message for invalid endpoints.

    Args:
        error: Flask error object

    Returns:
        JSON error response with 404 status code
    """
    return jsonify(format_error_response(
        "Endpoint not found. Available endpoints: POST /api/classify, GET /api/health",
        "NOT_FOUND"
    )), 404


if __name__ == '__main__':
    """
    Main entry point for running the Flask application.

    Configuration:
        - Host: 0.0.0.0 (accessible from all network interfaces)
        - Port: 5000 (default, can be changed via PORT env var)
        - Debug: Controlled by FLASK_DEBUG env var

    Usage:
        python backend/app.py

    The server will start at http://localhost:5000
    """
    port = int(os.getenv('PORT', 5000))
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    app.logger.info(f"Starting Image Classifier API on port {port}")
    app.logger.info(f"Debug mode: {debug_mode}")

    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug_mode
    )
