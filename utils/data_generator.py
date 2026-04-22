import pandas as pd
import numpy as np
import os
import random

def generate_indian_real_estate_data():
    np.random.seed(42)
    random.seed(42)
    n_samples = 5000
    
    cities = {
        'Mumbai': {'localities': ['Bandra', 'Andheri', 'Powai', 'Worli'], 'base_price': 15000, 'rent_yield': 0.03},
        'Bangalore': {'localities': ['Whitefield', 'Indiranagar', 'Koramangala', 'HSR Layout'], 'base_price': 8000, 'rent_yield': 0.04},
        'Delhi': {'localities': ['Vasant Kunj', 'Dwarka', 'Hauz Khas', 'Saket'], 'base_price': 10000, 'rent_yield': 0.03},
        'Hyderabad': {'localities': ['Banjara Hills', 'Jubilee Hills', 'Gachibowli', 'Kukatpally'], 'base_price': 6000, 'rent_yield': 0.045},
        'Chennai': {'localities': ['Adyar', 'Anna Nagar', 'Velachery', 'T Nagar'], 'base_price': 7000, 'rent_yield': 0.035}
    }
    
    data = []
    for _ in range(n_samples):
        city = random.choice(list(cities.keys()))
        locality = random.choice(cities[city]['localities'])
        
        prop_types = ['Apartment', 'Villa', 'Independent House']
        prop_type = random.choices(prop_types, weights=[0.8, 0.1, 0.1])[0]
        
        if prop_type == 'Apartment':
            area = np.random.randint(500, 3000)
        else:
            area = np.random.randint(1500, 6000)
            
        bedrooms = max(1, area // 600 + np.random.randint(-1, 2))
        bathrooms = max(1, bedrooms + np.random.randint(-1, 1))
        
        age = np.random.randint(0, 20)
        parking = random.choices([1, 0], weights=[0.9, 0.1])[0] if prop_type != 'Apartment' else random.choices([1, 0], weights=[0.7, 0.3])[0]
        amenities_score = np.random.randint(1, 10)
        
        # Base computation
        city_base = cities[city]['base_price']
        
        # Locality modifier based on arbitrary index in list just for variance
        loc_mod = 1.0 - (cities[city]['localities'].index(locality) * 0.1)
        
        # Type modifier
        type_mod = 1.0
        if prop_type == 'Villa': type_mod = 1.5
        elif prop_type == 'Independent House': type_mod = 1.2
        
        # Age modifier (depreciation)
        age_mod = max(0.6, 1.0 - (age * 0.015))
        
        price = area * city_base * loc_mod * type_mod * age_mod
        price += parking * 500000
        price += (amenities_score / 10) * price * 0.2
        
        # Add market noise
        price = price * np.random.normal(1.0, 0.1)
        price = int(price)
        
        # Rent calculation based on yield + noise
        rent_yield = cities[city]['rent_yield']
        rent = (price * rent_yield) / 12
        rent = rent * np.random.normal(1.0, 0.05)
        rent = int(max(rent, 5000))
        
        data.append({
            'city': city,
            'locality': locality,
            'property_type': prop_type,
            'area': area,
            'bedrooms': bedrooms,
            'bathrooms': bathrooms,
            'age': age,
            'parking': parking,
            'amenities_score': amenities_score,
            'price': price,
            'rent': rent
        })
        
    df = pd.DataFrame(data)
    os.makedirs('dataset', exist_ok=True)
    df.to_csv('dataset/india_housing.csv', index=False)
    print("Indian Housing Dataset generated at dataset/india_housing.csv")

if __name__ == '__main__':
    generate_indian_real_estate_data()
