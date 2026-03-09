# 🎵 Som na Nuvem – Chatbot de Suporte
> Chatbot desenvolvido com **Rasa 3.x** para suporte automatizado aos assinantes da plataforma de streaming de música "Som na Nuvem".

---

## 📁 Estrutura do Projeto

```
som_na_nuvem/
│
├── data/
│   ├── nlu.yml          # Exemplos de treinamento NLU (intents + entities)
│   ├── stories.yml      # Histórias de conversação (fluxos)
│   └── rules.yml        # Regras determinísticas
│
├── actions/
│   └── actions.py       # Action customizada + base de conhecimento
│
├── domain.yml           # Intents, entities, slots, respostas e actions
├── config.yml           # Pipeline NLU e políticas de diálogo
├── endpoints.yml        # Endpoint do servidor de actions
├── credentials.yml      # Credenciais de canais (REST, Telegram...)
└── README.md
```

---

## ⚙️ Pré-requisitos

- Python 3.8 – 3.10
- Anaconda / Miniconda

---

## 🚀 Instalação (Anaconda)

```bash
# 1. Criar e ativar ambiente conda
conda create -n rasa_env python=3.9 -y
conda activate rasa_env

# 2. Instalar Rasa
pip install rasa

# 3. Instalar dependências das actions
pip install rasa-sdk
```

---

## 🏋️ Treinamento do Modelo

```bash
# Dentro da pasta do projeto:
cd som_na_nuvem

rasa train
```
> O modelo treinado será salvo em `models/`

---

## ▶️ Executando o Chatbot

### Terminal 1 – Servidor de Actions
```bash
conda activate rasa_env
cd som_na_nuvem
rasa run actions
```

### Terminal 2 – Chatbot (modo interativo no terminal)
```bash
conda activate rasa_env
cd som_na_nuvem
rasa shell
```

---

## 🧪 Testando via API REST

### Iniciar servidor REST
```bash
rasa run --enable-api --cors "*"
```

### Enviar mensagem (curl)
```bash
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "usuario1", "message": "não consigo acessar minha conta"}'
```

---

## 💬 Exemplos de Conversa

| Usuário | Bot |
|---|---|
| "Oi" | Apresentação + menu de opções |
| "Não consigo fazer login" | Passo a passo para recuperação de acesso |
| "O app está travando" | Soluções para problemas no aplicativo |
| "Fui cobrado indevidamente" | Orientações + oferta de atendente humano |
| "Quero conhecer os planos" | Tabela de planos e preços |
| "Falar com atendente" | Encaminhamento + protocolo de atendimento |

---

## 🧩 Componentes Principais

### Entity: `problema`
Extrai o tipo de problema descrito pelo usuário.
```
"não consigo [acessar minha conta](problema)"
```

### Slot: `problema`
Armazena o problema identificado durante toda a conversa.
```yaml
problema:
  type: text
  mappings:
    - type: from_entity
      entity: problema
```

### Action: `action_fornecer_suporte`
- Lê o slot `problema`
- Busca na base de conhecimento interna
- Retorna solução categorizada
- Oferece atendente humano para casos complexos

---

## 📊 Intents Disponíveis

| Intent | Descrição |
|---|---|
| `cumprimentar` | Saudações iniciais |
| `despedir` | Encerramento da conversa |
| `relatar_problema` | Descrição de um problema |
| `solicitar_planos` | Consulta de planos e preços |
| `falar_com_atendente` | Solicitar atendente humano |
| `confirmar` | Confirmação (sim/ok) |
| `negar` | Negação (não/deixa) |

---

## 🔧 Personalização

Para adicionar novos problemas à base de dados, edite `actions/actions.py`:
```python
BASE_DE_CONHECIMENTO.append({
    "keywords": ["palavra1", "palavra2"],
    "categoria": "Nome da Categoria",
    "solucao": "Texto da solução...",
    "complexo": False,  # True = oferece atendente humano
})
```

---

## 📞 Canais de Suporte Real (configurados no chatbot)
- 🌐 Site: somnaNuvem.com.br
- 📧 E-mail: suporte@somnaNuvem.com.br  
- 📞 Telefone: 0800 123 4567 (24h)
