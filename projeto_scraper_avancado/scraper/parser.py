from bs4 import BeautifulSoup
import logging
from scraper.utils import clean_price 

# (Funções _extract_baggage e _extract_segments continuam IGUAIS)
def _extract_baggage(card_soup: BeautifulSoup) -> str:
    baggage_ul = card_soup.find('ul', class_='baggage-info')
    if not baggage_ul:
        return 'N/A'
    items = baggage_ul.find_all('li')
    item_texts = [item.text.strip() for item in items]
    return ', '.join(item_texts)

def _extract_segments(card_soup: BeautifulSoup) -> dict:
    details = {'origem_horario': 'N/A', 'origem_aeroporto': 'N/A',
               'destino_horario': 'N/A', 'destino_aeroporto': 'N/A'}
    segments = card_soup.find_all('div', class_='segment')
    try:
        if len(segments) >= 2:
            details['origem_horario'] = segments[0].find('div', class_='time').text.strip()
            details['origem_aeroporto'] = segments[0].find('div', class_='airport').text.strip()
            details['destino_horario'] = segments[-1].find('div', 'time').text.strip()
            details['destino_aeroporto'] = segments[-1].find('div', 'airport').text.strip()
    except Exception as e:
        logging.warning(f"Não foi possível extrair segmentos: {e}")
    return details
# (Fim das funções iguais)


def parse_flights(html_content: str) -> list[dict]:
    """
    Recebe o conteúdo HTML e extrai uma lista rica de dados dos voos.
    """
    logging.info("Iniciando o parsing avançado do HTML...")
    soup = BeautifulSoup(html_content, 'lxml')
    flights_list = []
    
    cards = soup.find_all('div', class_='flight-card')
    logging.info(f"Encontrados {len(cards)} cards de voo.")
    
    for card in cards:
        try:
            if 'featured' in card.get('class', []):
                logging.info("Ignorando card 'featured' de parceiro.")
                continue

            flight_id = card.get('id', 'N/A')
            airline_tag = card.find('h3', class_='airline')
            airline = airline_tag.text.strip() if airline_tag else 'N/A'
            
            price_tag = card.find('div', class_='price')
            price_raw = price_tag.text.strip() if price_tag else None
            price_clean = clean_price(price_raw) 
            
            segment_details = _extract_segments(card)
            baggage = _extract_baggage(card)
            
            badge_tag = card.find('span', class_='badge')
            badge = badge_tag.text.strip() if badge_tag else 'N/A'
            
            link_tag = card.find('a', class_='details-link')
            link = link_tag['href'] if link_tag else 'N/A'
            tracking_id = link_tag['data-tracking-id'] if link_tag and link_tag.has_attr('data-tracking-id') else 'N/A'

            # ######################################################
            # ###               COMEÇO DA MUDANÇA                ###
            # ######################################################
            
            # Procura a tag <div class="pet-info">
            pet_tag = card.find('div', class_='pet-info')
            # Se a tag existir E contiver o texto "Pet Friendly", marcamos como "Sim"
            aceita_pet = 'Sim' if pet_tag and 'Pet Friendly' in pet_tag.text else 'Não'
            
            # ######################################################
            # ###                 FIM DA MUDANÇA                 ###
            # ######################################################

            flight_data = {
                "id_voo": flight_id,
                "companhia": airline,
                "preco_limpo": price_clean,
                "preco_original": price_raw or 'N/A',
                "bagagem_incluida": baggage,
                "horario_partida": segment_details['origem_horario'],
                "aeroporto_partida": segment_details['origem_aeroporto'],
                "horario_chegada": segment_details['destino_horario'],
                "aeroporto_chegada": segment_details['destino_aeroporto'],
                "selo_oferta": badge,
                "link_detalhes": link,
                "tracking_id": tracking_id,
                "aceita_pet": aceita_pet  # <-- NOVO CAMPO ADICIONADO
            }
            flights_list.append(flight_data)
            
        except Exception as e:
            logging.error(f"Erro ao processar o card {card.get('id', '')}: {e}")
            continue 

    logging.info(f"Parsing concluído. Extraídos {len(flights_list)} voos com sucesso.")
    return flights_list