import pandas as pd
import logging
import os
import argparse  

from scraper.parser import parse_flights 

# Configura um log básico
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

MOCK_FILE_PATH = os.path.join('data', 'mock_flights.html')
OUTPUT_FILE = 'voos_filtrados.csv'

def load_local_html(path: str) -> str:
    """Carrega o conteúdo de um arquivo HTML local."""
    logging.info(f"Carregando arquivo HTML de {path}...")
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        logging.error(f"Erro: Arquivo não encontrado em {path}")
        return ""
    except Exception as e:
        logging.error(f"Erro ao ler o arquivo: {e}")
        return ""

# ######################################################
# ###               COMEÇO DA MUDANÇA                ###
# ######################################################

def print_resultados_formatados(df: pd.DataFrame):
    """
    Imprime os resultados do DataFrame de forma legível no terminal.
    """
    print("\n--- Resultados do Scraping (FILTRADOS) ---")
    
    if df.empty:
        print("\nNenhum voo encontrado com os filtros aplicados.")
        print("---------------------------------------------")
        return

    print(f"\nTotal de voos encontrados: {len(df)}")
    
    # Define uma largura fixa para os rótulos para alinhamento
    label_width = 20 

    for index, row in df.iterrows():
        print("\n=============================================")
        print(f"Voo ID: {row['id_voo']} ({index + 1} de {len(df)})")
        print("---------------------------------------------")
        
        # f-string com padding: {texto:<largura} alinha à esquerda
        print(f"{'Companhia:':<{label_width}} {row['companhia']}")
        print(f"{'Preco (Original):':<{label_width}} {row['preco_original']}")
        print(f"{'Preco (Numerico):':<{label_width}} {row['preco_limpo']}")
        print(f"{'Status Oferta:':<{label_width}} {row['selo_oferta']}")
        print(f"{'Partida:':<{label_width}} {row['horario_partida']} de {row['aeroporto_partida']}")
        print(f"{'Chegada:':<{label_width}} {row['horario_chegada']} em {row['aeroporto_chegada']}")
        print(f"{'Bagagem Incluida:':<{label_width}} {row['bagagem_incluida']}")
        print(f"{'Aceita Pet:':<{label_width}} {row['aceita_pet']}")
        print(f"{'Link Detalhes:':<{label_width}} {row['link_detalhes']}")
        
    print("=============================================")
    print("--- Fim dos Resultados ---")

# ######################################################
# ###                 FIM DA MUDANÇA                 ###
# ######################################################


def main():
    """Função principal do scraper."""
    
    parser = argparse.ArgumentParser(description="Web Scraper de Voos com Filtros")
    parser.add_argument('--companhia', type=str, help='Filtra por nome da companhia (ex: GOL, Azul)')
    parser.add_argument('--preco_max', type=float, help='Filtra por preço máximo (ex: 800)')
    parser.add_argument('--pets', action='store_true', help='Filtra apenas voos que aceitam pets')
    parser.add_argument('--mais_barato', type=int, nargs='?', const=1, default=None, help='Mostra os N voos mais baratos (padrão: 1)')
    
    args = parser.parse_args() 
    
    logging.info("--- Iniciando Web Scraper (Mock Avançado) ---")
    
    html_content = load_local_html(MOCK_FILE_PATH)
    
    if not html_content:
        logging.critical("Não foi possível carregar o HTML. Encerrando.")
        return

    flights_data = parse_flights(html_content)
    
    if not flights_data:
        logging.warning("Nenhum dado de voo foi extraído.")
        return

    try:
        df = pd.DataFrame(flights_data)
        
        # --- Aplicação dos Filtros (sem mudança) ---
        df_filtrado = df.copy()
        
        if args.companhia:
            logging.info(f"Aplicando filtro: companhia ~= '{args.companhia}'")
            df_filtrado = df_filtrado[df_filtrado['companhia'].str.contains(args.companhia, case=False, na=False)]
        
        if args.preco_max is not None:
            logging.info(f"Aplicando filtro: preco_limpo <= {args.preco_max}")
            df_filtrado = df_filtrado[df_filtrado['preco_limpo'] <= args.preco_max]

        if args.pets:
            logging.info("Aplicando filtro: aceita_pet == 'Sim'")
            df_filtrado = df_filtrado[df_filtrado['aceita_pet'] == 'Sim']
            
        if args.mais_barato is not None:
            logging.info(f"Aplicando filtro: {args.mais_barato} mais barato(s)")
            df_filtrado = df_filtrado.sort_values(by='preco_limpo').head(args.mais_barato)
        
        # --- Salvando o CSV (sem mudança) ---
        logging.info(f"Salvando {len(df_filtrado)} voos em {OUTPUT_FILE}...")
        df_filtrado.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
        logging.info(f"Sucesso! Dados salvos em '{OUTPUT_FILE}'.")
        
        # ######################################################
        # ###               COMEÇO DA MUDANÇA                ###
        # ######################################################
        
        # Removemos o 'print(df_filtrado)' antigo e as opções do pandas
        # pd.set_option('display.max_columns', None)
        # pd.set_option('display.width', 1000)
        # print(df_filtrado)
        
        # Chamamos nossa nova função de impressão bonita
        print_resultados_formatados(df_filtrado)

        # ######################################################
        # ###                 FIM DA MUDANÇA                 ###
        # ######################################################
        
    except Exception as e:
        logging.error(f"Erro ao processar ou salvar dados: {e}")

if __name__ == "__main__":
    main()