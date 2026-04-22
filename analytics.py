def get_investment_score(price, rent):
    # Investment Score = ROI factor + Growth factor
    annual_rent = rent * 12
    roi = (annual_rent / price) * 100 if price > 0 else 0
    
    # Base ROI score (Assuming >4% is 10/10 in India, <2% is 2/10)
    roi_score = min(10, (roi / 4.0) * 10)
    
    # Capital appreciation estimation (Mock 5-12% based on random factors, just a heuristic here)
    growth_score = 8.5 # hardcoded avg for SaaS demo
    
    final_score = (roi_score * 0.6) + (growth_score * 0.4)
    final_score = min(10, max(1, final_score))
    
    return {
        'roi_percentage': round(roi, 2),
        'investment_score': round(final_score, 1),
        'verdict': 'Excellent' if final_score >= 8 else 'Good' if final_score >= 6 else 'Fair'
    }

def future_price_prediction(current_price):
    # 1 year, 3 year, 5 year projections appending 8% YoY average
    return {
        '1_year': round(current_price * 1.08),
        '3_year': round(current_price * (1.08 ** 3)),
        '5_year': round(current_price * (1.08 ** 5))
    }
