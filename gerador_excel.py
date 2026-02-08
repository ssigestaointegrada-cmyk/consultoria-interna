import pandas as pd

class GeradorExcel:
    def generar_planilha_analitica(self, municipio, ano, acoes, receitas, pca=[], extras=[]):
        nome_arquivo = f"Relatorio_Consolidado_{municipio}_{ano}.xlsx"
        
        # Preparação dos dados de Ações com Cronograma
        dados_acoes = []
        for ac in acoes:
            item = {
                "Ação Orçamentária": ac['acao'],
                "Fonte de Recurso": ac['fonte_recurso'],
                "Status Sincronismo": ac['status'],
                "Meta PPA (Ano)": ac['meta_ppa_original'],
                "Fixado na LOA": ac['valor_loa_atual'],
                "Diagnóstico Técnico": ac['analise_estrategica']
            }
            # Adiciona os meses do cronograma se existirem
            if 'cronograma' in ac:
                item.update(ac['cronograma'])
            dados_acoes.append(item)

        # Geração do arquivo Excel com múltiplas abas
        with pd.ExcelWriter(nome_arquivo, engine='xlsxwriter') as writer:
            
            # Aba 1: Planejamento e Cronograma
            if dados_acoes:
                df_acoes = pd.DataFrame(dados_acoes)
                df_acoes.to_excel(writer, sheet_name='Planejamento_LOA_PPA', index=False)
            
            # Aba 2: Arrecadação
            if receitas:
                df_receitas = pd.DataFrame(receitas)
                df_receitas.to_excel(writer, sheet_name='Receitas_Arrecadacao', index=False)
            
            # Aba 3: PCA (Lei 14.133) - Agora com Elemento de Despesa
            if pca:
                df_pca = pd.DataFrame(pca)
                # Renomeando para colunas mais profissionais no Excel
                df_pca.columns = ["Objeto do Contrato", "Ação Vinculada", "Elemento de Despesa", "Valor Estimado", "Validação Orçamentária"]
                df_pca.to_excel(writer, sheet_name='PCA_Lei_14133', index=False)
                
            # Aba 4: Créditos Adicionais e Extras
            if extras:
                df_extras = pd.DataFrame(extras)
                # Selecionando colunas relevantes
                df_extras = df_extras[["tipo", "descricao", "valor", "origem", "diagnostico"]]
                df_extras.columns = ["Natureza", "Justificativa/Evento", "Valor (R$)", "Origem do Recurso", "Parecer Jurídico"]
                df_extras.to_excel(writer, sheet_name='Creditos_e_Extras', index=False)
                
            # --- FORMATAÇÃO ESTÉTICA ---
            workbook = writer.book
            header_format = workbook.add_format({'bold': True, 'bg_color': '#D7E4BC', 'border': 1})
            
            for sheetname in writer.sheets:
                worksheet = writer.sheets[sheetname]
                # Ajusta largura das colunas para os textos não ficarem cortados
                worksheet.set_column('A:A', 35) # Colunas de nomes/descrições
                worksheet.set_column('B:Z', 20) # Outras colunas
                
        return nome_arquivo