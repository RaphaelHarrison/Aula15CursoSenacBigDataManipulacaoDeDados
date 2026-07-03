# import pandas as pd 
import polars as pl  
import matplotlib.pyplot as plt
import numpy as np
import os
from datetime import datetime

pl.Config.set_fmt_float("full")

ENDERECO_DADOS = r'./../Dados_Auxilio_Emergencial_Teste/'

# Criando Arquivo Parquet
try:
    print('Obtendo os dados')
    inicio = datetime.now()

    # Lista p/ guardar cada arquivo que termina com csv
    # Esta lista que utilizaremos
    lista_arquivos = []

    df_auxilio_emergencial = None

    # listar os nomes dos arquivos da pasta dados
    lista_dir_arquivos = os.listdir(ENDERECO_DADOS)

    # Verifica, se todos são CSVs
    for arquivo in lista_dir_arquivos:
        if arquivo.endswith('.csv'):
            lista_arquivos.append(arquivo)

    print(lista_arquivos)

    # Leitura dos Arquivos
    for arquivo in lista_arquivos:
        df = pl.read_csv(ENDERECO_DADOS + arquivo, separator=';',  encoding='iso-8859-1')
        print(df.head())

        # Concatenar (Juntar os DataFrames)
        if df_auxilio_emergencial is None:
            df_auxilio_emergencial = df
        else:
            df_auxilio_emergencial = pl.concat([df_auxilio_emergencial, df])  # Polars

        del df
        
        print(f'\nArquivo {arquivo} processado com sucesso!')
        print(df_auxilio_emergencial.shape)

    
    df_auxilio_emergencial = df_auxilio_emergencial.with_columns(
        pl.col('VALOR BENEFÍCIO').str.replace(',', '.').cast(pl.Float64)
    )

    # Salvando em arquivo Parquet
    print('\nIniciando a Gravação do Arquivo Parquet...')
    df_auxilio_emergencial.write_parquet(ENDERECO_DADOS + 'auxilio_emergencial.parquet')

    print('\nArquivo Parquet Salvo com sucesso...')
    final = datetime.now()
    print(f'\nTotal do tempo gasto {final - inicio}')

except Exception as e:
    print(f'Erro ao obter os dados {e}')
    
# Lendo Arquvio Parquet Gerado
try:
    print('Lendo arquivo Parquet')
    inicio = datetime.now()

    # Leitura Preguiçosa
    df_plano_execucao = (
        pl.scan_parquet(ENDERECO_DADOS + 'auxilio_emergencial.parquet') # dados
            # Delimitar as Séries 
            .select(["NOME MUNICÍPIO", "VALOR BENEFÍCIO"])
            
            # --- Técnica
            .with_columns([
                # Cria uma Tabela de números, substituindo os nomes das cidades
                pl.col("NOME MUNICÍPIO").cast(pl.Categorical)
            ])
            
            # Agrupar
            .group_by("NOME MUNICÍPIO")
            
            # Soma
            .agg(pl.col("VALOR BENEFÍCIO").sum())
            
            # Ordenar
            .sort("VALOR BENEFÍCIO", descending=True)
    )  
    
    # print("\nPlano de Execução")
    # print(df_plano_execucao)

    df_bolsa_familia = df_plano_execucao.collect()
    print(df_bolsa_familia.head(10))
    # print(df_bolsa_familia.columns) # Mostra os nomes das séries
    
    final = datetime.now()
    print(f"Tempo de execução {final - inicio}")
    
except Exception as e:
    print(f'Erro ao ler arquivo parquert {e}')
