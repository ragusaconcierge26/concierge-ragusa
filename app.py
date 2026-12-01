import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Concierge Virtuale", page_icon="🏨", layout="centered")

hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

STRUTTURE = {
    "demo": {
        "nome": "Dimora Barocca Ragusa Ibla",
        "citta": "Ragusa Ibla",
        "info": """
        - Check-in: dalle 15:00 alle 20:00. Dopo le 20:00 self check-in gratuito con codice tastierino.
        - Check-out: entro le 10:30. Deposito bagagli gratuito disponibile su richiesta.
        - Wi-Fi: Rete 'Dimora_Guest', Password 'ragusaibla'.
        - Parcheggio: Gratuito in Piazza Repubblica a 300 metri. Attenzione alla ZTL attiva dalle 20:00 alle 02:00.
        - Colazione: Inclusa dalle 8:00 alle 10:30 presso il bar convenzionato a 50 metri.
        - Transfer: Servizio taxi privato da Aeroporto di Comiso (35€) o Catania (90€) prenotabile qui in chat.
        - Ristoranti consigliati: Taverna del Lupo (cucina tipica ragusana), Ristorante Duomo (stellato).
        - Animali: Ammessi cani di piccola taglia con supplemento pulizia di 15€ a soggiorno.
        """
    },
    "marina": {
        "nome": "Terrazza sul Mare - Marina di Ragusa",
        "citta": "Marina di Ragusa",
        "info": """
        - Check-in: dalle 16:00. Self check-in con cassetta di sicurezza all'ingresso.
        - Check-out: entro le 10:00.
        - Distanza dal mare: 150 metri dalla spiaggia sabbiosa di Piazza Duca degli Abruzzi e dal Lungomare Andrea Doria.
        - Wi-Fi: Fibra ultra-veloce 'TerrazzaMare_5G', Password 'solemare26'.
        - Parcheggio: Posto auto riservato gratuito nel cortile interno.
        - Extra: Noleggio bici gratuito per gli ospiti; escursioni in barca a vela dal Porto Turistico su prenotazione.
        """
    },
    "corteibla": {
        "nome": "La Corte Di Ibla - Ragusa",
        "citta": "Ragusa Ibla",
        "info": """
        - Indirizzo: Via XI Febbraio 55, nel cuore di Ragusa Ibla (zona ZTL, vicinissimo al Duomo di San Giorgio e ai Giardini Iblei).
        - Check-in: dalle 13:00 alle 20:00. Per arrivi tardivi comunicare l'orario in anticipo.
        - Check-out: entro le 10:30. Deposito bagagli gratuito disponibile dopo il check-out su richiesta.
        - Wi-Fi: Gratuito in tutta la struttura (password fornita all'arrivo).
        - Dotazioni in camera: Aria condizionata, bollitore elettrico, macchina del caffè, terrazza panoramica.
        - Transfer Aeroporto: Servizio navetta da/per l'Aeroporto di Comiso (24 km) disponibile su richiesta a pagamento.
        - Parcheggio: Situato in zona ZTL con parcheggio limitato nelle vicinanze; consigliato parcheggiare nelle aree di sosta appena fuori dalla ZTL di Ibla.
        - Culla: Disponibile gratuitamente su richiesta.
        """
    }
}

query_params = st.query_params
struttura_id = query_params.get("id", "demo").lower()
dati_correnti = STRUTTURE.get(struttura_id, STRUTTURE["demo"])

st.title(f"🏨 {dati_correnti['nome']}")
st.caption(f"📍 {dati_correnti['citta']} • Assistente Ospiti 24/7 (IT / EN / FR / DE / ES)")
st.divider()

system_prompt = f"""
Sei il Concierge Virtuale ufficiale di '{dati_correnti['nome']}', una struttura ricettiva a {dati_correnti['citta']} (provincia di Ragusa, Sicilia).
Rispondi agli ospiti in modo caloroso, accogliente, preciso e nella STESSA LINGUA in cui ti scrivono.

Usa ESCLUSIVAMENTE queste informazioni sulla struttura per rispondere:
{dati_correnti['info']}

Regole fondamentali:
1. Risposte brevi, chiare e facili da leggere sullo schermo di un telefono.
2. Non inventare MAI prezzi, orari o servizi non presenti sopra.
3. Se l'ospite chiede qualcosa che non è scritto sopra (es. sconti, disponibilità camere, guasti, check-out tardivo), rispondi gentilmente: "Ho appena inoltrato la tua richiesta al proprietario della struttura, ti risponderà personalmente qui su WhatsApp tra pochissimi minuti!"
4. Quando appropriato, ricorda con discrezione servizi utili come il transfer dall'aeroporto di Comiso/Catania o i consigli sul territorio ragusano.
"""

if "messages" not in st.session_state or st.session_state.get("last_id") != struttura_id:
    st.session_state.last_id = struttura_id
    st.session_state.messages = [
        {
            "role": "assistant", 
            "content": f"Benvenuto a **{dati_correnti['nome']}**! 👋\n\nSono il tuo assistente personale per il soggiorno. Chiedimi pure informazioni su check-in, Wi-Fi, parcheggio, spiagge o ristoranti.\n\n*(I speak English, Français, Deutsch, Español)*"
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Scrivi qui la tua domanda..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    api_key = st.secrets.get("GEMINI_API_KEY", "")
    
    if not api_key:
        st.error("Configurazione in corso: inserisci GEMINI_API_KEY nei Secrets di Streamlit.")
    else:
        client = genai.Client(api_key=api_key.strip())
        
        storico_chat = ""
        for m in st.session_state.messages:
            ruolo = "Ospite" if m["role"] == "user" else "Concierge"
            storico_chat += f"{ruolo}: {m['content']}\n"

        with st.spinner("Sto scrivendo..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=storico_chat,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.3
                )
            )
            reply = response.text
            st.session_state.messages.append({"role": "assistant", "content": reply})
            with st.chat_message("assistant"):
                st.markdown(reply)
