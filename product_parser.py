#!/usr/bin/env python3
"""
Hair Care Product Parser and Categorizer
Extracts product attributes and classifies products into taxonomy hierarchy
"""

import json
import re
from typing import Dict, List, Optional, Any, Tuple
import requests
from dataclasses import dataclass, asdict
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class ProductAttributes:
    """Data class for product attributes"""
    # Basic attributes
    hair_type: Optional[str] = None
    hair_texture: Optional[str] = None
    hair_concern: List[str] = None
    application_method: Optional[str] = None
    size_volume: Optional[str] = None
    scent: Optional[str] = None
    
    # Formulation attributes
    sulfate_free: Optional[bool] = None
    paraben_free: Optional[bool] = None
    silicone_free: Optional[bool] = None
    organic: Optional[bool] = None
    vegan: Optional[bool] = None
    cruelty_free: Optional[bool] = None
    color_safe: Optional[bool] = None
    heat_protection: Optional[str] = None
    uv_protection: Optional[bool] = None
    dermatologist_tested: Optional[bool] = None
    
    # Advanced attributes
    key_ingredients: List[str] = None
    technology: List[str] = None
    hair_porosity: Optional[str] = None
    specialty_features: List[str] = None
    professional_grade: Optional[bool] = None
    salon_quality: Optional[bool] = None
    
    # Product details
    brand: Optional[str] = None
    product_line: Optional[str] = None
    product_name: Optional[str] = None
    description: Optional[str] = None
    price_range: Optional[str] = None
    target_demographic: List[str] = None
    usage_frequency: Optional[str] = None
    
    def __post_init__(self):
        # Initialize lists if None
        if self.hair_concern is None:
            self.hair_concern = []
        if self.key_ingredients is None:
            self.key_ingredients = []
        if self.technology is None:
            self.technology = []
        if self.specialty_features is None:
            self.specialty_features = []
        if self.target_demographic is None:
            self.target_demographic = []

@dataclass
class ProductClassification:
    """Data class for product taxonomy classification"""
    segment: str = "Beauty/Personal Care/Hygiene"
    family: str = "Hair Products"
    brand: str = "JTV"
    product_line: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    product_group: Optional[str] = None
    product_type: Optional[str] = None
    confidence_score: float = 0.0

