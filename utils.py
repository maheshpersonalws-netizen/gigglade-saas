import re
from datetime import datetime

def validate_email(email: str) -> bool:
    """Validate email format using regex."""
    if not email:
        return True
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone: str) -> bool:
    """Validate 10-12 digit phone number."""
    if not phone:
        return True
    cleaned = re.sub(r'[\s\-\+\(\)]', '', phone)
    return cleaned.isdigit() and 10 <= len(cleaned) <= 12

def validate_gst(gstin: str) -> bool:
    """Validate Indian 15-character GSTIN format."""
    if not gstin:
        return True
    pattern = r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$'
    return bool(re.match(pattern, gstin.strip().upper()))

def validate_pan(pan: str) -> bool:
    """Validate Indian 10-character PAN format."""
    if not pan:
        return True
    pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$'
    return bool(re.match(pattern, pan.strip().upper()))

def validate_price(price) -> bool:
    """Ensure price is non-negative number."""
    try:
        val = float(price)
        return val >= 0.0
    except (ValueError, TypeError):
        return False

def validate_stock(stock) -> bool:
    """Ensure stock is non-negative integer."""
    try:
        val = int(stock)
        return val >= 0
    except (ValueError, TypeError):
        return False

def format_currency(amount: float) -> str:
    """Format float amount into INR Indian currency representation."""
    try:
        val = float(amount)
        return f"₹{val:,.2f}"
    except (ValueError, TypeError):
        return "₹0.00"

def format_date(date_str: str, output_fmt: str = "%d %b %Y") -> str:
    """Format ISO date string to readable format."""
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str.split('T')[0], "%Y-%m-%d")
        return dt.strftime(output_fmt)
    except Exception:
        return date_str

def update_streamlit_theme(theme_name: str):
    """Write the Streamlit configuration theme dynamically based on selection."""
    import os
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dot_streamlit_dir = os.path.join(base_dir, ".streamlit")
    os.makedirs(dot_streamlit_dir, exist_ok=True)
    config_path = os.path.join(dot_streamlit_dir, "config.toml")
    
    if theme_name == "Dark":
        content = """[theme]
base = "dark"
primaryColor = "#34d399"
backgroundColor = "#0f172a"
secondaryBackgroundColor = "#1e293b"
textColor = "#f8fafc"
"""
    else:
        content = """[theme]
base = "light"
primaryColor = "#10b981"
backgroundColor = "#f4fbf7"
secondaryBackgroundColor = "#ffffff"
textColor = "#0f172a"
"""
    try:
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(content)
        return True
    except Exception as e:
        print(f"Error writing config: {e}")
        return False
