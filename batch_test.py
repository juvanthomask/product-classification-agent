#!/usr/bin/env python3
"""
Batch Product Testing Script
Test multiple products at once with simplified output
"""

from product_parser import ProductParser
import json

# EDIT THESE PRODUCTS FOR BATCH TESTING
test_products = [
    {
        "name": "L'Oreal Paris Elvive Total Repair 5 Shampoo",
        "description": "Repairing shampoo for damaged hair with ceramide and protein. Restores 5 signs of damage: hair fall, dryness, roughness, dullness, split ends. Sulfate-free formula. 12.6 fl oz. $6.99"
    },
    {
        "name": "Rogaine Women's 5% Minoxidil Foam Hair Regrowth Treatment",
        "description": "FDA-approved hair regrowth treatment for women with hereditary hair loss. Contains 5% minoxidil. Clinically proven results in 12 weeks. Apply twice daily to scalp. Easy-to-use foam formula. 4-month supply. $49.99"
    },
    {
        "name": "Scunci No Damage Hair Ties",
        "description": "Gentle hair elastics that won't damage or break hair. Soft fabric coating prevents snagging. Assorted neutral colors. 32 count pack. $3.99"
    },
    {
        "name": "TRESemmé Keratin Smooth Heat Protectant Spray",
        "description": "Heat protection spray up to 450°F with keratin and marula oil. Reduces frizz and adds shine. For all hair types. Leave-in formula. 8 fl oz. $4.99"
    },
    {
        "name": "Conair 1875 Watt Pro Hair Dryer",
        "description": "Professional ionic hair dryer with ceramic technology. 3 heat and 2 speed settings. Cool shot button. Reduces frizz and adds shine. Includes concentrator and diffuser. $29.99"
    }
]

def main():
    print("="*80)
    print("BATCH PRODUCT PARSER TEST")
    print("="*80)
    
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
        print(f"\n🔄 Processing {i+1}/{len(test_products)}: {product['name'][:50]}...")
        
        try:
            attributes, classification = parser.parse_product(
                product['name'], 
                product['description'], 
                use_ai=True
            )
            
            result = {
                'success': True,
                'name': product['name'],
                'description': product['description'],
                'classification': {
                    'category': classification.category,
                    'subcategory': classification.subcategory,
                    'product_group': classification.product_group,
                    'confidence_score': classification.confidence_score
                },
                'key_attributes': {
                    'brand': attributes.brand,
                    'hair_concerns': attributes.hair_concern,
                    'price_range': attributes.price_range,
                    'key_ingredients': attributes.key_ingredients[:3] if attributes.key_ingredients else []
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
    print("\n" + "="*80)
    print("BATCH TEST RESULTS")
    print("="*80)
    
    successful = 0
    
    for i, result in enumerate(results, 1):
        print(f"\n--- PRODUCT {i}: {result['name'][:60]} ---")
        
        # Show original product details
        print(f"\n📝 ORIGINAL PRODUCT:")
        print(f"   Name: {result['name']}")
        if 'description' in result:
            desc = result['description'][:100] + "..." if len(result['description']) > 100 else result['description']
            print(f"   Description: {desc}")
        
        if result['success']:
            successful += 1
            print("\n✅ PARSING: SUCCESS")
            
            # Classification
            classification = result['classification']
            print(f"📂 CLASSIFICATION:")
            print(f"   Category: {classification['category']}")
            print(f"   Subcategory: {classification['subcategory']}")
            print(f"   Product Group: {classification['product_group']}")
            print(f"   Confidence: {classification['confidence_score']:.2f}")
            
            # Key attributes
            attrs = result['key_attributes']
            print(f"\n🔍 KEY ATTRIBUTES:")
            if attrs['brand']:
                print(f"   Brand: {attrs['brand']}")
            if attrs['hair_concerns']:
                print(f"   Hair Concerns: {', '.join(attrs['hair_concerns'])}")
            if attrs['price_range']:
                print(f"   Price Range: {attrs['price_range']}")
            if attrs['key_ingredients']:
                print(f"   Key Ingredients: {', '.join(attrs['key_ingredients'])}")
                
        else:
            print("\n❌ PARSING: FAILED")
            print(f"   Error: {result['error']}")
    
    # Summary
    print(f"\n" + "="*80)
    print(f"BATCH TEST SUMMARY")
    print("="*80)
    print(f"📊 Results: {successful}/{len(results)} products parsed successfully")
    print(f"📈 Success Rate: {(successful/len(results)*100):.1f}%")
    
    # Category distribution
    categories = {}
    for result in results:
        if result['success']:
            cat = result['classification']['category']
            categories[cat] = categories.get(cat, 0) + 1
    
    if categories:
        print(f"\n📂 Category Distribution:")
        for category, count in sorted(categories.items()):
            print(f"   {category}: {count} products")
    
    # Save results to file
    with open('batch_test_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n📁 Detailed results saved to: batch_test_results.json")
    print("="*80)

if __name__ == "__main__":
    main()