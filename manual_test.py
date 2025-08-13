#!/usr/bin/env python3
"""
Manual Product Testing Script
Edit the products below and run to test the parser
"""

from product_parser import ProductParser
import json

# EDIT THESE PRODUCTS FOR TESTING
test_products = [
    {
    "name": "Scunci No Damage Hair Ties",
    "description": "Gentle hair elastics that won't damage or break hair. Soft fabric coating prevents snagging. Assorted neutral colors. 32 count pack. $3.99"
  }
]

def main():
    print("="*60)
    print("MANUAL PRODUCT PARSER TEST")
    print("="*60)
    
    # Show what we're testing
    print(f"\nTesting {len(test_products)} products:")
    for i, product in enumerate(test_products, 1):
        print(f"{i}. {product['name']}")
    
    # Initialize parser
    print("\nInitializing parser...")
    parser = ProductParser()
    
    # Process products
    print("\nProcessing products...")
    results = []
    
    for i, product in enumerate(test_products):
        print(f"\nProcessing: {product['name'][:50]}...")
        
        try:
            # Show the API prompt being sent
            prompt = parser.create_ai_prompt(product['name'], product['description'])
            print(f"\n📤 PROMPT SENT TO PERPLEXITY API:")
            print("-" * 40)
            print(prompt)
            print("-" * 40)
            
            attributes, classification = parser.parse_product(
                product['name'], 
                product['description'], 
                use_ai=True
            )
            
            result = {
                'success': True,
                'name': product['name'],
                'description': product['description'],
                'extracted_attributes': {
                    'hair_type': attributes.hair_type,
                    'hair_texture': attributes.hair_texture,
                    'hair_concern': attributes.hair_concern,
                    'application_method': attributes.application_method,
                    'size_volume': attributes.size_volume,
                    'sulfate_free': attributes.sulfate_free,
                    'color_safe': attributes.color_safe,
                    'key_ingredients': attributes.key_ingredients,
                    'brand': attributes.brand,
                    'price_range': attributes.price_range,
                    'professional_grade': attributes.professional_grade
                },
                'classification': {
                    'category': classification.category,
                    'subcategory': classification.subcategory,
                    'product_group': classification.product_group,
                    'confidence_score': classification.confidence_score
                }
            }
        except Exception as e:
            result = {
                'success': False,
                'name': product['name'],
                'error': str(e)
            }
        
        results.append(result)
    
    # Display results
    print("\n" + "="*60)
    print("RESULTS")
    print("="*60)
    
    for i, result in enumerate(results, 1):
        print(f"\n--- PRODUCT {i}: {result['name'][:40]} ---")
        
        # Show original product details for easy validation
        print(f"\n📝 ORIGINAL PRODUCT:")
        print(f"   Name: {result['name']}")
        print(f"   Description: {result.get('description', 'N/A')}")
        
        if result['success']:
            print("✅ PARSING: SUCCESS")
            
            # Classification
            classification = result['classification']
            print(f"📂 CATEGORY: {classification['category']}")
            print(f"📋 SUBCATEGORY: {classification['subcategory']}")
            print(f"📦 PRODUCT GROUP: {classification['product_group']}")
            print(f"🎯 CONFIDENCE: {classification['confidence_score']:.2f}")
            
            # Key attributes
            attrs = result['extracted_attributes']
            print(f"\n🔍 KEY ATTRIBUTES:")
            if attrs['brand']:
                print(f"   Brand: {attrs['brand']}")
            if attrs['hair_type']:
                print(f"   Hair Type: {attrs['hair_type']}")
            if attrs['hair_concern']:
                print(f"   Hair Concerns: {', '.join(attrs['hair_concern'])}")
            if attrs['size_volume']:
                print(f"   Size: {attrs['size_volume']}")
            if attrs['price_range']:
                print(f"   Price Range: {attrs['price_range']}")
            if attrs['key_ingredients']:
                print(f"   Key Ingredients: {', '.join(attrs['key_ingredients'][:3])}")
            
            # Boolean flags
            print(f"\n✓ FORMULATION:")
            print(f"   Sulfate-Free: {'Yes' if attrs['sulfate_free'] else 'No'}")
            print(f"   Color-Safe: {'Yes' if attrs['color_safe'] else 'No'}")
            print(f"   Professional Grade: {'Yes' if attrs['professional_grade'] else 'No'}")
            
        else:
            print("❌ PARSING: FAILED")
            print(f"Error: {result['error']}")
    
    # Summary
    successful = sum(1 for r in results if r['success'])
    print(f"\n" + "="*60)
    print(f"SUMMARY: {successful}/{len(results)} products parsed successfully")
    print("="*60)
    
    # Save results to file
    with open('manual_test_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print("\n📁 Detailed results saved to: manual_test_results.json")

if __name__ == "__main__":
    main()