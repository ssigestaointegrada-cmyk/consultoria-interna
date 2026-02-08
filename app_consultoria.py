import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from engine_calculo import EngineConsultoria
from gerador_relatorios import GeradorRelatorios
from gerador_excel import GeradorExcel

st.set_page_config(page_title="Consultoria PPA Estratégica", layout="wide")

# --- INICIALIZAÇÃO DE MEMÓRIA (Session State) ---
for key in ['lista_acoes', 'lista_receitas', 'lista_pca', 'lista_extras']:
    if key not in st.session_state:
        st.session_state[key] = []

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("🏢 Dados da Entidade")
    municipio = st.text_input("Prefeitura Municipal de:", "Cosmópolis")
    ano_foco = st.number_input("Ano de Auditoria", value=2023)
    ano_ini = st.number_input("Início do Ciclo PPA", value=2022)
    anos_ciclo = [ano_ini + i for i in range(4)]
    
    st.markdown("---")
    if st.button("🚨 Resetar Banco de Dados", use_container_width=True):
        st.session_state.clear()
        st.rerun()

st.title(f"📊 Sistema de Consultoria e Auditoria: {municipio}")

# --- DEFINIÇÃO DAS 5 ABAS ---
tabs = st.tabs([
    "🎯 PPA/LOA", 
    "💰 Arrecadação", 
    "⚖️ Equilíbrio Financeiro", 
    "📜 PCA (Lei 14.133)", 
    "🚀 Créditos & Extras"
])

# =========================================================
# TAB 1: PPA / LOA E CRONOGRAMA
# =========================================================
with tabs[0]:
    st.header("🎯 Planejamento Original (PPA vs LOA)")
    with st.expander("➕ Cadastrar Ação Orçamentária", expanded=True):
        c1, c2 = st.columns([3, 1])
        n_acao = c1.text_input("Descrição da Ação/Obra")
        n_fonte = c2.text_input("Fonte de Recurso")
        
        st.write("**Metas do PPA (4 anos)**")
        cols_ppa = st.columns(4)
        v_ppa = {anos_ciclo[i]: cols_ppa[i].number_input(f"PPA {anos_ciclo[i]}", key=f"p{i}") for i in range(4)}
        
        st.write("**Dotação na LOA e Cronograma de Desembolso**")
        v_loa = st.number_input("Valor Total Fixado na LOA (Ano de Análise)", key="l_v")
        
        meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
        crono = {}
        s1 = st.columns(6)
        for i in range(6): crono[meses[i]] = s1[i].number_input(meses[i], key=f"m{i}")
        s2 = st.columns(6)
        for i in range(6, 12): crono[meses[i]] = s2[i-6].number_input(meses[i], key=f"m{i}")

        if st.button("💾 Salvar Planejamento"):
            if n_acao:
                eng = EngineConsultoria()
                res = eng.processar_ciclo_estrategico(n_acao, v_ppa, v_loa, 0, ano_foco, n_fonte)
                res['cronograma'] = crono
                st.session_state.lista_acoes.append(res)
                st.rerun()

    if st.session_state.lista_acoes:
        for i, ac in enumerate(st.session_state.lista_acoes):
            with st.container():
                col_a, col_b, col_c = st.columns([4, 5, 1])
                col_a.markdown(f"**Ação:** {ac['acao']}\n\n**Fonte:** {ac['fonte_recurso']}")
                col_b.info(f"{ac['analise_estrategica']}")
                if col_c.button("🗑️", key=f"del_ac_{i}"):
                    st.session_state.lista_acoes.pop(i)
                    st.rerun()
                st.divider()

# =========================================================
# TAB 2: ARRECADAÇÃO (RECEITAS)
# =========================================================
with tabs[1]:
    st.header("💰 Acompanhamento da Receita")
    with st.expander("📝 Lançar Ficha de Receita"):
        r1, r2, r3 = st.columns([1, 1, 2])
        fi, fo, de = r1.text_input("Ficha"), r2.text_input("Fonte "), r3.text_input("Descrição")
        r4, r5, r6 = st.columns(3)
        me = r4.selectbox("Mês", meses)
        ti = r5.selectbox("Tipo", ["Estimado (LDO)", "Realizado (Recebido)"])
        va = r6.number_input("Valor R$", format="%.2f", key="v_rec")
        if st.button("➕ Registrar Receita"):
            st.session_state.lista_receitas.append({"ficha": fi, "fonte": fo, "descricao": de, "mes": me, "tipo": ti, "valor": va})
            st.rerun()

    if st.session_state.lista_receitas:
        df_rec = pd.DataFrame(st.session_state.lista_receitas)
        df_plot = df_rec.groupby(['mes', 'tipo'])['valor'].sum().reset_index()
        fig = go.Figure()
        for t in df_plot['tipo'].unique():
            df_sub = df_plot[df_plot['tipo'] == t]
            fig.add_trace(go.Scatter(x=df_sub['mes'], y=df_sub['valor'], name=t, mode='lines+markers'))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df_rec, use_container_width=True)

