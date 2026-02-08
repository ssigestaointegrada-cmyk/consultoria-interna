# engine_calculo.py

class EngineConsultoria:
    def validar_fonte_recurso(self, acao, fonte):
        acao_up = acao.upper()
        fonte_up = str(fonte).upper()
        
        # Regra FUNDEB para Obras
        if "FUNDEB" in fonte_up or "26" in fonte_up:
            if any(p in acao_up for p in ["CONSTRUÇÃO", "REFORMA", "AMPLIAÇÃO", "OBRA"]):
                return (
                    "DIAGNÓSTICO: A utilização de recursos do FUNDEB para obras exige o Art. 70 da LDB. "
                    "É necessário garantir que o limite de 70% dos salários esteja atingido."
                )
        
        # Regra Saúde
        if "300" in fonte_up or "SAUDE" in fonte_up:
            if any(p in acao_up for p in ["FESTA", "EVENTO", "SHOW"]):
                return "VEDAÇÃO: Recursos da Saúde não podem financiar eventos (LC 141/2012)."

        return "CONFORMIDADE: Vínculo fonte-ação adequado."

    # --- ESTA É A FUNÇÃO QUE ESTAVA FALTANDO ---
    def validar_pca_loa(self, valor_pca, valor_loa):
        """Verifica se o valor planejado no PCA cabe na dotação da LOA"""
        if valor_pca > valor_loa:
            return "❌ ALERTA PCA: Valor da contratação excede a dotação disponível na LOA."
        return "✅ PCA COMPATÍVEL: Existe saldo orçamentário para esta contratação."

    def analisar_extraordinario(self, tipo_gasto, descricao):
        """Gera parecer jurídico detalhado citando CF, 4320 e LRF"""
        if tipo_gasto == "Emergencial/Extraordinário":
            return (
                f"PARECER TÉCNICO: A despesa '{descricao}' possui natureza urgente. \n"
                f"1. CF/88: Art. 167, § 3º. \n"
                f"2. LEI 4.320/64: Art. 41, inciso III. \n"
                f"3. LRF 101/2000: Sujeita à posterior limitação de empenho."
            )
        if tipo_gasto == "Convênio Novo":
            return (
                f"PARECER TÉCNICO: O ingresso de recursos para '{descricao}' exige Crédito Especial. \n"
                f"1. CF/88: Art. 167, inciso V. \n"
                f"2. LEI 4.320/64: Art. 43, § 1º (Excesso de Arrecadação). \n"
                f"3. LRF 101/2000: Deve integrar o Anexo de Metas Fiscais."
            )
        return "AJUSTE: Evento padrão."

    def processar_ciclo_estrategico(self, acao, valores_ppa, valor_loa_atual, valor_executado, ano_foco, fonte=""):
        meta_ppa_ano = valores_ppa.get(ano_foco, 0)
        alerta_legal = self.validar_fonte_recurso(acao, fonte)
        status = "DÉFICIT" if valor_loa_atual < meta_ppa_ano else "EQUILÍBRIO"
        
        return {
            "acao": acao, "status": status, "meta_ppa_original": meta_ppa_ano,
            "valor_loa_atual": valor_loa_atual, "analise_estrategica": alerta_legal, 
            "fonte_recurso": fonte, "valor_executado": valor_executado
        }