"""
Utility functions for image validation, cost calculation, and error handling.
"""

import base64
from io import BytesIO
from PIL import Image
from typing import Dict, Tuple, Optional


# Pricing map for Claude API models (per million tokens)
PRICING = {
    "claude-3-5-haiku-20241022": {
        "input": 0.80 / 1_000_000,    # $0.80 per million input tokens
        "output": 4.00 / 1_000_000     # $4.00 per million output tokens
    },
    "claude-sonnet-4-20250514": {
        "input": 3.00 / 1_000_000,     # $3.00 per million input tokens
        "output": 15.00 / 1_000_000    # $15.00 per million output tokens
    }
}


def validate_image(base64_data: str, mime_type: str) -> Dict[str, any]:
    """
    Validate uploaded image data.

    This function performs comprehensive validation on uploaded images including:
    - MIME type checking
    - Base64 decoding verification
    - Image format validation using Pillow
    - File size limits (max 5MB)

    Args:
        base64_data (str): Base64 encoded image string (without data URL prefix)
        mime_type (str): MIME type of the image (e.g., 'image/jpeg', 'image/png')

    Returns:
        Dict containing:
            - valid (bool): Whether the image passed validation
            - error (str): Error message if validation failed, None otherwise
            - metadata (dict): Image metadata if validation passed, None otherwise

    Example:
        >>> result = validate_image(base64_string, "image/jpeg")
        >>> if result['valid']:
        >>>     print(result['metadata'])
    """
    # Define allowed MIME types
    allowed_types = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif']

    # Validate MIME type
    if mime_type not in allowed_types:
        return {
            "valid": False,
            "error": f"Invalid file type '{mime_type}'. Supported formats: JPEG, PNG, GIF",
            "metadata": None
        }

    try:
        # Decode base64 data
        image_bytes = base64.b64decode(base64_data)

        # Validate file size (5MB = 5,242,880 bytes)
        file_size = len(image_bytes)
        if file_size > 5242880:
            size_mb = file_size / (1024 * 1024)
            return {
                "valid": False,
                "error": f"File size ({size_mb:.2f} MB) exceeds 5MB limit",
                "metadata": None
            }

        # Validate image with Pillow
        image = Image.open(BytesIO(image_bytes))
        image.verify()  # Verify it's a valid image

        # Re-open to extract metadata (verify() closes the file)
        image = Image.open(BytesIO(image_bytes))

        # Extract metadata
        metadata = extract_image_metadata(image_bytes)

        return {
            "valid": True,
            "error": None,
            "metadata": metadata
        }

    except base64.binascii.Error:
        return {
            "valid": False,
            "error": "Invalid base64 encoding",
            "metadata": None
        }
    except Exception as e:
        return {
            "valid": False,
            "error": f"Image validation failed: {str(e)}",
            "metadata": None
        }


def calculate_cost(usage: Dict[str, int], model: str) -> Dict[str, any]:
    """
    Calculate API cost based on token usage.

    This is a CRITICAL function for displaying API costs to users.
    It calculates the total cost using the formula:
    total_cost = (input_tokens × input_rate) + (output_tokens × output_rate)

    Args:
        usage (dict): Dictionary containing 'input_tokens' and 'output_tokens'
        model (str): Model name (e.g., 'claude-3-5-haiku-20241022')

    Returns:
        Dict containing:
            - input_tokens (int): Number of input tokens used
            - output_tokens (int): Number of output tokens used
            - total_cost (float): Total cost in dollars
            - formatted_cost (str): Formatted cost string (e.g., "$0.0027")
            - model_used (str): Model name used for calculation

    Example:
        >>> usage = {"input_tokens": 1250, "output_tokens": 425}
        >>> cost_data = calculate_cost(usage, "claude-3-5-haiku-20241022")
        >>> print(cost_data['formatted_cost'])  # "$0.0027"

    Raises:
        ValueError: If model is not found in pricing map
    """
    if model not in PRICING:
        raise ValueError(f"Unknown model: {model}. Available models: {list(PRICING.keys())}")

    pricing = PRICING[model]

    # Extract token counts
    input_tokens = usage.get('input_tokens', 0)
    output_tokens = usage.get('output_tokens', 0)

    # Calculate costs
    input_cost = input_tokens * pricing['input']
    output_cost = output_tokens * pricing['output']
    total_cost = input_cost + output_cost

    # Format cost as currency string
    formatted_cost = f"${total_cost:.4f}"

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_cost": round(total_cost, 6),  # Round to 6 decimal places for precision
        "formatted_cost": formatted_cost,
        "model_used": model
    }


def extract_image_metadata(image_bytes: bytes) -> Dict[str, str]:
    """
    Extract metadata from image bytes using Pillow.

    Args:
        image_bytes (bytes): Raw image bytes

    Returns:
        Dict containing:
            - format (str): Image format (e.g., 'JPEG', 'PNG')
            - dimensions (str): Image dimensions as 'WIDTHxHEIGHT'
            - size (str): File size in human-readable format
            - mode (str): Image mode (e.g., 'RGB', 'RGBA')

    Example:
        >>> metadata = extract_image_metadata(image_bytes)
        >>> print(metadata)  # {'format': 'JPEG', 'dimensions': '1920x1080', ...}
    """
    try:
        image = Image.open(BytesIO(image_bytes))

        # Get image format
        img_format = image.format if image.format else 'Unknown'

        # Get dimensions
        width, height = image.size
        dimensions = f"{width}x{height}"

        # Get file size in human-readable format
        size_bytes = len(image_bytes)
        size = format_file_size(size_bytes)

        # Get image mode (RGB, RGBA, etc.)
        mode = image.mode

        return {
            "format": img_format,
            "dimensions": dimensions,
            "size": size,
            "mode": mode
        }

    except Exception as e:
        return {
            "format": "Unknown",
            "dimensions": "Unknown",
            "size": format_file_size(len(image_bytes)),
            "mode": "Unknown"
        }


def format_file_size(size_bytes: int) -> str:
    """
    Convert bytes to human-readable file size.

    Args:
        size_bytes (int): File size in bytes

    Returns:
        str: Formatted file size (e.g., '1.2 MB', '350 KB')

    Example:
        >>> format_file_size(1234567)
        '1.18 MB'
    """
    if size_bytes == 0:
        return '0 Bytes'

    sizes = ['Bytes', 'KB', 'MB', 'GB']
    k = 1024
    i = 0

    while size_bytes >= k and i < len(sizes) - 1:
        size_bytes /= k
        i += 1

    return f"{size_bytes:.2f} {sizes[i]}"


def format_error_response(error_message: str, error_code: str = "GENERAL_ERROR") -> Dict[str, any]:
    """
    Standardize error responses for consistent API error handling.

    Args:
        error_message (str): Human-readable error message
        error_code (str): Error code for programmatic handling (default: 'GENERAL_ERROR')

    Returns:
        Dict containing:
            - success (bool): Always False for error responses
            - error (str): Error message
            - error_code (str): Error code

    Example:
        >>> error = format_error_response("File too large", "FILE_TOO_LARGE")
        >>> print(error)  # {'success': False, 'error': 'File too large', ...}
    """
    return {
        "success": False,
        "error": error_message,
        "error_code": error_code
    }
