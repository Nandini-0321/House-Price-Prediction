import pandas as pd
import numpy as np
import pickle
import os
import logging
import json
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from xgboost import XGBRegressor
from sklearn.metrics import r2_score

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def train_dual_models():
    data_path = 'dataset/india_housing.csv'
    if not os.path.exists(data_path):
        logging.error("Dataset not found. Run utils/data_generator.py first.")
        return False
        
    df = pd.read_csv(data_path)
    
    # Create price_per_sqft target
    if 'price_per_sqft' not in df.columns:
        df['price_per_sqft'] = df['price'] / df['area']
        df.to_csv(data_path, index=False)
    
    # Compute City Averages from the same data
    city_averages = {}
    global_avg_sqft = df['price_per_sqft'].mean()
    
    for city in df['city'].unique():
        city_df = df[df['city'] == city]
        avg_price = city_df['price'].mean()
        avg_sqft = city_df['price_per_sqft'].mean()
        
        city_averages[city] = {
            'city_avg_price': float(avg_price),
            'city_avg_sqft': float(avg_sqft),
            'localities': city_df['locality'].unique().tolist()
        }
    
    analytics_data = {
        'city_averages': city_averages,
        'global_avg_sqft': float(global_avg_sqft)
    }
    
    os.makedirs('models', exist_ok=True)
    with open('models/analytics_data.json', 'w') as f:
        json.dump(analytics_data, f)
        
    numeric_features = ['area', 'bedrooms', 'bathrooms', 'age', 'parking', 'amenities_score']
    categorical_features = ['city', 'locality', 'property_type']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse=False), categorical_features)
        ])
        
    def train_target(target):
        X = df.drop(['price', 'rent', 'price_per_sqft'], axis=1, errors='ignore')
        y = df[target]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # XGBoost explicitly requested
        pipe = Pipeline(steps=[
            ('prep', preprocessor), 
            ('model', XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42, n_jobs=1))
        ])
        
        pipe.fit(X_train, y_train)
        preds = pipe.predict(X_test)
        r2 = r2_score(y_test, preds)
                
        logging.info(f"Target {target}: XGBRegressor R2: {r2}")
        
        with open(f'models/best_{target}_model.pkl', 'wb') as f:
            pickle.dump(pipe, f)
            
        return r2

    r2_price = train_target('price_per_sqft')
    r2_rent = train_target('rent')
    
    return {
        'price_per_sqft_r2': r2_price,
        'rent_r2': r2_rent
    }

if __name__ == '__main__':
    train_dual_models()