class ProductParser:
    """AI-powered product parser for extracting attributes and classification"""
    
    def __init__(self, taxonomy_file: str = "hair_care_taxonomy_updated.json", api_key: Optional[str] = None):
        """Initialize the parser with taxonomy and Perplexity API"""
        self.taxonomy = self.load_taxonomy(taxonomy_file)
        self.api_key = api_key or os.getenv('PERPLEXITY_API_KEY') or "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"
        self.api_url = "https://api.perplexity.ai/chat/completions"
        
        # Pre-compile regex patterns for performance
        self.size_pattern = re.compile(r'(\d+(?:\.\d+)?)\s*(fl\s*oz|oz|ml|g|kg|lb)', re.IGNORECASE)
        self.price_pattern = re.compile(r'\$(\d+(?:\.\d+)?)', re.IGNORECASE)
        
    def load_taxonomy(self, filepath: str) -> Dict[str, Any]:
        """Load taxonomy structure from JSON file"""
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise Exception(f"Taxonomy file {filepath} not found")
        except json.JSONDecodeError:
            raise Exception(f"Invalid JSON in taxonomy file {filepath}")
    
    def extract_basic_attributes(self, name: str, description: str) -> Dict[str, Any]:
        """Extract basic attributes using regex and keyword matching"""
        attributes = {}
        text = f"{name} {description}".lower()
        
        # Extract size/volume
        size_match = self.size_pattern.search(text)
        if size_match:
            attributes['size_volume'] = f"{size_match.group(1)} {size_match.group(2)}"
        
        # Extract price range
        price_match = self.price_pattern.search(text)
        if price_match:
            price = float(price_match.group(1))
            if price < 10:
                attributes['price_range'] = "Under $10"
            elif price < 20:
                attributes['price_range'] = "$10-$20"
            elif price < 30:
                attributes['price_range'] = "$20-$30"
            elif price < 50:
                attributes['price_range'] = "$30-$50"
            elif price < 100:
                attributes['price_range'] = "$50-$100"
            else:
                attributes['price_range'] = "Over $100"
        
        # Extract boolean attributes using keywords
        boolean_keywords = {
            'sulfate_free': ['sulfate free', 'sulfate-free', 'no sulfates'],
            'paraben_free': ['paraben free', 'paraben-free', 'no parabens'],
            'silicone_free': ['silicone free', 'silicone-free', 'no silicones'],
            'organic': ['organic', 'certified organic'],
            'vegan': ['vegan', 'plant-based'],
            'cruelty_free': ['cruelty free', 'cruelty-free', 'not tested on animals'],
            'color_safe': ['color safe', 'color-safe', 'color protecting'],
            'uv_protection': ['uv protection', 'sun protection', 'spf'],
            'professional_grade': ['professional', 'salon grade', 'pro'],
            'salon_quality': ['salon quality', 'salon grade', 'professional quality']
        }
        
        for attr, keywords in boolean_keywords.items():
            attributes[attr] = any(keyword in text for keyword in keywords)
        
        # Extract hair type
        hair_types = ['oily', 'dry', 'normal', 'combination']
        for hair_type in hair_types:
            if hair_type in text:
                attributes['hair_type'] = hair_type.title()
                break
        
        # Extract hair texture
        textures = ['fine', 'medium', 'thick', 'coarse']
        for texture in textures:
            if texture in text:
                attributes['hair_texture'] = texture.title()
                break
        
        return attributes
    
    def _get_taxonomy_for_prompt(self) -> str:
        """Generate formatted taxonomy structure for AI prompt"""
        taxonomy_text = ""
        
        try:
            categories = self.taxonomy.get('taxonomy_structure', {}).get('category', {})
            
            for cat_key, cat_data in categories.items():
                category_name = cat_data.get('name', cat_key)
                taxonomy_text += f"\n{category_name}:\n"
                
                subcategories = cat_data.get('subcategories', {})
                for subcat_key, subcat_data in subcategories.items():
                    subcat_name = subcat_data.get('name', subcat_key)
                    taxonomy_text += f"  - {subcat_name}:\n"
                    
                    product_groups = subcat_data.get('product_groups', {})
                    for pg_key, pg_data in product_groups.items():
                        pg_name = pg_data.get('name', pg_key)
                        taxonomy_text += f"    → {pg_name}\n"
                        
                        # Add specific product types if available
                        products = pg_data.get('products', [])
                        if products:
                            product_list = ', '.join(products[:5])  # Show first 5
                            if len(products) > 5:
                                product_list += f" (and {len(products)-5} more)"
                            taxonomy_text += f"      ({product_list})\n"
        
        except Exception as e:
            # Fallback to basic structure if parsing fails
            taxonomy_text = """
Hair Care Products:
  - Cleansing Products → Shampoos (Clarifying, Moisturizing, Color-Safe, Sulfate-Free, Dry, Anti-Dandruff, Volumizing, Curl-Specific, Baby, Medicated)
  - Cleansing Products → Co-washes & Cleansing Conditioners (Cleansing Conditioners, Low-Poo, No-Poo, Micellar Cleansers)
  - Conditioning Products → Rinse-out Conditioners (Daily, Deep, Color-Safe, Volumizing, Curl-Specific, Protein, Moisturizing)
  - Conditioning Products → Leave-in Treatments (Leave-in Conditioners, Hair Serums, Hair Oils, Heat Protectants, Detangling Sprays, Hair Primers, Split End Treatments)
  - Styling Products → Gels & Styling Creams (Hair Gels, Styling Creams, Hair Wax/Pomade, Hair Mousse/Foam, Curl Creams, Hair Paste, Hair Clay)
  - Styling Products → Sprays & Finishing Products (Hair Sprays, Texturizing Sprays, Sea Salt Sprays, Shine Sprays, Volume Sprays, Anti-Humidity Sprays, Thermal Protection Sprays)
  - Hair Color Products → Hair Dyes & Colors (Permanent, Semi-Permanent, Temporary, Hair Chalk/Color Sprays, Color-Depositing Conditioners, Hair Toners, Root Touch-Up)
  - Hair Treatment Products → Masks & Deep Treatments (Hair Masks, Protein Treatments, Moisturizing Treatments, Repair Treatments, Scalp Masks, Overnight Treatments, Bond Building Treatments)
  - Hair Growth Products → Hair Growth Serums (Growth Stimulating, Hair Loss Prevention, Scalp Stimulating Treatments, DHT Blockers, Follicle Strengthening)
  - Scalp Care Products → Scalp Treatments (Scalp Scrubs, Scalp Tonics, Anti-Dandruff Treatments, Scalp Moisturizers, Scalp Serums, Scalp Oils)
  - Hair Tools (Powered) → Hair Dryers & Styling Tools (Hair Dryers, Curling Irons, Hair Straighteners, Hot Rollers, Hair Clippers, Curling Wands, Multi-Styling Tools)
  - Hair Accessories → Hair Clips & Bands (Hair Clips, Hair Ties, Headbands, Bobby Pins, Hair Barrettes, Hair Scrunchies, Hair Pins)

Hair Removal/Masking Products:
  - Shaving Products → Razors & Blades (Disposable, Safety, Electric, Replacement Blades, Straight Razors)
  - Hair Removal Products → Hair Removal Creams (Depilatory Creams, Hair Removal Gels, Sensitive Skin Formulas, Face Hair Removal Creams)
"""
        
        return taxonomy_text.strip()
    
    def create_ai_prompt(self, name: str, description: str) -> str:
        """Create AI prompt for advanced attribute extraction and classification"""
        
        # Get taxonomy structure for the prompt
        taxonomy_structure = self._get_taxonomy_for_prompt()
        
        return f"""
        You are an expert hair care product analyst with access to our complete product taxonomy. 
        
        PRODUCT TAXONOMY STRUCTURE:
        {taxonomy_structure}

        Product Name: {name}
        Product Description: {description}

        Please extract detailed attributes AND classify this product into our taxonomy structure.
        Return a JSON object with the following format:

        {{
            "attributes": {{
                "hair_concern": ["Volume", "Damage Repair", "Color Protection", "Anti-Frizz", "Curl Definition", "Shine", "Strengthening", "Moisturizing", "Oil Control", "Scalp Care", "Hair Growth", "Thickening"],
                "application_method": "Rinse-Out|Leave-In|Spray|Foam|Cream|Oil|Gel|Powder|Wax|Clay",
                "scent": "description of scent or 'Unscented'",
                "heat_protection": "None|Up to 350°F|Up to 400°F|Up to 450°F|Professional Grade",
                "key_ingredients": ["list of active ingredients"],
                "technology": ["Fermented Ingredients", "Microbiome Care", "pH Balancing", "Anti-Aging", "Bond Building", "Color Lock", "Thermal Protection", "Scalp Stimulation", "Follicle Strengthening"],
                "hair_porosity": "Low Porosity|High Porosity|Normal Porosity|All Porosity Levels",
                "specialty_features": ["Anti-Dandruff", "Anti-Lice", "Scalp Soothing", "Growth Stimulating", "Thickening", "Detangling", "Anti-Static", "Humidity Resistant", "Long-Lasting Hold", "Flexible Hold", "Strong Hold"],
                "target_demographic": ["Women", "Men", "Kids", "Teens", "Professional Use", "All Ages"],
                "usage_frequency": "Daily|Weekly|Bi-Weekly|Monthly|As Needed",
                "brand": "extracted brand name",
                "product_line": "extracted product line if mentioned"
            }},
            "classification": {{
                "category": "exact category name from taxonomy",
                "subcategory": "exact subcategory name from taxonomy", 
                "product_group": "exact product group name from taxonomy",
                "product_type": "most specific product type from taxonomy",
                "confidence_score": 0.95,
                "reasoning": "brief explanation for classification choice"
            }}
        }}

        CLASSIFICATION RULES:
        - Use EXACT names from the provided taxonomy structure
        - Choose the most specific classification possible
        - Confidence score should reflect certainty (0.0-1.0)
        - Consider product function, ingredients, and target use
        - Only include attributes that can be clearly determined from the product information
        """
    
    def extract_ai_attributes(self, name: str, description: str) -> Dict[str, Any]:
        """Use Perplexity AI to extract advanced attributes"""
        if not self.api_key:
            print("No API key provided, skipping AI extraction")
            return {}
            
        try:
            prompt = self.create_ai_prompt(name, description)
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "sonar-pro",
                "messages": [
                    {"role": "system", "content": "You are a hair care product expert. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.1,
                "max_tokens": 500
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            
            response_data = response.json()
            ai_response = response_data['choices'][0]['message']['content'].strip()
            
            # Clean up response to extract JSON
            if '```json' in ai_response:
                ai_response = ai_response.split('```json')[1].split('```')[0].strip()
            elif '```' in ai_response:
                ai_response = ai_response.split('```')[1].strip()
            
            parsed_response = json.loads(ai_response)
            
            # Handle new format with attributes and classification sections
            if 'attributes' in parsed_response and 'classification' in parsed_response:
                return {
                    'ai_attributes': parsed_response['attributes'],
                    'ai_classification': parsed_response['classification']
                }
            else:
                # Fallback for old format
                return {'ai_attributes': parsed_response, 'ai_classification': {}}
            
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            return {}
        except json.JSONDecodeError as e:
            print(f"JSON parsing failed: {e}")
            return {}
        except Exception as e:
            print(f"AI extraction failed: {e}")
            return {}
    
    def classify_product(self, name: str, description: str) -> ProductClassification:
        """Classify product into taxonomy hierarchy"""
        text = f"{name} {description}".lower()
        classification = ProductClassification()
        
        # Use keyword mapping from taxonomy
        keyword_mapping = self.taxonomy.get('classification_rules', {}).get('keyword_mapping', {})
        
        best_match = None
        max_matches = 0
        
        for keyword, path in keyword_mapping.items():
            if keyword in text:
                match_count = text.count(keyword)
                if match_count > max_matches:
                    max_matches = match_count
                    best_match = path
        
        if best_match:
            # Parse the path to extract hierarchy levels
            path_parts = best_match.split('.')
            
            if len(path_parts) >= 1:
                classification.category = self._get_category_name(path_parts[0])
            if len(path_parts) >= 2:
                classification.subcategory = self._get_subcategory_name(path_parts[0], path_parts[1])
            if len(path_parts) >= 3:
                classification.product_group = self._get_product_group_name(path_parts[0], path_parts[1], path_parts[2])
            
            classification.confidence_score = min(max_matches * 0.3, 1.0)
        
        # Additional classification logic for specific product types
        classification = self._refine_classification(text, classification)
        
        return classification
    
    def _get_category_name(self, category_key: str) -> str:
        """Get category display name from key"""
        categories = self.taxonomy.get('taxonomy_structure', {}).get('category', {})
        if category_key in categories:
            return categories[category_key].get('name', category_key)
        return category_key
    
    def _get_subcategory_name(self, category_key: str, subcategory_key: str) -> str:
        """Get subcategory display name from keys"""
        try:
            categories = self.taxonomy.get('taxonomy_structure', {}).get('category', {})
            subcategories = categories.get(category_key, {}).get('subcategories', {})
            return subcategories.get(subcategory_key, {}).get('name', subcategory_key)
        except:
            return subcategory_key
    
    def _get_product_group_name(self, category_key: str, subcategory_key: str, product_group_key: str) -> str:
        """Get product group display name from keys"""
        try:
            categories = self.taxonomy.get('taxonomy_structure', {}).get('category', {})
            subcategories = categories.get(category_key, {}).get('subcategories', {})
            product_groups = subcategories.get(subcategory_key, {}).get('product_groups', {})
            return product_groups.get(product_group_key, {}).get('name', product_group_key)
        except:
            return product_group_key
    
    def _refine_classification(self, text: str, classification: ProductClassification) -> ProductClassification:
        """Refine classification based on additional analysis"""
        
        # Specific product type detection
        if 'growth' in text or 'dht' in text or 'hair loss' in text:
            classification.category = "Hair Care Products"
            classification.subcategory = "Hair Growth Products"
            classification.product_group = "Hair Growth Serums"
            classification.confidence_score = max(classification.confidence_score, 0.8)
        
        elif 'scalp' in text:
            classification.category = "Hair Care Products"
            classification.subcategory = "Scalp Care Products"
            classification.product_group = "Scalp Treatments"
            classification.confidence_score = max(classification.confidence_score, 0.7)
        
        elif any(tool in text for tool in ['dryer', 'curling iron', 'straightener', 'clipper']):
            classification.category = "Hair Care Products"
            classification.subcategory = "Hair Tools (Powered)"
            classification.product_group = "Hair Dryers & Styling Tools"
            classification.confidence_score = max(classification.confidence_score, 0.9)
        
        return classification
    
    def parse_product(self, name: str, description: str, use_ai: bool = True) -> Tuple[ProductAttributes, ProductClassification]:
        """Main parsing function - extract attributes and classify product"""
        
        # Extract basic attributes
        basic_attrs = self.extract_basic_attributes(name, description)
        
        # Extract AI attributes if enabled
        ai_response = {}
        if use_ai:
            ai_response = self.extract_ai_attributes(name, description)
        
        # Combine attributes (prioritize AI attributes over basic ones)
        ai_attrs = ai_response.get('ai_attributes', {})
        combined_attrs = {**basic_attrs, **ai_attrs}
        
        # Set required fields
        combined_attrs['product_name'] = name
        combined_attrs['description'] = description
        
        # Create ProductAttributes object
        attributes = ProductAttributes(**combined_attrs)
        
        # Get classification (prefer AI classification over rule-based)
        ai_classification = ai_response.get('ai_classification', {})
        
        if ai_classification and ai_classification.get('category'):
            # Use AI classification
            classification = ProductClassification(
                category=ai_classification.get('category'),
                subcategory=ai_classification.get('subcategory'),
                product_group=ai_classification.get('product_group'),
                product_type=ai_classification.get('product_type'),
                confidence_score=ai_classification.get('confidence_score', 0.0)
            )
        else:
            # Fallback to rule-based classification
            classification = self.classify_product(name, description)
        
        # Extract brand and product line from attributes if classification doesn't have them
        if attributes.brand:
            classification.brand = attributes.brand
        if attributes.product_line:
            classification.product_line = attributes.product_line
        
        return attributes, classification
    
    def parse_batch(self, products: List[Dict[str, str]], use_ai: bool = True) -> List[Dict[str, Any]]:
        """Parse multiple products in batch"""
        results = []
        
        for i, product in enumerate(products):
            name = product.get('name', '')
            description = product.get('description', '')
            
            try:
                attributes, classification = self.parse_product(name, description, use_ai)
                
                result = {
                    'id': i + 1,
                    'original_name': name,
                    'original_description': description,
                    'attributes': asdict(attributes),
                    'classification': asdict(classification),
                    'processed_at': datetime.now().isoformat(),
                    'parsing_success': True
                }
                
            except Exception as e:
                result = {
                    'id': i + 1,
                    'original_name': name,
                    'original_description': description,
                    'error': str(e),
                    'parsing_success': False,
                    'processed_at': datetime.now().isoformat()
                }
            
            results.append(result)
            print(f"Processed {i+1}/{len(products)}: {name[:50]}...")
        
        return results
    
    def export_results(self, results: List[Dict[str, Any]], filename: str = None) -> str:
        """Export parsing results to JSON file"""
        if filename is None:
            filename = f"parsed_products_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        
        return filename

# Example usage and testing
def main():
    """Example usage of the ProductParser"""
    
    # Initialize parser (set your Perplexity API key in .env file or pass it directly)
    parser = ProductParser()
    
    # Test products
    test_products = [
        {
            "name": "Pantene Pro-V Daily Moisture Renewal Shampoo",
            "description": "Gentle sulfate-free shampoo for dry, damaged hair. Contains vitamins and antioxidants. Safe for color-treated hair. 12.6 fl oz bottle. $15.99"
        },
        {
            "name": "Advanced Hair Growth Serum with DHT Blockers",
            "description": "Professional strength serum with 5% Minoxidil, caffeine, and peptides. Stimulates hair follicles and blocks DHT. For men and women with thinning hair. Use daily. 2 fl oz. $89.99"
        },
        {
            "name": "Moroccan Oil Treatment Light",
            "description": "Lightweight argan oil treatment for fine hair. Heat protection up to 450°F. Adds shine without weighing hair down. Leave-in formula. 3.4 fl oz. $44.00"
        }
    ]
    
    # Parse products (set use_ai=False if no Perplexity API key)
    print("Starting product parsing...")
    use_ai = bool(parser.api_key)
    print(f"AI extraction: {'Enabled' if use_ai else 'Disabled (no API key)'}")
    
    results = parser.parse_batch(test_products, use_ai=use_ai)
    
    # Export results
    filename = parser.export_results(results)
    print(f"\nResults exported to: {filename}")
    
    # Display summary
    successful = sum(1 for r in results if r['parsing_success'])
    print(f"Successfully parsed: {successful}/{len(results)} products")

if __name__ == "__main__":
    main()