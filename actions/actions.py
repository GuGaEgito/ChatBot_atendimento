"""
actions.py – Ações customizadas do Chatbot "Som na Nuvem"

Esta action busca soluções na base de conhecimento local e retorna
instruções ao usuário. Caso o problema seja complexo, oferece
encaminhamento para atendente humano.
"""

from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import re

# ─────────────────────────────────────────────────────────────────────────────
# BASE DE DADOS DE SUPORTE
# Estrutura: lista de dicts com palavras-chave, resposta e flag complexo
# ─────────────────────────────────────────────────────────────────────────────
BASE_DE_CONHECIMENTO = [
    {
        "keywords": ["login", "senha", "acesso", "entrar", "conta", "bloqueada", "esqueci"],
        "categoria": "Acesso à Conta",
        "solucao": (
            "🔐 **Problemas de acesso à conta — Passo a passo:**\n\n"
            "1️⃣ Acesse: https://somnaNuvem.com.br/login\n"
            "2️⃣ Clique em **'Esqueci minha senha'**\n"
            "3️⃣ Informe o e-mail cadastrado e siga as instruções enviadas\n"
            "4️⃣ Verifique também a pasta **Spam/Lixo Eletrônico**\n\n"
            "⚠️ Se sua conta estiver bloqueada por segurança, aguarde **30 minutos** e tente novamente.\n"
            "📖 Artigo completo: https://ajuda.somnaNuvem.com.br/acesso"
        ),
        "complexo": False,
    },
    {
        "keywords": ["aplicativo", "app", "trava", "abre", "fecha", "erro", "funciona", "instalar"],
        "categoria": "Problemas no Aplicativo",
        "solucao": (
            "📱 **Problemas com o aplicativo — Soluções:**\n\n"
            "1️⃣ **Force o encerramento** do app e reabra\n"
            "2️⃣ **Limpe o cache:** Configurações → Apps → Som na Nuvem → Limpar Cache\n"
            "3️⃣ **Atualize o aplicativo** na App Store / Google Play\n"
            "4️⃣ **Reinicie o dispositivo** e abra o app novamente\n"
            "5️⃣ Se persistir, **desinstale e reinstale** o aplicativo\n\n"
            "📖 Artigo completo: https://ajuda.somnaNuvem.com.br/app-problemas"
        ),
        "complexo": False,
    },
    {
        "keywords": ["música", "áudio", "som", "qualidade", "carrega", "reproduz", "toca", "trava", "offline", "baixar"],
        "categoria": "Reprodução e Áudio",
        "solucao": (
            "🎵 **Problemas de reprodução/áudio — Soluções:**\n\n"
            "1️⃣ Verifique sua **conexão com a internet** (mínimo: 1 Mbps para streaming)\n"
            "2️⃣ Ajuste a **qualidade do áudio**: Menu → Configurações → Qualidade\n"
            "3️⃣ Para **modo offline**: certifique-se de que as músicas foram baixadas no plano pago\n"
            "4️⃣ **Desative e reative** os downloads offline\n"
            "5️⃣ Limpe o cache do aplicativo\n\n"
            "📖 Artigo: https://ajuda.somnaNuvem.com.br/reproducao"
        ),
        "complexo": False,
    },
    {
        "keywords": ["plano", "mudar", "trocar", "upgrade", "downgrade", "assinatura", "cancelar", "cancelamento"],
        "categoria": "Gerenciamento de Plano",
        "solucao": (
            "💳 **Gerenciamento de plano — Como fazer:**\n\n"
            "🔄 **Para mudar de plano:**\n"
            "   Acesse → somnaNuvem.com.br/meu-plano → Alterar Plano\n\n"
            "❌ **Para cancelar:**\n"
            "   Acesse → somnaNuvem.com.br/meu-plano → Cancelar Assinatura\n"
            "   ⚠️ O cancelamento é efetivo no fim do período pago.\n\n"
            "📋 **Planos disponíveis:**\n"
            "   • Free | Individual R$19,90 | Família R$29,90 | Estudante R$9,90\n\n"
            "📖 Artigo: https://ajuda.somnaNuvem.com.br/planos"
        ),
        "complexo": False,
    },
    {
        "keywords": ["cobrança", "cobrado", "pagamento", "cartão", "fatura", "débito", "recusado", "indevida", "errada", "reembolso"],
        "categoria": "Cobrança e Pagamento",
        "solucao": (
            "💰 **Problemas de cobrança — O que verificar:**\n\n"
            "1️⃣ Confira o **extrato do cartão**: cobranças aparecem como *'SOM NA NUVEM'*\n"
            "2️⃣ Verifique se o **cartão está válido** e com limite disponível\n"
            "3️⃣ Acesse **somnaNuvem.com.br/meu-plano** para ver o histórico de pagamentos\n\n"
            "⚠️ Para **contestação de cobranças** ou **reembolsos**, é necessário falar com nossa equipe financeira.\n"
            "Posso te encaminhar para um atendente especializado agora?"
        ),
        "complexo": True,
    },
]

# Problema genérico (fallback)
SOLUCAO_GENERICA = (
    "🔍 **Não encontrei uma solução específica para o seu problema.**\n\n"
    "Mas aqui estão os recursos de ajuda disponíveis:\n"
    "📖 Central de Ajuda: https://ajuda.somnaNuvem.com.br\n"
    "📧 E-mail: suporte@somnaNuvem.com.br\n"
    "📞 Telefone: 0800 123 4567 (24h)\n\n"
    "Gostaria que eu te encaminhasse para um atendente humano?"
)


def identificar_categoria(texto_problema: str):
    """
    Percorre a base de conhecimento e retorna o item mais relevante
    com base na quantidade de palavras-chave encontradas no texto.
    """
    if not texto_problema:
        return None

    texto = texto_problema.lower()
    melhor_match = None
    maior_score = 0

    for item in BASE_DE_CONHECIMENTO:
        score = sum(1 for kw in item["keywords"] if kw in texto)
        if score > maior_score:
            maior_score = score
            melhor_match = item

    return melhor_match if maior_score > 0 else None


# ─────────────────────────────────────────────────────────────────────────────
# ACTION PRINCIPAL
# ─────────────────────────────────────────────────────────────────────────────
class ActionFornezerSuportte(Action):

    def name(self) -> Text:
        return "action_fornecer_suporte"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        # 1. Captura o slot 'problema' (preenchido pela entidade extraída)
        problema = tracker.get_slot("problema")

        # 2. Tenta também usar a última mensagem como fallback
        if not problema:
            problema = tracker.latest_message.get("text", "")

        # 3. Busca solução na base de conhecimento
        resultado = identificar_categoria(problema)

        if resultado:
            # Envia a solução encontrada
            dispatcher.utter_message(
                text=(
                    f"📂 **Categoria identificada:** {resultado['categoria']}\n\n"
                    f"{resultado['solucao']}"
                )
            )

            # Se o problema é complexo, pergunta sobre encaminhamento
            if resultado["complexo"]:
                dispatcher.utter_message(
                    text="Deseja ser encaminhado para um **atendente humano** especializado? (sim/não)"
                )
        else:
            # Nenhuma categoria identificada → resposta genérica
            dispatcher.utter_message(text=SOLUCAO_GENERICA)

        # 4. Retorna o slot atualizado
        return [SlotSet("problema", problema)]
