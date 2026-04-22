from services.prediction_service import prediction_service
import json

def test_prediction():
    input_data = {
        'city': 'Bangalore',
        'locality': 'Whitefield',
        'property_type': 'Apartment',
        'area': 1500,
        'bedrooms': 3,
        'bathrooms': 3,
        'age': 5,
        'parking': 1,
        'amenities_score': 8
    }
    
    print("Testing Price Prediction for Bangalore, Whitefield, 1500 sqft:")
    res_price = prediction_service.predict(input_data, target='price')
    print(json.dumps(res_price, indent=4))
    
    print("\nTesting Rent Prediction for Bangalore, Whitefield, 1500 sqft:")
    res_rent = prediction_service.predict(input_data, target='rent')
    print(json.dumps(res_rent, indent=4))

if __name__ == "__main__":
    test_prediction()
