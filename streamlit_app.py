import streamlit as st
import json
import os
from datetime import datetime
import random

# =========================================================
# CONFIGURAÇÃO DB LOCAL
# =========================================================
DB_ABRABA = "db_abraba_integrado.json"

def carregar_db():
    if os.path.exists(DB_ABRABA):
        with open(DB_ABRABA, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"operacoes": [], "testes_pir": []}

def salvar_db(dados):
    with open(DB_ABRABA, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

# =========================================================
# NÚCLEO: FORMA INVERSA & PROTOCOLO ABRABA v2.2
# =========================================================
def identificar_firma(dados_atuais, historico):
    nome_at = dados_atuais["nome"].strip().lower()
    nasc_at = dados_atuais["nascimento"].strip()

    for reg in historico:
        fortes = ["id_sistema", "cpf", "nif", "passaporte"]
        for f in fortes:
            val_reg = str(reg.get(f, "")).strip()
            val_at = str(dados_atuais[f]).strip()
            if val_at and val_at == val_reg:
                return True, f.upper()

        if nome_at == reg.get("nome", "").strip().lower() and nasc_at == reg.get("nascimento", "").strip():
            pontos = 0
            check = ["cep", "cidade", "estado", "pais", "nacionalidade", "naturalidade", "endereco"]
            for c in check:
                val_c_reg = str(reg.get(c, "")).strip().lower()
                val_c_at = str(dados_atuais[c]).strip().lower()
                if val_c_at and val_c_at == val_c_reg:
                    pontos += 1
            if pontos >= 2:
                return True, "CRUZAMENTO IDENTIDADE"
    return False, None

# =========================================================
# INTERFACE UNIFICADA
# =========================================================
st.set_page_config(page_title="ABRABA v2.2 | Cadastro + PIR + Histórico", layout="wide")

st.sidebar.title("📚 Central do Cliente")
with st.sidebar.expander("📖 MANUAL: Firma Inversa", expanded=False):
    st.write("""
    **Protocolo de Acesso:**
    1. **Firma:** Seus dados criam uma assinatura única.
    2. **Benefício Free:** Uso único vitalício.
    3. **Plano Pago:** Liberação ilimitada mediante cruzamento e novo pagamento.
    4. **Segurança:** O sistema detecta e ignora Funções REPETIDAS.
    """)
    st.download_button(
        "📥 Baixar PDF do Protocolo",
        "Manual ABRABA: Protocolo Firma Inversa v2.2",
        file_name="manual_abraba.txt"
    )

if "db" not in st.session_state:
    st.session_state.db = carregar_db()

# =========================================================
# CABEÇALHO
# =========================================================
st.title("⚙️ ABRABA v2.2 — Cadastro, Liberação, PIR e Histórico")

# =========================================================
# FORMULÁRIO ÚNICO: Cadastro + PIR
# =========================================================
st.subheader("👤 Cadastro + PIR Integrado")
c1, c2, c3 = st.columns(3)
with c1:
    nome = st.text_input("Nome e Sobrenome")
    nascimento = st.text_input("Data de Nascimento")
    id_sistema = st.text_input("ID SYSTEMA ABRABA")
    pagamento = st.number_input("💰 Valor de Pagamento", min_value=0.0)
with c2:
    cpf = st.text_input("CPF")
    nif = st.text_input("NIF")
    passaporte = st.text_input("Passaporte")
    nacionalidade = st.text_input("Nacionalidade")
with c3:
    cep = st.text_input("CEP")
    cidade = st.text_input("Cidade")
    estado = st.text_input("Estado")
    pais = st.text_input("País")
    nicho = st.selectbox("Nicho do Vídeo:", ["Cães", "Gatos", "Futebol", "Dino", "Humor"])
    titulo = st.text_input("Título do Vídeo")

# =========================================================
# BOTÃO ÚNICO: Executa Firma + PIR
# =========================================================
if st.button("⚡ Executar Firma + PIR"):
    if not nome or not nascimento:
        st.warning("⚠️ Nome e Nascimento são essenciais para a Firma.")
    else:
        dados_atuais = {
            "nome": nome, "nascimento": nascimento, "id_sistema": id_sistema,
            "cpf": cpf, "nif": nif, "passaporte": passaporte, "cep": cep,
            "cidade": cidade, "estado": estado, "pais": pais, "nacionalidade": nacionalidade,
            "pagamento": pagamento, "naturalidade": "", "endereco": "",
            "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        }

        identificado, motivo = identificar_firma(dados_atuais, st.session_state.db["operacoes"])

        # ----------------- Firma -----------------
        if identificado:
            if pagamento == 0:
                st.error(f"🚫 BLOQUEIO: Firma {motivo} já agraciada com benefício gratuito.")
            else:
                st.session_state.db["operacoes"].append(dados_atuais)
                salvar_db(st.session_state.db)
                st.success(f"✅ LIBERADO: Firma {motivo} confirmada via pagamento recorrente.")
        else:
            status = "LIBERADO" if pagamento > 0 else "LIBERADO_FREE"
            st.session_state.db["operacoes"].append(dados_atuais)
            salvar_db(st.session_state.db)
            st.success(f"✅ SUCESSO: {status}. Identidade registrada.")

        # ----------------- PIR -----------------
        views = random.randint(150, 2500)
        teste = {
            "data": datetime.now().strftime("%d/%m/%Y"),
            "nicho": nicho,
            "titulo": titulo,
            "views": views
        }
        st.session_state.db["testes_pir"].append(teste)
        salvar_db(st.session_state.db)
        st.metric("Views Simuladas", f"{views} PIR")

# =========================================================
# HISTÓRICO VISUALIZÁVEL
# =========================================================
st.subheader("📜 Histórico de Operações e PIR")
st.write("Últimas 10 Operações Registradas:")
st.dataframe(st.session_state.db["operacoes"][-10:])
st.write("Últimos 10 Testes PIR:")
st.dataframe(st.session_state.db["testes_pir"][-10:])

st.divider()
st.caption("🛡️ ABRABA v2.2 | Firma + PIR Integrado | Proteção Contra Espaços e Burlas")
