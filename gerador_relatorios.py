from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

class GeradorRelatorios:
    def gerar_parecer_tecnico(self, municipio, ano, acoes, receitas, pca=[], extras=[]):
        doc = Document()
        
        # --- CABEÇALHO ---
        titulo = doc.add_heading('PARECER TÉCNICO DE CONSULTORIA ORÇAMENTÁRIA', 0)
        titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        p_entidade = doc.add_paragraph()
        p_entidade.add_run(f'Entidade: Prefeitura Municipal de {municipio}\n').bold = True
        p_entidade.add_run(f'Exercício de Referência: {ano}\n')
        p_entidade.add_run('Assunto: Análise de Sincronismo PPA/LOA e Créditos Adicionais')
        p_entidade.alignment = WD_ALIGN_PARAGRAPH.RIGHT

        # --- INTRODUÇÃO ---
        doc.add_heading('1. INTRODUÇÃO', level=1)
        doc.add_paragraph(
            "O presente parecer tem por objetivo analisar a compatibilidade entre o planejamento estratégico "
            "(Plano Plurianual - PPA) e a peça orçamentária anual (LOA), bem como avaliar a legalidade das "
            "alterações orçamentárias ocorridas no período, sob a ótica da Lei de Responsabilidade Fiscal "
            "e das Instruções Normativas do Tribunal de Contas do Estado."
        )

        # --- SEÇÃO 1: PLANEJAMENTO ORIGINAL ---
        doc.add_heading('2. ANÁLISE DO PLANEJAMENTO E FONTES DE RECURSO', level=1)
        doc.add_paragraph(
            "Nesta seção, avaliamos se as dotações fixadas na LOA respeitam as metas estabelecidas no PPA "
            "e se as fontes de recursos vinculadas possuem lastro legal para o objeto proposto."
        )

        for ac in acoes:
            p = doc.add_paragraph(style='List Bullet')
            run_acao = p.add_run(f"Ação: {ac['acao']}")
            run_acao.bold = True
            
            # Detalhamento da Análise Técnica
            p_diag = doc.add_paragraph()
            p_diag.paragraph_format.left_indent = Pt(20)
            run_diag = p_diag.add_run(f"Parecer Técnico: {ac['analise_estrategica']}")
            if "⚠️" in ac['analise_estrategica'] or "❌" in ac['analise_estrategica']:
                run_diag.font.color.rgb = RGBColor(200, 0, 0) # Vermelho para alertas
            
            p_meta = doc.add_paragraph()
            p_meta.paragraph_format.left_indent = Pt(20)
            p_meta.add_run(f"Meta PPA: R$ {ac['meta_ppa_original']:,.2f} | Fixado LOA: R$ {ac['valor_loa_atual']:,.2f}")
            p_meta.add_run(f"\nStatus de Sincronismo: {ac['status']}").italic = True

        # --- SEÇÃO 2: EVENTOS EXTRAORDINÁRIOS (O QUE VOCÊ PEDIU) ---
        if extras:
            doc.add_heading('3. CRÉDITOS ADICIONAIS E EVENTOS EXTRAORDINÁRIOS', level=1)
            doc.add_paragraph(
                "Foram identificadas despesas e receitas que não compunham o planejamento original. "
                "Tais eventos exigem tratamento diferenciado conforme a Lei 4.320/64 e a Constituição Federal."
            )

            for ex in extras:
                p_ex = doc.add_paragraph(style='List Number')
                p_ex.add_run(f"{ex['tipo']}: {ex['descricao']}").bold = True
                
                p_ex_detalhe = doc.add_paragraph()
                p_ex_detalhe.paragraph_format.left_indent = Pt(20)
                p_ex_detalhe.add_run(f"Valor Registrado: R$ {ex['valor']:,.2f}\n")
                p_ex_detalhe.add_run(f"Fundamentação Jurídica: {ex['diagnostico']}")

        # --- CONCLUSÃO ---
        doc.add_heading('4. CONCLUSÃO E RECOMENDAÇÕES', level=1)
        conc = doc.add_paragraph()
        conc.add_run(
            "Diante do exposto, esta consultoria conclui que o município deve observar rigorosamente os "
            "limites de gastos por fonte de recurso, especialmente no que tange ao FUNDEB e recursos da Saúde. "
        )
        
        if extras:
            conc.add_run(
                "\n\nQuanto aos eventos extraordinários registrados, ressalta-se que a abertura de créditos "
                "deve ser precedida de exposição de motivos que comprovem a existência de recursos disponíveis, "
                "seja por excesso de arrecadação ou superávit financeiro, sob pena de descumprimento do "
                "equilíbrio fiscal previsto na LRF."
            )
        
        conc.add_run(
            "\n\nEste é o parecer, salvo melhor juízo."
        )

        # Assinatura
        assinatura = doc.add_paragraph('\n\n__________________________________________\nConsultoria Técnica Especializada')
        assinatura.alignment = WD_ALIGN_PARAGRAPH.CENTER

        nome_doc = f"Parecer_Tecnico_{municipio}_{ano}.docx"
        doc.save(nome_doc)
        return nome_doc