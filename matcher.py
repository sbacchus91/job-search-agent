import re
from config import load_settings

def is_location_valid(location, title="", description=""):
    """
    Checks if job location is in New York (NY/NYC) or Remote within the United States.
    Excludes international non-US locations (e.g., SAARC, Europe, UK, APAC, India, Germany, etc.).
    """
    loc_text = f"{location} {title}".lower()
    desc_text = description[:500].lower() if description else ""
    full_loc = f"{loc_text} {desc_text}"
    
    # Non-US international location exclusion list
    international_exclusions = [
        "saarc", "bangalore", "india", "london", "uk", "united kingdom", 
        "germany", "berlin", "munich", "france", "paris", "europe", "emea", 
        "apac", "singapore", "australia", "sydney", "melbourne", "latam",
        "brazil", "tokyo", "japan", "china", "hong kong", "canada", "toronto"
    ]
    
    for ex in international_exclusions:
        pattern = r'\b' + re.escape(ex) + r'\b'
        if re.search(pattern, loc_text):
            # Exclude unless explicitly marked as US/NY
            if not ("new york" in loc_text or "nyc" in loc_text or "united states" in loc_text or "us remote" in loc_text or "remote (us)" in loc_text):
                return False

    # Positive match indicators for New York or US / Remote US
    ny_patterns = [r'\bnew york\b', r'\bny\b', r'\bnyc\b', r'\bmanhattan\b', r'\bbrooklyn\b']
    us_patterns = [
        r'\bremote\b', r'\bunited states\b', r'\busa?\b', 
        r'\bnorth america\b', r'\bamericas\b', r'\bus remote\b'
    ]
    
    has_ny = any(re.search(p, full_loc) for p in ny_patterns)
    has_us = any(re.search(p, full_loc) for p in us_patterns)
    
    return has_ny or has_us

def evaluate_job(title, description, company="", location=""):
    settings = load_settings()
    target_roles = settings.get("target_roles", [])
    tech_keywords = settings.get("keywords_technical", [])
    customer_keywords = settings.get("keywords_customer", [])
    
    # 1. Location Validation
    if not is_location_valid(location, title, description):
        return {
            "match_score": 0,
            "matched_role": None,
            "tech_tags": [],
            "customer_tags": [],
            "is_hybrid": False,
            "location_valid": False
        }
        
    full_text = f"{title} {company} {location} {description}".lower()
    title_lower = title.lower()
    
    matched_role = None
    role_score = 0
    
    # Title matching
    for role in target_roles:
        role_lower = role.lower()
        if role_lower in title_lower:
            matched_role = role
            role_score = 40  # Direct title match gets high base points
            break
            
    if not matched_role:
        # Check partial title matches
        for role in target_roles:
            words = role.lower().split()
            if all(w in title_lower for w in words):
                matched_role = role
                role_score = 35
                break

    # Keyword extraction
    found_tech = []
    for kw in tech_keywords:
        pattern = r'\b' + re.escape(kw.lower()) + r'\b'
        if re.search(pattern, full_text):
            found_tech.append(kw)
            
    found_customer = []
    for kw in customer_keywords:
        pattern = r'\b' + re.escape(kw.lower()) + r'\b'
        if re.search(pattern, full_text):
            found_customer.append(kw)
            
    # Calculate score component
    tech_score = min(30, len(found_tech) * 5)
    customer_score = min(30, len(found_customer) * 5)
    
    total_score = role_score + tech_score + customer_score
    
    # Boost if hybrid (has both tech and customer keywords)
    if found_tech and found_customer:
        total_score += 10
        
    total_score = min(100, max(0, total_score))
    
    if not matched_role:
        if "solution" in title_lower or "technical account" in title_lower or "sales engineer" in title_lower or "architecture" in title_lower:
            matched_role = "Software Technical Solutions Role"
        else:
            matched_role = "Technical / Customer Hybrid Role"
            
    return {
        "match_score": total_score,
        "matched_role": matched_role,
        "tech_tags": list(set(found_tech))[:6],
        "customer_tags": list(set(found_customer))[:6],
        "is_hybrid": len(found_tech) > 0 and len(found_customer) > 0,
        "location_valid": True
    }
