import logging
import re

def clean_price(price_text: str) -> float | None:
    """
    Limpa uma string de preço (ex: ' R$ 1.350,99 ') para um float (ex: 1350.99).
    """
    if not price_text:
        return None
    
    try:
        # 1. Remove "R$", espaços em branco
        price_text = price_text.replace('R$', '').strip()
        
        # 2. Remove o separador de milhar "."
        price_text = price_text.replace('.', '')
        
        # 3. Troca o separador decimal "," por "."
        price_text = price_text.replace(',', '.')
        
        # 4. Converte para float
        return float(price_text)
        
    except Exception as e:
        logging.error(f"Não foi possível limpar o preço '{price_text}': {e}")
        return None