# =========================================================
# TAB 3: EQUILÍBRIO FINANCEIRO (INTEGRADO)
# =========================================================
with tabs[2]:
    st.header("⚖️ Análise de Equilíbrio das Metas Fiscais")
    
    total_loa = sum(a['valor_loa_atual'] for a in st.session_state.lista_acoes)
    total_rec = sum(r['valor'] for r in st.session_state.lista_receitas if r['tipo'] == "Realizado (Recebido)")
    total_extra = sum(e['valor'] for e in st.session_state.lista_extras)

    c1, c2, c3 = st.columns(3)
    c1.metric("Despesa Fixada (LOA)", f"R$ {total_loa:,.2f}")
    c2.metric("Receita Arrecadada", f"R$ {total_rec:,.2f}")
    c3.metric("Créditos Extras", f"R$ {total_extra:,.2f}")

    saldo = total_rec - (total_loa + total_extra)
    if saldo < 0:
        st.error(f"⚠️ Atenção: Déficit Financeiro Identificado de R$ {abs(saldo):,.2f}. Recomenda-se contingenciamento.")
    else:
        st.success(f"✅ Superávit Financeiro de R$ {saldo:,.2f}.")

# =========================================================
# TAB 4: PCA (PLANO DE CONTRATAÇÃO ANUAL)
# =========================================================
with tabs[3]:
    st.header("📜 Plano de Contratação Anual (Lei 14.133/21)")
    if st.session_state.lista_acoes:
        with st.expander("📝 Detalhar Planejamento de Compra", expanded=True):
            df_ref = pd.DataFrame(st.session_state.lista_acoes)
            
            # Ajuste de Nomenclatura
            acao_v = st.selectbox("1. Vincular à Ação Orçamentária (PPA/LOA)", df_ref['acao'].unique())
            
            p1, p2 = st.columns(2)
            # Adicionando o Elemento de Despesa para formar a "Dotação"
            elemento = p1.selectbox("2. Elemento de Despesa", [
                "3.3.90.30 - Material de Consumo",
                "3.3.90.39 - Outros Serviços de Terceiros (PJ)",
                "4.4.90.51 - Obras e Instalações",
                "4.4.90.52 - Equipamentos e Material Permanente"
            ])
            obj_pca = p2.text_input("3. Objeto Específico do Contrato", placeholder="Ex: Aquisição de merenda escolar")
            
            val_pca = st.number_input("4. Valor Estimado para a Contratação (R$)", format="%.2f")
            
            if st.button("➕ Integrar ao PCA"):
                v_loa_ref = df_ref[df_ref['acao'] == acao_v]['valor_loa_atual'].values[0]
                eng = EngineConsultoria()
                alerta_p = eng.validar_pca_loa(val_pca, v_loa_ref)
                
                st.session_state.lista_pca.append({
                    "objeto": obj_pca, 
                    "acao": acao_v, 
                    "elemento": elemento,
                    "valor": val_pca, 
                    "alerta": alerta_p
                })
                st.success("Item integrado ao PCA com sucesso!")
                st.rerun()

# =========================================================
# TAB 5: CRÉDITOS & EXTRAS (DETALHADO)
# =========================================================
with tabs[4]:
    st.header("🚀 Créditos Adicionais e Eventos Extraordinários")
    with st.form("form_extra"):
        desc_ex = st.text_area("Justificativa Detalhada")
        t1, t2, t3 = st.columns(3)
        tipo_ex = t1.selectbox("Natureza", ["Convênio Novo", "Emergencial/Extraordinário"])
        val_ex = t2.number_input("Valor (R$)", format="%.2f")
        orig = t3.selectbox("Origem do Recurso", ["Excesso de Arrecadação", "Superávit Financeiro", "Anulação"])
        if st.form_submit_button("🚨 Registrar Alteração"):
            eng = EngineConsultoria()
            diag = eng.analisar_extraordinario(tipo_ex, desc_ex)
            st.session_state.lista_extras.append({
                "descricao": desc_ex, "tipo": tipo_ex, "valor": val_ex, "diagnostico": diag, "origem": orig
            })
            st.rerun()

    for ex in st.session_state.lista_extras:
        st.warning(f"**{ex['tipo']}**: {ex['descricao']} \n\n {ex['diagnostico']}")

# =========================================================
# EXPORTAÇÃO DE RELATÓRIOS
# =========================================================
st.markdown("---")
if st.button("🚀 GERAR PARECER TÉCNICO E EXCEL ANALÍTICO", use_container_width=True):
    g_ex = GeradorExcel()
    g_wd = GeradorRelatorios()
    p_ex = g_ex.generar_planilha_analitica(municipio, ano_foco, st.session_state.lista_acoes, st.session_state.lista_receitas, st.session_state.lista_pca, st.session_state.lista_extras)
    p_wd = g_wd.gerar_parecer_tecnico(municipio, ano_foco, st.session_state.lista_acoes, st.session_state.lista_receitas, st.session_state.lista_pca, st.session_state.lista_extras)
    
    c_d1, c_d2 = st.columns(2)
    with c_d1: st.download_button("📥 Baixar Excel Detalhado", open(p_ex, "rb"), file_name=p_ex)
    with c_d2: st.download_button("📥 Baixar Parecer Word (Completo)", open(p_wd, "rb"), file_name=p_wd)