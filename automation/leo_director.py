#!/usr/bin/env python3
"""Regista video Leo (Clickfix): rotazione pack, anti-ripetizione musica, DRY_RUN.

DRY_RUN=true  (default): non chiama Flow, non genera video, non pubblica, NON salva lo stato.
                         Simula N cicli (DRY_RUN_CYCLES, default 3) stampando solo nei log.
DRY_RUN=false: un solo ciclo; prepara il brief (system prompt compilato) e aggiorna state.json.
               Flow va chiamato al massimo UNA volta per esecuzione, senza retry (guard in flow_call_once).
"""
import json, os, sys, copy

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_POOL = {  # generi adattati al sistema audio attuale (music.py genera la base; il genere guida il tono)
    "store_brand": ["lo-fi tecnico rilassato", "pop acustico solare", "funky leggero"],
    "street_rescue": ["urban pop ritmato", "jazz swing cittadino", "indie energico"],
    "dog_client": ["ukulele giocoso", "commedia pizzicato", "folk allegro"],
    "cafe_emergency": ["bossa nova ironica", "suspense comica", "lounge jazz"],
    "cinema_gaming": ["synthwave", "trailer epico ironico", "chiptune 8-bit"],
    "parcel_hero": ["marcetta allegra", "ska veloce", "funk postale"],
    "bureaucracy_saver": ["swing da ufficio", "elettronica minimal", "pop anni 80"],
}
_flow_calls = 0

def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)

def pick_pack(state, packs):
    store = next(p for p in packs if p["type"] == "store")
    ext = [p for p in packs if p["type"] == "external"]
    if state["video_counter"] % 3 != 0:
        return store
    state["last_external_index"] = (state["last_external_index"] + 1) % len(ext)
    return ext[state["last_external_index"]]

def pick_music(pack, recent):
    for g in MUSIC_POOL[pack["id"]]:
        if g not in recent:
            return g
    for g in sum(MUSIC_POOL.values(), []):  # fallback globale
        if g not in recent:
            return g
    raise RuntimeError("nessun genere disponibile")

def build_system_prompt(pack, recent):
    t = open(os.path.join(HERE, "system_prompt.txt"), encoding="utf-8").read()
    return (t.replace("{{setting}}", pack["setting"]).replace("{{interaction}}", pack["interaction"])
             .replace("{{negative_rule}}", pack["negative_rule"]).replace("{{recent_music}}", ", ".join(recent) or "nessuna"))

def draft_outputs(pack, music):
    """Bozza deterministica per il dry-run. In produzione i 4 campi li scrive il modello con il system prompt."""
    leo = "a fluffy chocolate-brown Pomeranian named Leo (same fur color, face and size as in the reference photos)"
    flow = (f"Vertical 9:16, 10 seconds. Setting: {pack['setting']}. {leo} acts as the calm, ironic official technician: {pack['interaction']} "
            f"Clear action within the first 2 seconds. {pack['negative_rule']} Photorealistic, cute and funny, high detail fur. "
            "Light sound effects only, no dialogue, no subtitles, no added text on screen.")
    titles = {"store_brand": "Ci pensa Leo", "street_rescue": "Schermo rotto? Leo arriva", "dog_client": "Anche i cani chiamano Leo",
              "cafe_emergency": "Caffè sul MacBook?", "cinema_gaming": "Leo, missione epica", "parcel_hero": "Pacchi? Ci pensa Leo",
              "bureaucracy_saver": "SPID e stampe? Leo"}
    cap = ("Dal punto di vista di Leo: problemi tech a Porta Nuova? Ti aspetto in Corso di Porta Nuova 34, Milano, o passa su clickfix.store. "
           "Video creato con IA")
    return flow, titles[pack["id"]], cap, music

def flow_call_once(prompt):
    """Unico punto di chiamata a Flow: massimo 1 per esecuzione, nessun retry."""
    global _flow_calls
    if _flow_calls >= 1:
        raise RuntimeError("Flow già chiamato in questa esecuzione: nessun retry (protezione crediti)")
    _flow_calls += 1
    raise NotImplementedError("Chiamata a Flow gestita dall'agente di produzione (1 sola volta, senza retry)")

def main():
    dry = os.environ.get("DRY_RUN", "true").lower() != "false"
    packs = load("mood_packs.json")["packs"]
    real_state = load("state.json")
    state = copy.deepcopy(real_state)
    cycles = int(os.environ.get("DRY_RUN_CYCLES", "3")) if dry else 1
    print(f"[MODE] DRY_RUN={dry} cicli={cycles} (Flow NON chiamato, nessuna pubblicazione)" if dry else "[MODE] PRODUZIONE: 1 ciclo")
    for c in range(1, cycles + 1):
        pack = pick_pack(state, packs)
        music = pick_music(pack, state["recent_music"])
        flow, title, caption, mus = draft_outputs(pack, music)
        print(f"\n===== CICLO {c} | video_counter={state['video_counter']} | pack={pack['id']} ({pack['type']}) =====")
        print(f"RECENT_MUSIC: {state['recent_music']}")
        print(f"PROMPT_FLOW: {flow}\nTITOLO_COPERTINA: {title}\nCAPTION: {caption}\nMUSICA: {mus}")
        if not dry:
            print("\n--- SYSTEM PROMPT COMPILATO ---\n" + build_system_prompt(pack, state["recent_music"]))
        state["video_counter"] += 1
        state["recent_music"] = (state["recent_music"] + [mus])[-3:]
    if dry:
        print("\n[DRY_RUN] state.json NON modificato.")
    else:
        json.dump(state, open(os.path.join(HERE, "state.json"), "w", encoding="utf-8"), indent=2)

if __name__ == "__main__":
    sys.exit(main())
