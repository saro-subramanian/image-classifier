"""
Image classification using Claude's vision API.

This module handles all interactions with the Anthropic Claude API for image classification.
It uses Claude 3.5 Haiku for cost-effective image analysis.
"""

import anthropic
import os
import re
from typing import Dict, Tuple, List
from dotenv import load_dotenv


class ImageClassifier:
    """
    Handles image classification using Claude's vision capabilities.

    This class provides a simple interface to Claude's vision API, sending images
    encoded in base64 format and receiving detailed classification results.

    Attributes:
        client (anthropic.Anthropic): Anthropic API client
        model (str): Claude model to use for classification
        max_tokens (int): Maximum tokens for API responses
    """

    def __init__(self):
        """
        Initialize the Anthropic client with API key from environment.

        Loads the ANTHROPIC_API_KEY from environment variables and initializes
        the client. Uses Claude 3.5 Haiku for cost-effective classification.
        """
        load_dotenv()
        self.client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
        # Use Haiku for cost-effective classification ($0.80/$4 per million tokens)
        self.model = "claude-3-5-haiku-20241022"
        self.max_tokens = 1024

    def classify_image(self, base64_data: str, mime_type: str) -> Tuple[Dict, Dict]:
        """
        Classify image using Claude's vision capabilities.

        This method sends the image to Claude's API with a detailed prompt requesting
        comprehensive classification information including object identification,
        specific details, scene context, and confidence levels.

        Args:
            base64_data (str): Base64 encoded image (without data URL prefix)
            mime_type (str): Image MIME type (image/jpeg, image/png, image/gif)

        Returns:
            Tuple containing:
                - classification_result (dict): Structured classification data with keys:
                    - primary_object: Main subject/object identified
                    - details: Specific details about the object
                    - scene_context: Setting and environment description
                    - confidence: Confidence level (High/Medium/Low)
                    - object_count: Number of objects if multiple present
                    - attributes: List of notable attributes
                    - raw_response: Full text response from Claude
                - usage_data (dict): Token usage data with keys:
                    - input_tokens: Number of input tokens used
                    - output_tokens: Number of output tokens generated

        Raises:
            anthropic.APIError: If API request fails
            Exception: For other unexpected errors

        Example:
            >>> classifier = ImageClassifier()
            >>> classification, usage = classifier.classify_image(base64_img, "image/jpeg")
            >>> print(classification['primary_object'])
        """
        # Construct detailed prompt for comprehensive classification
        prompt = self._build_classification_prompt()

        try:
            # Make API request with vision capabilities
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": mime_type,
                                    "data": base64_data
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            )

            # Extract classification text from response
            classification_text = response.content[0].text

            # Extract usage data for cost calculation
            usage_data = {
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens
            }

            # Parse classification response into structured format
            classification_result = self._parse_classification(classification_text)

            return classification_result, usage_data

        except anthropic.APIError as e:
            raise Exception(f"Claude API Error: {str(e)}")
        except Exception as e:
            raise Exception(f"Classification error: {str(e)}")

    def _build_classification_prompt(self) -> str:
        """
        Build comprehensive prompt for image classification.

        This prompt is engineered to request specific, structured information
        from Claude to ensure consistent and comprehensive classification results.

        Returns:
            str: Formatted prompt string requesting detailed classification

        Note:
            The prompt explicitly requests specific categories to ensure
            consistent response structure that can be parsed reliably.
        """
        return """Please analyze this image and provide a detailed classification with the following information:

1. PRIMARY OBJECT/SUBJECT: Identify the main subject or object in the image. Be specific (e.g., "Golden Retriever Dog" not just "Dog").

2. SPECIFIC DETAILS: Provide specific details such as:
   - For animals: breed, age estimate, distinctive features
   - For vehicles: make, model, year estimate, type
   - For food: dish name, cuisine type, main ingredients
   - For objects: specific type, style, condition, purpose

3. SCENE CONTEXT: Describe the setting and environment:
   - Indoor or outdoor
   - Background elements
   - Lighting conditions
   - Overall atmosphere

4. COLORS AND FEATURES: Notable colors, textures, patterns, and visual characteristics

5. OBJECT COUNT: If multiple main objects are present, provide a count. If just one main subject, state "1"

6. CONFIDENCE LEVEL: Your confidence in this classification - state "High", "Medium", or "Low"

7. ADDITIONAL ATTRIBUTES: List 3-5 key attributes or characteristics as comma-separated values

Please structure your response with clear labels for each section."""

    def _parse_classification(self, text: str) -> Dict:
        """
        Parse Claude's text response into structured JSON format.

        This method extracts specific information from Claude's natural language
        response and structures it into a consistent JSON format for the API response.

        Args:
            text (str): Raw classification text from Claude

        Returns:
            Dict with structured classification data containing:
                - primary_object: Main object identified
                - details: Specific details about the object
                - scene_context: Environmental context
                - confidence: Confidence level (High/Medium/Low)
                - object_count: Number of objects (integer or "Unknown")
                - attributes: List of key attributes
                - raw_response: Complete original response

        Note:
            Uses regex patterns to extract information from labeled sections.
            Falls back to extracting first sentences if structured parsing fails.
        """
        # Initialize result dictionary
        result = {
            "primary_object": "Unknown",
            "details": "",
            "scene_context": "",
            "confidence": "Medium",
            "object_count": 1,
            "attributes": [],
            "raw_response": text
        }

        # Try to extract PRIMARY OBJECT
        primary_match = re.search(
            r'(?:PRIMARY OBJECT(?:/SUBJECT)?|1\.)\s*:?\s*([^\n]+)',
            text,
            re.IGNORECASE
        )
        if primary_match:
            result["primary_object"] = primary_match.group(1).strip()

        # Try to extract SPECIFIC DETAILS (section 2)
        details_match = re.search(
            r'(?:SPECIFIC DETAILS|2\.)\s*:?([^3]*?)(?=\n*(?:SCENE CONTEXT|3\.|$))',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if details_match:
            details_text = details_match.group(1).strip()
            # Clean up the details text
            details_text = re.sub(r'^\s*:?\s*', '', details_text)
            details_text = re.sub(r'\n+', ' ', details_text)
            result["details"] = details_text.strip()

        # Try to extract SCENE CONTEXT (section 3)
        context_match = re.search(
            r'(?:SCENE CONTEXT|3\.)\s*:?([^4]*?)(?=\n*(?:COLORS AND FEATURES|4\.|$))',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if context_match:
            context_text = context_match.group(1).strip()
            context_text = re.sub(r'^\s*:?\s*', '', context_text)
            context_text = re.sub(r'\n+', ' ', context_text)
            result["scene_context"] = context_text.strip()

        # Try to extract CONFIDENCE LEVEL (section 6)
        confidence_match = re.search(
            r'(?:CONFIDENCE LEVEL|6\.)\s*:?\s*(High|Medium|Low)',
            text,
            re.IGNORECASE
        )
        if confidence_match:
            result["confidence"] = confidence_match.group(1).capitalize()

        # Try to extract OBJECT COUNT (section 5)
        count_match = re.search(
            r'(?:OBJECT COUNT|5\.)\s*:?\s*(\d+|one|two|three|four|five)',
            text,
            re.IGNORECASE
        )
        if count_match:
            count_str = count_match.group(1).lower()
            # Convert word numbers to integers
            word_to_num = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
            try:
                result["object_count"] = int(count_str) if count_str.isdigit() else word_to_num.get(count_str, 1)
            except:
                result["object_count"] = 1

        # Try to extract ATTRIBUTES (section 7)
        attributes_match = re.search(
            r'(?:ADDITIONAL ATTRIBUTES|7\.)\s*:?([^\n]+)',
            text,
            re.IGNORECASE
        )
        if attributes_match:
            attributes_text = attributes_match.group(1).strip()
            # Split by commas and clean up
            attributes = [attr.strip() for attr in attributes_text.split(',')]
            result["attributes"] = [attr for attr in attributes if attr]
        else:
            # Fallback: extract any listed attributes
            result["attributes"] = self._extract_attributes_fallback(text)

        # Fallback: if we didn't get primary object, try to extract from first line
        if result["primary_object"] == "Unknown":
            first_line = text.split('\n')[0].strip()
            if len(first_line) > 0 and len(first_line) < 100:
                result["primary_object"] = first_line

        # Fallback: if we didn't get details, use first few sentences
        if not result["details"]:
            sentences = text.split('.')[:3]
            result["details"] = '. '.join(sentences).strip()

        return result

    def _extract_attributes_fallback(self, text: str) -> List[str]:
        """
        Fallback method to extract attributes if structured parsing fails.

        Looks for common attribute keywords in the text and extracts them.

        Args:
            text (str): Classification text to search

        Returns:
            List[str]: List of extracted attributes (up to 5)
        """
        # Common descriptive words that might be attributes
        attribute_keywords = [
            'furry', 'fluffy', 'smooth', 'shiny', 'metallic', 'wooden',
            'colorful', 'bright', 'dark', 'large', 'small', 'modern',
            'vintage', 'sleek', 'rustic', 'elegant', 'casual', 'formal'
        ]

        found_attributes = []
        text_lower = text.lower()

        for keyword in attribute_keywords:
            if keyword in text_lower and len(found_attributes) < 5:
                found_attributes.append(keyword)

        return found_attributes if found_attributes else ["detailed", "visible", "clear"]
