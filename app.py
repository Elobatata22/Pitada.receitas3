import streamlit as st
import json
import os

st.set_page_config(page_title="Pitada de receitas", page_icon="🥘", layout="centered")

ARQUIVO_RECEITAS = "receitas.json"
ARQUIVO_INGREDIENTES = "ingredientes.json"


def limpar_ingrediente(texto):
    palavra = texto.strip().lower()
    if palavra.endswith("s") and len(palavra) > 3:
        palavra = palavra[:-1] 
    return palavra

def carregar_json(caminho, padrao):
    if not os.path.exists(caminho):
        salvar_json(caminho, padrao)
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_json(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)


receitas = carregar_json(ARQUIVO_RECEITAS, [
    {
        "titulo": "Omelete Rápido",
        "tempo": "10 min",
        "ingredientes_base": ["ovo", "manteiga", "sal"],
        "lista_detalhada": ["2 ovos", "1 colher de manteiga", "Sal a gosto"],
        "preparo": "Bata os ovos com o sal e frite na manteiga."
    }
])


ingredientes_cadastrados = carregar_json(ARQUIVO_INGREDIENTES, ["ovo", "manteiga", "sal", "banana", "leite", "aveia"])


with st.sidebar:
    st.header(" Faltou algum ingrediente?")
    novo_ing_avulso = st.text_input("Nome do ingrediente:", placeholder="Ex: Queijo mussarela")
    if st.button("Adicionar à lista"):
        ing_limpo = limpar_ingrediente(novo_ing_avulso)
        if ing_limpo and ing_limpo not in ingredientes_cadastrados:
            ingredientes_cadastrados.append(ing_limpo)
            ingredientes_cadastrados.sort()
            salvar_json(ARQUIVO_INGREDIENTES, ingredientes_cadastrados)
            st.success(f"'{ing_limpo}' adicionado!")
            st.rerun()
        elif ing_limpo in ingredientes_cadastrados:
            st.warning("Esse ingrediente já existe na lista!")

st.title("Pitada: o que você tem na despensa?")
aba_busca, aba_enviar = st.tabs(["🔍", "➕"])


with aba_busca:
    escolhidos = st.multiselect("Selecione seus ingredientes:", options=sorted(ingredientes_cadastrados))
    
    if escolhidos:
        resultados = []
        for r in receitas:
            tem = [i for i in r["ingredientes_base"] if i in escolhidos]
            faltam = [i for i in r["ingredientes_base"] if i not in escolhidos]
            if tem:
                pct = int((len(tem) / len(r["ingredientes_base"])) * 100)
                resultados.append((pct, r, tem, faltam))

        resultados.sort(key=lambda x: x, reverse=True)

        for pct, r, tem, faltam in resultados:
            cor = "🟢" if pct == 100 else "🟡"
            with st.expander(f"{cor} {r['titulo']} ({pct}% compatível) • ⏱️ {r['tempo']}"):
                st.write(f"**Você já tem:** {', '.join(tem)}")
                if faltam:
                    st.error(f"**Poxa, você não tem:** {', '.join(faltam)}")
                st.markdown("**Ingredientes:**")
                for item in r["lista_detalhada"]:
                    st.write(f"- {item}")
                st.markdown(f"**Preparo:** {r['preparo']}")

with aba_enviar:
    with st.form("nova_receita", clear_on_submit=True):
        titulo = st.text_input("Nome do prato*")
        tempo = st.text_input("Tempo de preparo", placeholder="Ex: 15 min")
        ings_selecionados = st.multiselect("Escolha os ingredientes:", options=sorted(ingredientes_cadastrados))
        ings_novos = st.text_input("Ou digite novos ingredientes (separados por vírgula):")
        detalhes = st.text_area("Quantidades (um por linha)*:")
        preparo = st.text_area("Modo de preparo*:")
        
        if st.form_submit_button("Publicar Receita"):
            if titulo and detalhes and preparo:
                base_final = list(ings_selecionados)
                if ings_novos:
                    novos_limpos = [limpar_ingrediente(x) for x in ings_novos.split(",") if x.strip()]
                    base_final.extend(novos_limpos)
             
                    for item in novos_limpos:
                        if item not in ingredientes_cadastrados:
                            ingredientes_cadastrados.append(item)
                    salvar_json(ARQUIVO_INGREDIENTES, sorted(ingredientes_cadastrados))

                receitas.append({
                    "titulo": titulo,
                    "tempo": tempo if tempo else "Não informado",
                    "ingredientes_base": list(set(base_final)),
                    "lista_detalhada": [l.strip() for l in detalhes.split("\n") if l.strip()],
                    "preparo": preparo
                })
                salvar_json(ARQUIVO_RECEITAS, receitas)
                st.success("Receita e ingredientes salvos com sucesso!")
                st.rerun()

